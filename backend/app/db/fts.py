FTS_DDL = [
    """
    CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_articles_fts USING fts5(
        article_id UNINDEXED, title, body, tokenize = 'trigram'
    )
    """,
    """
    CREATE TRIGGER IF NOT EXISTS articles_ai AFTER INSERT ON knowledge_articles BEGIN
        INSERT INTO knowledge_articles_fts(article_id, title, body) VALUES (new.id, new.title, new.body);
    END
    """,
    """
    CREATE TRIGGER IF NOT EXISTS articles_ad AFTER DELETE ON knowledge_articles BEGIN
        DELETE FROM knowledge_articles_fts WHERE article_id = old.id;
    END
    """,
    """
    CREATE TRIGGER IF NOT EXISTS articles_au AFTER UPDATE ON knowledge_articles BEGIN
        DELETE FROM knowledge_articles_fts WHERE article_id = old.id;
        INSERT INTO knowledge_articles_fts(article_id, title, body) VALUES (new.id, new.title, new.body);
    END
    """,
]