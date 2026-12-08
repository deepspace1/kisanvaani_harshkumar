"""Internal orchestration service, not exposed on a host port."""

from functools import lru_cache

from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from services.security import require_internal

app = FastAPI(
    title="KisanVaani agent service", dependencies=[Depends(require_internal)]
)


@lru_cache
def store():
    from services.data import Store

    return Store().load()


class Input(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    language: str
    principal: dict
    target_farmer_id: str | None = None


@app.get("/health")
def health():
    store()
    return {"status": "ok"}


@app.post("/answer")
def answer_question(body: Input):
    from services.domain import answer

    return answer(
        body.question,
        body.language,
        body.principal,
        store(),
        target_farmer_id=body.target_farmer_id,
    )
