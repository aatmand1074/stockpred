import os
os.environ["DATA_SOURCE"] = "mock"  # tests must not depend on local .env
import tempfile
os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["NEWS_API_KEY"] = ""

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="module")
def client() -> TestClient:
    with TestClient(app) as c:
        yield c
