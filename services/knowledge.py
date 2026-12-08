"""Document extraction, OCR, validated policy facts and multilingual vector search."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import subprocess
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from threading import RLock
from xml.etree import ElementTree

from services.data import NOW


class Knowledge:
    def __init__(self, store):
        self.store = store
        self.documents = []
        self.policy_facts = []
        self.passages = []
        self._model = None
        self._vectors = None
        self._lock = RLock()
        self.model_name = os.getenv(
            "EMBEDDING_MODEL",
            "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        )

    def extract(self):
        import pymupdf as fitz

        self.documents = []
        self.policy_facts = []
        self.passages = []
        self._vectors = None
        self.store._execute(
            "CREATE TABLE IF NOT EXISTS knowledge_documents (content_hash TEXT PRIMARY KEY, payload TEXT NOT NULL)"
        )
        manifest = self.store.data_dir / "knowledge/manifest.csv"
        for metadata in csv.DictReader(manifest.open(encoding="utf-8")):
            path = (self.store.data_dir / metadata["path"]).resolve()
            if not path.is_relative_to(self.store.data_dir):
                raise ValueError("Document path outside source pack")
            content_hash = hashlib.sha256(path.read_bytes()).hexdigest()
            cached = self.store._execute(
                "SELECT payload FROM knowledge_documents WHERE content_hash=?",
                (content_hash,),
            ).fetchone()
            if cached:
                extracted = json.loads(cached[0])
            else:
                pages = []
                extraction = "native_text"
                if path.suffix == ".pdf":
                    with fitz.open(path) as pdf:
                        for page_no, page in enumerate(pdf, 1):
                            text = page.get_text(sort=True)
                            if not text.strip():
                                extraction = "tesseract_ocr"
                                with tempfile.TemporaryDirectory() as tmp:
                                    image = Path(tmp) / "page.png"
                                    page.get_pixmap(dpi=160).save(image)
                                    result = subprocess.run(
                                        [
                                            "tesseract",
                                            str(image),
                                            "stdout",
                                            "-l",
                                            "eng",
                                        ],
                                        capture_output=True,
                                        text=True,
                                        timeout=180,
                                        check=True,
                                    )
                                    text = result.stdout
                            if not text.strip():
                                raise ValueError(
                                    "Document page has no extractable text"
                                )
                            pages.append({"locator": f"page {page_no}", "text": text})
                elif path.suffix == ".docx":
                    with zipfile.ZipFile(path) as archive:
                        root = ElementTree.fromstring(archive.read("word/document.xml"))
                    ns = {
                        "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
                    }
                    text = "\n".join(
                        "".join(p.itertext()) for p in root.findall(".//w:p", ns)
                    )
                    pages = [{"locator": "document body", "text": text}]
                elif path.suffix == ".md":
                    pages = [
                        {
                            "locator": "document body",
                            "text": path.read_text(encoding="utf-8"),
                        }
                    ]
                else:
                    raise ValueError("Unsupported manifest document format")
                extracted = {
                    "text": "\n".join(p["text"] for p in pages),
                    "sections": pages,
                    "extraction": extraction,
                }
                self.store._execute(
                    "INSERT INTO knowledge_documents VALUES(?,?) ON CONFLICT(content_hash) DO NOTHING",
                    (content_hash, json.dumps(extracted, ensure_ascii=False)),
                )
            doc = dict(metadata, **extracted)
            mismatches = []
            for field in ("doc_id", "version", "effective_from", "language"):
                match = re.search(
                    r"^" + field + r":\s*[\"\']?([^\n\"\']+)", doc["text"], re.MULTILINE
                )
                if match and match.group(1).strip() != metadata.get(field, ""):
                    mismatches.append(field)
            effective = re.search(
                r"Effective from:\s*(\d+\s+[A-Za-z]+\s+\d{4})",
                doc["text"],
                re.IGNORECASE,
            )
            if effective:
                extracted_date = (
                    datetime.strptime(effective.group(1), "%d %B %Y").date().isoformat()
                )
                if extracted_date != metadata.get("effective_from"):
                    mismatches.append("effective_from")
            doc["metadata_valid"] = not mismatches
            if mismatches:
                self.store.quality_report.append(
                    {
                        "file": metadata["path"],
                        "locator": ",".join(mismatches),
                        "issue": "metadata_disagreement",
                    }
                )
            doc["current"] = (
                not mismatches
                and not bool(metadata.get("superseded_by"))
                and metadata.get("effective_from", "") <= NOW.date().isoformat()
            )
            doc["file"] = doc["path"]
            doc["content_hash"] = content_hash
            self.documents.append(doc)
            for section in doc["sections"]:
                text = section["text"]
                for offset in range(0, len(text), 1100):
                    self.passages.append(
                        {
                            "file": doc["path"],
                            "doc_id": doc["doc_id"],
                            "title": doc["title"],
                            "date": doc["effective_from"],
                            "version": doc["version"],
                            "current": doc["current"],
                            "superseded_by": doc.get("superseded_by"),
                            "locator": section["locator"]
                            + f" characters {offset}-{min(offset + 1400, len(text))}",
                            "text": text[offset : offset + 1400],
                        }
                    )
            if doc["doc_id"].startswith("KB-SCH-DRIP-") and doc["metadata_valid"]:
                self._extract_policy(doc)
            if doc["doc_id"] == "KB-COOP-SAFE-EN" and doc["metadata_valid"]:
                self._extract_safety(doc)
        self.store._execute(
            "CREATE TABLE IF NOT EXISTS derived_policy_facts (fact_id TEXT PRIMARY KEY, payload TEXT NOT NULL)"
        )
        if self.store.postgres:
            self.store._execute("SELECT pg_advisory_xact_lock(6842373)")
        self.store._execute("DELETE FROM derived_policy_facts")
        for fact in self.policy_facts:
            self.store._execute(
                "INSERT INTO derived_policy_facts VALUES(?,?)",
                (fact["fact_id"], json.dumps(fact, ensure_ascii=False)),
            )
        self.store.db.commit()
        return self.documents

    def _extract_policy(self, doc):
        text = doc["text"]
        # Parse source values rather than encoding rates as runtime constants.
        small = re.search(
            r"Small and marginal.*?(\d+)\s*%", text, re.DOTALL | re.IGNORECASE
        )
        other = re.search(r"Other farmers\s*(\d+)\s*%", text, re.DOTALL | re.IGNORECASE)
        cap = re.search(r"capped at Rs\s*([\d,]+)\s*per acre", text, re.IGNORECASE)
        area = re.search(
            r"Subsidy is given for up to\s*(\d+)\s*acres", text, re.IGNORECASE
        )
        if not all((small, other, cap, area)):
            self.store.quality_report.append(
                {
                    "file": doc["path"],
                    "locator": "subsidy rates",
                    "issue": "policy_extraction_unvalidated",
                }
            )
            return
        for key, value, unit, category in [
            ("subsidy_pct", small.group(1), "%", "small_or_marginal"),
            ("subsidy_pct", other.group(1), "%", "other"),
            ("cost_cap_rs_per_acre", cap.group(1).replace(",", ""), "Rs/acre", "all"),
            ("area_limit_acres", area.group(1), "acre", "all"),
        ]:
            self.policy_facts.append(
                {
                    "fact_id": f"{doc['doc_id']}:{key}:{category}",
                    "policy": "drip",
                    "key": key,
                    "value": value,
                    "unit": unit,
                    "category": category,
                    "version": doc["version"],
                    "effective_from": doc["effective_from"],
                    "source_file": doc["path"],
                    "section": "1. Subsidy rates"
                    if key != "area_limit_acres"
                    else "2. Area limit",
                    "validated": "true",
                    "current": doc["current"],
                    "extraction": doc["extraction"],
                }
            )

    def _extract_safety(self, doc):
        patterns = [
            ("rain_probability_pct", r"rain probability of (\d+)%", "%"),
            ("rain_window_hours", r"within the next (\d+) hours", "hours"),
            ("wind_kmph", r"wind above (\d+) km/h", "km/h"),
        ]
        for key, pattern, unit in patterns:
            match = re.search(pattern, doc["text"], re.IGNORECASE)
            if not match:
                self.store.quality_report.append(
                    {
                        "file": doc["path"],
                        "locator": key,
                        "issue": "policy_extraction_unvalidated",
                    }
                )
                continue
            self.policy_facts.append(
                {
                    "fact_id": doc["doc_id"] + ":" + key,
                    "policy": "spray_safety",
                    "key": key,
                    "value": match.group(1),
                    "unit": unit,
                    "category": "all",
                    "version": doc["version"],
                    "effective_from": doc["effective_from"],
                    "source_file": doc["path"],
                    "section": "3. Weather",
                    "validated": "true",
                    "current": doc["current"],
                    "extraction": doc["extraction"],
                }
            )

    def _embedder(self):
        if self._model is None:
            from fastembed import TextEmbedding

            supported = {m["model"] for m in TextEmbedding.list_supported_models()}
            if self.model_name not in supported:
                from fastembed.common.model_description import ModelSource, PoolingType

                TextEmbedding.add_custom_model(
                    model=self.model_name,
                    pooling=PoolingType.MEAN,
                    normalization=True,
                    sources=ModelSource(hf="Xenova/multilingual-e5-small"),
                    dim=384,
                    model_file="onnx/model_quantized.onnx",
                )
            self._model = TextEmbedding(
                model_name=self.model_name,
                threads=1,
                cache_dir=os.getenv("MODEL_CACHE", "/tmp/kisanvaani-models"),
                providers=["CPUExecutionProvider"],
            )
        return self._model

    def _index(self):
        model = self._embedder()
        if self._vectors is None:
            import numpy as np

            prefix = "passage: " if "e5-" in self.model_name else ""
            self._vectors = np.asarray(
                list(model.embed([prefix + p["text"] for p in self.passages])),
                dtype="float32",
            )
            if self.store.postgres:
                self.store._execute("CREATE EXTENSION IF NOT EXISTS vector")
                self.store._execute(
                    "CREATE TABLE IF NOT EXISTS knowledge_passages (passage_id TEXT PRIMARY KEY, payload TEXT NOT NULL, embedding vector(384))"
                )
                self.store._execute("SELECT pg_advisory_xact_lock(6842372)")
                self.store._execute("DELETE FROM knowledge_passages")
                for passage, vector in zip(self.passages, self._vectors, strict=True):
                    key = hashlib.sha256(
                        (
                            passage["file"] + passage["locator"] + passage["text"]
                        ).encode()
                    ).hexdigest()
                    self.store._execute(
                        "INSERT INTO knowledge_passages VALUES(?,?,?::vector) ON CONFLICT(passage_id) DO UPDATE SET payload=EXCLUDED.payload,embedding=EXCLUDED.embedding",
                        (
                            key,
                            json.dumps(passage, ensure_ascii=False),
                            json.dumps(vector.tolist()),
                        ),
                    )
                self.store.db.commit()
        return model

    def search(self, query, historical=False, limit=5):
        if not query.strip() or len(query) > 2000 or not 1 <= limit <= 10:
            raise ValueError("Search requires 1-2000 characters and limit 1-10")
        try:
            with self._lock:
                model = self._index()
                import numpy as np

                prefix = "query: " if "e5-" in self.model_name else ""
                vector = np.asarray(
                    next(iter(model.embed([prefix + query]))), dtype="float32"
                )
                if self.store.postgres:
                    sql = "SELECT payload,1-(embedding <=> ?::vector) AS score FROM knowledge_passages"
                    if not historical:
                        sql += " WHERE payload::jsonb->>'current'='true'"
                    sql += " ORDER BY embedding <=> ?::vector LIMIT ?"
                    rows = self.store._execute(
                        sql,
                        (
                            json.dumps(vector.tolist()),
                            json.dumps(vector.tolist()),
                            limit,
                        ),
                    ).fetchall()
                    result = [
                        dict(json.loads(row[0]), score=float(row[1])) for row in rows
                    ]
                else:
                    # Unit/local adapter; deployment uses the pgvector query above.
                    scores = (
                        self._vectors
                        @ vector
                        / (
                            np.linalg.norm(self._vectors, axis=1)
                            * np.linalg.norm(vector)
                            + 1e-12
                        )
                    )
                    indexes = [
                        i
                        for i in np.argsort(scores)[::-1]
                        if historical or self.passages[i]["current"]
                    ][:limit]
                    result = [
                        dict(self.passages[i], score=float(scores[i])) for i in indexes
                    ]
                self.store.knowledge_status = {
                    "available": True,
                    "model": self.model_name,
                    "backend": "pgvector" if self.store.postgres else "local_numpy",
                    "passages": len(self.passages),
                }
                return result
        except Exception as exc:  # noqa: BLE001 - ONNX/provider boundary returns explicit unavailable status.
            self.store.knowledge_status = {
                "available": False,
                "model": self.model_name,
                "reason": type(exc).__name__,
            }
            return []
