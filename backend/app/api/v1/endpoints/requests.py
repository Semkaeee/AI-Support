import json
import uuid
from datetime import UTC, datetime, timezone

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.models.support_request import SupportRequest
from app.services.search import search_articles
from sqlalchemy.orm import Session
from app.db.session import get_db
import time

from app.models.feedback import Feedback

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
def analyze_request(req: AnalyzeRequest, db: Session = Depends(get_db)):
    start_time = time.time()

    # 1. Ищем статьи в базе знаний
    found_articles = search_articles(db, req.text, limit=3)

    # Формируем ответ для фронтенда
    recommendations = []
    for i, art in enumerate(found_articles):
        recommendations.append(RecommendationOut(
            articleId=art["id"],
            title=art["title"],
            relevance=art["relevance"],
            rank=i + 1
        ))

    # 2. Классификация (Пока оставляем заглушку)
    classification = Classification(
        category="other",
        subcategory=None,
        priority="normal",
        confidence=0.5,
        entities={}
    )

    # Если нашли статьи, делаем черновик ответа
    suggested_reply = "Здравствуйте! Ознакомьтесь с найденными инструкциями." if recommendations else None

    latency = int((time.time() - start_time) * 1000)
    req_id = str(uuid.uuid4())

    new_request = SupportRequest(
        id=req_id,
        text=req.text,
        channel=req.channel,
        category=classification.category,
        priority=classification.priority,
        confidence=classification.confidence,
        entities_json=json.dumps(classification.entities),
        degraded=False,
        model_version="mock-v1",
        latency_ms=latency
    )
    db.add(new_request)
    db.commit()

    return AnalyzeResponse(
        requestId=req_id,  # <--- Отдаем ID, который точно есть в базе
        classification=classification,
        recommendations=recommendations,
        suggestedReply="Здравствуйте! Ознакомьтесь с найденными инструкциями." if recommendations else None,
        meta=AnalyzeMeta(degraded=False, modelVersion="mock-v1", latencyMs=latency),
        createdAt=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    )


class FeedbackRequest(BaseModel):
    articleId: str
    helpful: bool
    comment: str | None = None


@router.post("/{request_id}/feedback")
def add_feedback(request_id: str, fb: FeedbackRequest, db: Session = Depends(get_db)):
    # Проверяем, есть ли уже такой фидбек
    existing = db.query(Feedback).filter(
        Feedback.request_id == request_id,
        Feedback.article_id == fb.articleId
    ).first()

    if existing:
        existing.helpful = fb.helpful
        existing.comment = fb.comment
    else:
        new_fb = Feedback(
            request_id=request_id,
            article_id=fb.articleId,
            helpful=fb.helpful,
            comment=fb.comment
        )
        db.add(new_fb)

    db.commit()
    return {"status": "ok"}