import uuid

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.knowledge_article import KnowledgeArticle
import json
from app.services.search import search_articles
from typing import List, Optional

router = APIRouter()

class ArticleCreate(BaseModel):
    title: str
    body: str
    category: str
    tags: list[str] = []

class ArticleResponse(ArticleCreate):
    id: str

@router.post("/articles", response_model=ArticleResponse)
def create_article(article: ArticleCreate, db: Session = Depends(get_db)):
    new_article = KnowledgeArticle(
        id=str(uuid.uuid4()),
        title=article.title,
        body=article.body,
        category=article.category,
        tags_json=json.dumps(article.tags, ensure_ascii=False)
    )
    db.add(new_article)
    db.commit()
    db.refresh(new_article)
    return ArticleResponse(
        id=new_article.id, title=new_article.title,
        body=new_article.body, category=new_article.category, tags=article.tags
    )


class ArticleSearchResult(BaseModel):
    id: str
    title: str
    relevance: float
    excerpt: str


@router.get("/articles", response_model=List[ArticleSearchResult])
def get_articles(q: Optional[str] = None, limit: int = 5, db: Session = Depends(get_db)):
    """Поиск статей по базе знаний. Если q не передан — возвращает пустой список или последние статьи."""
    if not q:
        # Если поиска нет, просто отдаем 5 последних активных статей (для админки)
        articles = db.query(KnowledgeArticle).filter(KnowledgeArticle.is_active == True).limit(limit).all()
        return [ArticleSearchResult(id=a.id, title=a.title, relevance=1.0, excerpt=a.body[:100]) for a in articles]

    results = search_articles(db, q, limit)
    return [
        ArticleSearchResult(id=r["id"], title=r["title"], relevance=r["relevance"], excerpt=r["body"][:100])
        for r in results
    ]


from fastapi import HTTPException


@router.get("/articles/{article_id}", response_model=ArticleResponse)
def get_article(article_id: str, db: Session = Depends(get_db)):
    """Получение полной карточки статьи по ID."""
    article = db.query(KnowledgeArticle).filter(
        KnowledgeArticle.id == article_id,
        KnowledgeArticle.is_active == True
    ).first()

    if not article:
        raise HTTPException(
            status_code=404,
            detail={"error": {"code": "NOT_FOUND", "message": "Статья не найдена", "details": {}}}
        )

    import json
    tags = json.loads(article.tags_json or "[]")

    return ArticleResponse(
        id=article.id,
        title=article.title,
        body=article.body,
        category=article.category,
        tags=tags
    )