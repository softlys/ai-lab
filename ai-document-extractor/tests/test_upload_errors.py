import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.mark.parametrize("filename, data, status", [
    ("broken.pdf", b"not a PDF", 422),
    ("bad.txt", bytes([255]), 422),
    ("large.txt", b"a" * (10 * 1024 * 1024 + 1), 413),
])
def test_bad_input(filename, data, status):
    response = TestClient(app).post("/extract?doc_type=invoice", files={"file": (filename, data)})
    assert response.status_code == status
