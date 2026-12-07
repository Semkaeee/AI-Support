import logging
from sqlalchemy import text as sa_text
from sqlalchemy.orm import Session
from app.models.knowledge_article import KnowledgeArticle

logger = logging.getLogger(__name__)


def search_articles(db: Session, query: str, limit: int = 5) -> list[dict]:
    """Ищет статьи по базе знаний с помощью FTS5."""
    q = query.strip().replace('"', " ")  # Убираем кавычки
    if not q:
        return []

    hits = []

    # Разбиваем на слова, оставляем только те, что длиннее 2 символов
    words = [w for w in q.split() if len(w) >= 3]

    if words:
        fts_query = " OR ".join(words)

        sql = sa_text("""
            SELECT article_id, bm25(knowledge_articles_fts, 3.0, 1.0) AS score
            FROM knowledge_articles_fts
            WHERE knowledge_articles_fts MATCH :q
            ORDER BY score ASC
            LIMIT :lim
        """)
        try:
            rows = db.execute(sql, {"q": fts_query, "lim": limit}).all()
            if rows:
                ids = [r.article_id for r in rows]
                articles = db.query(KnowledgeArticle).filter(
                    KnowledgeArticle.id.in_(ids),
                    KnowledgeArticle.is_active == True
                ).all()
                by_id = {a.id: a for a in articles}

                for r in rows:
                    a = by_id.get(r.article_id)
                    if not a: continue
                    # bm25 выдает отрицательные числа, инвертируем для красоты
                    raw_score = -float(r.score) if r.score is not None and r.score < 0 else 1.0
                    hits.append({"id": a.id, "title": a.title, "score": raw_score, "body": a.body})
        except Exception:
            logger.warning("FTS5 search failed", exc_info=True)

    # Фолбэк на обычный LIKE, если запрос короткий или FTS5 не нашел
    if not hits:
        like_q = f"%{q.lower()}%"
        articles = db.query(KnowledgeArticle).filter(
            KnowledgeArticle.is_active == True,
            (KnowledgeArticle.title.ilike(like_q)) | (KnowledgeArticle.body.ilike(like_q))
        ).limit(limit).all()
        for a in articles:
            hits.append({"id": a.id, "title": a.title, "score": 1.0, "body": a.body})

    # Нормализуем релевантность в диапазон от 0.0 до 1.0
    if hits:
        max_score = max(h["score"] for h in hits)
        denom = max_score if max_score > 0 else 1.0
        for h in hits:
            h["relevance"] = round(min(1.0, h["score"] / denom), 2)

    return hits