import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.mark.parametrize("filename, data, status", [
    ("broken.pdf", b"not a PDF", 422),
    ("bad.txt", bytes([255]), 422),
    ("large.txt", b"a" * (10 * 1024 * 1024 + 1), 413),
])
def test_bad_input(filename, data, status):
    response = TestClient(app).post("/upload", files={"file": (filename, data)})
    assert response.status_code == status


@pytest.mark.parametrize("size, overlap", [(0, 0), (3, 3), (3, -1)])
def test_invalid_chunk_parameters(size, overlap):
    from app.chunking import chunk_text
    with pytest.raises(ValueError):
        chunk_text("abcd", size, overlap)
