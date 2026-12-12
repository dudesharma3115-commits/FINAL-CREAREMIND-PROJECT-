import sys
from pathlib import Path
import pytest

# Ensure the project root is importable when pytest is launched from any directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

@pytest.fixture()
def client(tmp_path, monkeypatch):
    from app import database
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    from app.main import app
    from fastapi.testclient import TestClient
    with TestClient(app) as c:
        yield c
