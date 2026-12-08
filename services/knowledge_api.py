"""Internal authenticated knowledge service; public health contains no records."""

from contextlib import asynccontextmanager
from threading import RLock

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from services.data import Store
from services.security import require_internal

_store = None
_lock = RLock()


def get_store():
    global _store
    with _lock:
        if _store is None:
            _store = Store().load()
        return _store


@asynccontextmanager
async def lifespan(app):
    get_store()
    yield


app = FastAPI(title="KisanVaani Knowledge", lifespan=lifespan)


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    historical: bool = False
    limit: int = Field(default=5, ge=1, le=10)
    principal: dict | None = None


@app.get("/health")
def health():
    store = get_store()
    return {
        "status": "ok",
        "service": "knowledge",
        "tables": len(store.tables),
        "knowledge": store.knowledge_status,
    }


@app.get("/documents", dependencies=[Depends(require_internal)])
def documents():
    store = get_store()
    return {
        "documents": [
            {
                k: d.get(k)
                for k in (
                    "path",
                    "doc_id",
                    "title",
                    "language",
                    "domain",
                    "version",
                    "effective_from",
                    "current",
                    "superseded_by",
                    "extraction",
                )
            }
            for d in store.documents
        ]
    }


@app.post("/search", dependencies=[Depends(require_internal)])
def search(body: SearchRequest):
    if body.historical and (
        not body.principal or body.principal.get("role") != "admin"
    ):
        raise HTTPException(
            403, "Historical document access requires admin authorization"
        )
    store = get_store()
    passages = store.search(body.query, body.historical, body.limit)
    if not store.knowledge_status["available"]:
        raise HTTPException(
            503,
            {
                "message": "Semantic search unavailable",
                "status": store.knowledge_status,
            },
        )
    return {"passages": passages, "status": store.knowledge_status}


@app.get("/status", dependencies=[Depends(require_internal)])
def status():
    store = get_store()
    return {
        "counts": store.counts,
        "revision": store.revision,
        "quality": store.quality_report,
        "knowledge": store.knowledge_status,
    }
