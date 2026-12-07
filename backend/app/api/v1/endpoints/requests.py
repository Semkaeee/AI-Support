import uuid
from datetime import UTC, datetime

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter()


class AnalyzeRequest(BaseModel):
    text: str = Field(..., max_length=4000, description="Текст обращения")
    channel: str = Field(default="chat", description="chat | email | phone")


class Classification(BaseModel):
    category: str
    subcategory: str | None = None
    priority: str
    confidence: float
    entities: dict


class RecommendationOut(BaseModel):
    articleId: str
    title: str
    relevance: float
    rank: int


class AnalyzeMeta(BaseModel):
    degraded: bool
    modelVersion: str | None
    latencyMs: int


class AnalyzeResponse(BaseModel):
    requestId: str
    classification: Classification | None
    recommendations: list[RecommendationOut]
    suggestedReply: str | None
    meta: AnalyzeMeta
    createdAt: str


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_request(req: AnalyzeRequest):
    # mock ответ
    now_iso = datetime.now(UTC).isoformat().replace("+00:00", "Z")

    return AnalyzeResponse(
        requestId=str(uuid.uuid4()),
        classification=Classification(
            category="auth",
            subcategory="password_reset",
            priority="normal",
            confidence=0.92,
            entities={"emails": ["client@example.com"]}
        ),
        recommendations=[
            RecommendationOut(articleId=str(uuid.uuid4()), title="Сброс пароля через email", relevance=0.95, rank=1),
            RecommendationOut(articleId=str(uuid.uuid4()), title="Не проходит вход", relevance=0.80, rank=2)
        ],
        suggestedReply="Для восстановления доступа перейдите по ссылке 'Забыли пароль'.",
        meta=AnalyzeMeta(
            degraded=False,
            modelVersion="gpt-4o-mini",
            latencyMs=450
        ),
        createdAt=now_iso
    )