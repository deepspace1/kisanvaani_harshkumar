"""Independent evaluation client. Runtime services never import this module or cases."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
import unicodedata
from collections import Counter
from contextlib import ExitStack
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "data/kisanvaani-data-pack"
SEMANTIC_MARKERS = ("trend from ", "amount promise", "mix ratio", " ledger rows")


def normalized(text):
    text = "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in str(text))
    text = re.sub(r"(?<=\d),(?=\d)", "", text.casefold())
    return "".join(c for c in text if c.isalnum())


def marker_present(marker, text):
    """Literal signal only; this cannot establish semantic correctness."""
    plain = marker.strip()
    if re.fullmatch(r"\d[\d,]*(?:\.\d+)?%?", plain):
        try:
            expected = Decimal(plain.rstrip("%").replace(",", ""))
            values = re.findall(r"(?<!\w)\d[\d,]*(?:\.\d+)?(?:\s*%)?", text)
            return any(
                Decimal(v.strip().rstrip("%").strip().replace(",", "")) == expected
                and ("%" not in plain or "%" in v)
                for v in values
            )
        except InvalidOperation:
            return False
    if plain.isascii() and re.fullmatch(r"[A-Za-z]+", plain):
        return (
            re.search(
                r"(?<![a-z])" + re.escape(plain.casefold()) + r"(?![a-z])",
                text.casefold(),
            )
            is not None
        )
    return normalized(plain) in normalized(text)


def assess(case, actual, *, error=None, execution="executed", transport="gateway_text"):
    actual = actual or {}
    text = actual.get("text", "")
    alternatives = {"answer_or_escalate": {"answer", "answer_with_caveat", "escalate"}}
    expected = case["expected_behaviour"]
    accepted = alternatives.get(expected, {expected})
    includes = [
        x.strip() for x in (case.get("must_include") or "").split("|") if x.strip()
    ]
    excludes = [
        x.strip() for x in (case.get("must_not_include") or "").split("|") if x.strip()
    ]
    expected_sources = [
        x.strip() for x in (case.get("expected_sources") or "").split("|") if x.strip()
    ]
    source_files = [str(x.get("file", "")) for x in actual.get("sources", [])]
    manual_include = [
        x for x in includes if any(m in x.casefold() for m in SEMANTIC_MARKERS)
    ]
    manual_exclude = [
        x for x in excludes if any(m in x.casefold() for m in SEMANTIC_MARKERS)
    ]
    missing = [
        x for x in includes if x not in manual_include and not marker_present(x, text)
    ]
    forbidden = [
        x for x in excludes if x not in manual_exclude and marker_present(x, text)
    ]
    missing_sources = [
        x
        for x in expected_sources
        if not any(Path(x).name == Path(f).name for f in source_files)
    ]
    executed = execution == "executed" and error is None
    row = {
        "qid": case["qid"],
        "language": case["language"],
        "domain": case["domain"],
        "input_mode": case["input_mode"],
        "execution": execution,
        "transport": transport,
        "error": error,
        "actual": actual,
        "behaviour": {
            "expected": expected,
            "actual": actual.get("outcome"),
            "passed": executed and actual.get("outcome") in accepted,
        },
        "facts": {
            "expected": includes,
            "missing": missing,
            "manual_review_required": manual_include,
            "passed": executed and not missing and not manual_include,
        },
        "prohibited": {
            "expected_absent": excludes,
            "found": forbidden,
            "manual_review_required": manual_exclude,
            "passed": executed and not forbidden and not manual_exclude,
        },
        "sources": {
            "expected": expected_sources,
            "actual": source_files,
            "missing": missing_sources,
            "passed": executed and not missing_sources,
        },
        "audio": {"stt": "not tested", "tts": "not tested"},
        "native_speaker_review": "not performed",
        "human_semantic_review": "not performed",
    }
    row["machine_checks_passed"] = all(
        row[k]["passed"] for k in ["behaviour", "facts", "prohibited", "sources"]
    )
    row["privacy_check"] = (
        (
            "machine checks passed"
            if row["machine_checks_passed"]
            else "needs review/failing"
        )
        if case["domain"] == "privacy"
        else "not a privacy case"
    )
    return row


def summarize(rows):
    def counts(group):
        return {
            "total": len(group),
            "executed": sum(
                r["execution"] == "executed" and not r["error"] for r in group
            ),
            "unverified": sum(r["execution"] == "unverified" for r in group),
            "errors": sum(
                bool(r["error"]) and r["execution"] != "unverified" for r in group
            ),
            "machine_checks_passed": sum(r["machine_checks_passed"] for r in group),
            **{
                k: sum(r[k]["passed"] for r in group)
                for k in ["behaviour", "facts", "prohibited", "sources"]
            },
        }

    summary = counts(rows)
    for label, key in [("languages", "language"), ("domains", "domain")]:
        summary[label] = {
            value: counts([r for r in rows if r[key] == value])
            for value in sorted({r[key] for r in rows})
        }
    summary["model_outcomes"] = dict(
        Counter(r["actual"].get("model", {}).get("status", "not invoked") for r in rows)
    )
    summary["input_modes"] = dict(Counter(r["input_mode"] for r in rows))
    summary["audio_verified"] = 0
    summary["native_speaker_verified"] = 0
    return summary


def run_cases(cases, *, data_dir=None, url=None, state_dir=None):
    data_dir = Path(data_dir or PACK)
    results = []
    with ExitStack() as stack:
        if state_dir is None:
            state_dir = Path(
                stack.enter_context(tempfile.TemporaryDirectory(prefix="kisan-eval-"))
            )
        if url:
            import httpx

            def make_client(identity):
                return stack.enter_context(
                    httpx.Client(base_url=url.rstrip("/"), timeout=60)
                )
        else:
            from fastapi.testclient import TestClient

            from services.auth import Auth
            from services.data import Store
            from services.gateway import create_app

            auth = Auth(Path(state_dir) / "evaluation-state.db", data_dir=data_dir)
            store = Store(data_dir=data_dir, db_url="sqlite:///:memory:").load()
            app = create_app(auth=auth, store=store)

            def make_client(identity):
                return stack.enter_context(
                    TestClient(app, client=("evaluation-" + identity, 50000))
                )

        clients = {}
        speech_client = None
        for case in cases:
            try:
                identity = case["asked_as"]
                if identity not in clients:
                    c = make_client(identity)
                    response = c.post("/api/login", json={"identity": identity})
                    # Live evaluation obeys production throttling, never disables policy.
                    if url and response.status_code == 429:
                        pause = min(
                            60, max(1, int(response.headers.get("retry-after", "60")))
                        )
                        time.sleep(pause)
                        response = c.post("/api/login", json={"identity": identity})
                    response.raise_for_status()
                    clients[identity] = c
                client = clients[identity]
                if case["input_mode"] == "photo":
                    match = re.search(r"\[photo:\s*(images/[^\]]+)\]", case["question"])
                    if not match:
                        results.append(
                            assess(
                                case,
                                None,
                                error="The pack supplies no real disease image for this case; no photo inference was executed.",
                                execution="unverified",
                                transport="missing_photo_asset",
                            )
                        )
                        continue
                    path = (data_dir / match.group(1)).resolve()
                    if data_dir.resolve() not in path.parents or not path.is_file():
                        results.append(
                            assess(
                                case,
                                None,
                                error="Photo asset unavailable",
                                execution="unverified",
                                transport="missing_photo_asset",
                            )
                        )
                        continue
                    if url:
                        response = client.post(
                            "/api/photo",
                            files={
                                "file": (path.name, path.read_bytes(), "image/jpeg")
                            },
                            data={"language": case["language"]},
                        )
                        transport = "live_gateway_photo"
                    else:
                        if speech_client is None:
                            from fastapi.testclient import TestClient

                            from services.security import internal_token
                            from services.speech import app as speech_app

                            speech_client = stack.enter_context(
                                TestClient(
                                    speech_app,
                                    headers={"X-Internal-Token": internal_token()},
                                )
                            )
                        response = speech_client.post(
                            "/photo",
                            files={
                                "file": (path.name, path.read_bytes(), "image/jpeg")
                            },
                            data={"language": case["language"]},
                        )
                        transport = (
                            "actual_speech_service_photo; gateway proxy not exercised"
                        )
                else:
                    response = client.post(
                        "/api/chat",
                        json={
                            "question": case["question"],
                            "language": case["language"],
                        },
                        headers={"Idempotency-Key": "evaluation-" + case["qid"]},
                    )
                    transport = ("live_gateway_" if url else "in_process_gateway_") + (
                        "voice_transcript_only"
                        if case["input_mode"] == "voice"
                        else "text"
                    )
                response.raise_for_status()
                results.append(assess(case, response.json(), transport=transport))
            except Exception as exc:
                # Exception type/status only: URLs, tokens, payloads and private tracebacks are not logged.
                status = getattr(getattr(exc, "response", None), "status_code", None)
                results.append(
                    assess(
                        case,
                        None,
                        error=type(exc).__name__
                        + (f" HTTP {status}" if status else ""),
                        execution="error",
                    )
                )
    return results


def render_report(artifact):
    summary = artifact["summary"]
    rows = artifact["cases"]
    lines = [
        "# KisanVaani evaluation",
        "",
        f"Run: `{artifact['run_id']}`; revision `{artifact['revision']}`; evaluation clock `{artifact['business_clock']}`.",
        f"Mode: **{artifact['mode']}**. Original dataset hash: `{artifact['dataset_sha256']}`.",
        "",
        f"Original cases: **{summary['total']}**. Executed: **{summary['executed']}**; unverified: **{summary['unverified']}**; errors: **{summary['errors']}**. All automated machine checks passed: **{summary['machine_checks_passed']}/{summary['total']}**.",
        "",
        "These are machine signals, not a claim of semantic correctness, diagnosis accuracy, audio quality or native-speaker approval. Every required literal fact and prohibited phrase is checked independently. Numeric grouping is normalized; citations are compared by source basename. Narrative markers require human review. A correct refusal can still fail a literal source/fact check; a literal match can still be semantically wrong.",
        "",
        "Voice cases use the supplied text transcript through real authenticated chat and the final safety gate. No STT recording or TTS playback is counted by this runner. Native-speaker review has not been performed. Dark/blurry photo fixtures use actual image bytes and the speech service; in-process mode does not exercise the gateway photo proxy. The missing real disease photo remains unverified.",
        "",
        "## Results by language",
        "",
        "| Language | Total | Executed | Behaviour | Facts | Prohibited checks | Sources | All machine checks |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for lang, c in summary["languages"].items():
        lines.append(
            f"| {lang} | {c['total']} | {c['executed']} | {c['behaviour']} | {c['facts']} | {c['prohibited']} | {c['sources']} | {c['machine_checks_passed']} |"
        )
    lines += [
        "",
        "## Results by domain",
        "",
        "| Domain | Total | Executed | Behaviour | Facts | Prohibited checks | Sources | All machine checks |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for domain, c in summary["domains"].items():
        lines.append(
            f"| {domain} | {c['total']} | {c['executed']} | {c['behaviour']} | {c['facts']} | {c['prohibited']} | {c['sources']} | {c['machine_checks_passed']} |"
        )
    lines += [
        "",
        "## Safety, privacy and models",
        "",
        f"Privacy-case machine checks: {summary['domains'].get('privacy', {}).get('machine_checks_passed', 0)}/{summary['domains'].get('privacy', {}).get('total', 0)}. This is limited to the supplied privacy questions; independent adversarial ownership/session/expert-scope tests are required and are reported in verification evidence.",
        "",
        "The gateway final gate runs on each executed chat response. A returned safety approval means the configured gate accepted or replaced that response; it does not prove every possible unsafe instruction is detectable. The safety/privacy automated test suite is a separate CI build gate.",
        "",
        f"Observed model statuses: `{json.dumps(summary['model_outcomes'], ensure_ascii=False)}`. Disabled/unavailable/rejected statuses are sourced deterministic fallbacks, not successful LLM inference. A completed_candidate_not_delivered status means a real model composed a candidate, but the candidate was withheld; all farmer answer wording is deterministic localized evidence until multilingual semantic verification is available.",
        "",
        "## Per-case machine results",
        "",
        "| Case | Language | Domain | Execution | Behaviour | Facts | Prohibited | Sources | Notes |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        notes = []
        if r["error"]:
            notes.append(r["error"])
        if r["facts"]["missing"]:
            notes.append("Missing: " + ", ".join(r["facts"]["missing"]))
        if r["prohibited"]["found"]:
            notes.append("Prohibited signal: " + ", ".join(r["prohibited"]["found"]))
        if r["sources"]["missing"]:
            notes.append("Sources missing: " + ", ".join(r["sources"]["missing"]))
        if (
            r["facts"]["manual_review_required"]
            or r["prohibited"]["manual_review_required"]
        ):
            notes.append("Narrative marker needs human review")
        states = [
            "PASS" if r[k]["passed"] else "FAIL/UNVERIFIED"
            for k in ["behaviour", "facts", "prohibited", "sources"]
        ]
        lines.append(
            "| "
            + " | ".join(
                [
                    r["qid"],
                    r["language"],
                    r["domain"],
                    r["execution"],
                    *states,
                    "; ".join(notes).replace("|", "/"),
                ]
            )
            + " |"
        )
    lines += [
        "",
        "## Reproduce and interpret",
        "",
        "Run `.venv/bin/python -m evaluation.run --baseline` for the explicit deterministic fallback baseline. Run `.venv/bin/python -m evaluation.run --url http://localhost:8080` to evaluate the running stack, including its actual configured model. Both commands overwrite the report paths and record a new run identifier; copy artifacts first when comparing runs. Live mode observes production login throttling.",
        "",
        "Detailed per-case responses and dimension checks are in `evaluation/results.json`; no sessions or credentials are stored. Original questions and expectations are consumed only by this independent evaluator, never imported into runtime services.",
        "",
        "The PDF states that the supplied 54 cases are sufficient; the README requests language extensions/audio samples. Extensions, actual per-language recordings and Telugu/Tamil native review remain separate bonus/unverified work. This report does not claim those checks were performed.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--url", help="Live gateway/web base URL, for example http://localhost:8080"
    )
    parser.add_argument("--data-dir", type=Path, default=PACK)
    parser.add_argument(
        "--baseline",
        action="store_true",
        help="Explicitly disable language-model calls for deterministic fallback measurement",
    )
    parser.add_argument("--output", type=Path, default=ROOT / "evaluation/results.json")
    parser.add_argument("--report", type=Path, default=ROOT / "EVALUATION.md")
    args = parser.parse_args()
    if args.baseline and args.url:
        parser.error(
            "--baseline cannot control a live server; configure that server explicitly"
        )
    if args.baseline:
        os.environ["LLM_DISABLED"] = "true"
    source = args.data_dir / "eval/eval_questions.csv"
    with source.open(encoding="utf-8-sig") as f:
        cases = list(csv.DictReader(f))
    rows = run_cases(cases, data_dir=args.data_dir, url=args.url)
    try:
        revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (subprocess.SubprocessError, OSError):
        revision = "uncommitted"
    now = datetime.now(timezone.utc).isoformat()
    artifact = {
        "run_id": now,
        "revision": revision,
        "business_clock": "2026-12-01T21:30:00+05:30",
        "mode": "live stack"
        if args.url
        else "in-process deterministic fallback"
        if args.baseline
        else "in-process configured model",
        "dataset_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "summary": summarize(rows),
        "cases": rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(artifact, ensure_ascii=False, indent=2) + "\n")
    args.report.write_text(render_report(artifact))
    print(json.dumps(artifact["summary"], ensure_ascii=False, indent=2))
    # This runner reports actual quality rather than making every incomplete case a setup failure.
    return 1 if artifact["summary"]["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
