import os
import tempfile
from pathlib import Path

# Тесты используют отдельную временную БД — до импорта приложения
_tmp = tempfile.mkdtemp(prefix="support-ai-test-")
os.environ["DATABASE_URL"] = f"sqlite:///{Path(_tmp, 'test.db').as_posix()}"
os.environ["LLM_MODE"] = "mock"

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:  # with → срабатывает lifespan (init_db)
        yield c
