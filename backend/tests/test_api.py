def test_health(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["db"] == "ok"


def test_analyze_returns_recommendations(client):
    r = client.post("/api/v1/requests/analyze", json={"text": "Не могу войти в аккаунт"})
    assert r.status_code == 200
    body = r.json()
    assert body["requestId"]
    assert body["recommendations"]
    assert body["classification"]["category"]


def test_analyze_rejects_too_long_text(client):
    r = client.post("/api/v1/requests/analyze", json={"text": "x" * 4001})
    assert r.status_code == 422


def test_create_article(client):
    payload = {"title": "Сброс пароля", "body": "Нажмите «Забыли пароль»", "category": "auth", "tags": ["password"]}
    r = client.post("/api/v1/knowledge/articles", json=payload)
    assert r.status_code == 200
    assert r.json()["title"] == payload["title"]
