import uuid

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.knowledge_article import KnowledgeArticle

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
        tags_json=str(article.tags)
    )
    db.add(new_article)
    db.commit()
    db.refresh(new_article)
    return ArticleResponse(
        id=new_article.id, title=new_article.title,
        body=new_article.body, category=new_article.category, tags=article.tags
    )