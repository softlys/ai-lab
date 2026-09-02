import io
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.extraction_client import ExtractionError, LLMUnavailableError
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200


def test_doc_types():
    response = client.get("/doc-types")
    assert response.status_code == 200
    types = response.json()["doc_types"]
    assert "invoice" in types
    assert "resume" in types
    assert "contract" in types


def test_extract_unknown_doc_type_returns_422():
    response = client.post(
        "/extract?doc_type=unknown_type",
        files={"file": ("doc.txt", io.BytesIO(b"some text"), "text/plain")},
    )
    assert response.status_code == 422


def test_extract_unsupported_file_type_returns_422():
    response = client.post(
        "/extract?doc_type=invoice",
        files={"file": ("image.png", io.BytesIO(b"not a real doc"), "image/png")},
    )
    assert response.status_code == 422


@patch(
    "app.main.extract_structured",
    return_value={
        "invoice_number": "INV-2026-001",
        "invoice_date": "2026-01-15",
        "vendor_name": "ООО Ромашка",
        "total_amount": 15000.0,
        "currency": "RUB",
        "due_date": "2026-01-30",
    },
)
def test_extract_invoice_success(mock_extract):
    response = client.post(
        "/extract?doc_type=invoice",
        files={"file": ("invoice.txt", io.BytesIO("Счёт №INV-2026-001 от 15.01.2026...".encode("utf-8")), "text/plain")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["doc_type"] == "invoice"
    assert body["data"]["invoice_number"] == "INV-2026-001"
    assert body["data"]["total_amount"] == 15000.0


@patch(
    "app.main.extract_structured",
    return_value={"invoice_date": "2026-01-15"},  # не хватает обязательных полей
)
def test_extract_invalid_llm_response_returns_502(mock_extract):
    response = client.post(
        "/extract?doc_type=invoice",
        files={"file": ("invoice.txt", io.BytesIO("какой-то текст счёта".encode("utf-8")), "text/plain")},
    )
    assert response.status_code == 502


@patch("app.main.extract_structured", side_effect=LLMUnavailableError("нет ключа"))
def test_extract_llm_unavailable_returns_503(mock_extract):
    response = client.post(
        "/extract?doc_type=resume",
        files={"file": ("resume.txt", io.BytesIO("Иванов Иван, разработчик".encode("utf-8")), "text/plain")},
    )
    assert response.status_code == 503


@patch("app.main.extract_structured", side_effect=ExtractionError("LLM не вернул tool_use"))
def test_extract_generic_error_returns_502(mock_extract):
    response = client.post(
        "/extract?doc_type=contract",
        files={"file": ("contract.txt", io.BytesIO("Договор №1 между сторонами".encode("utf-8")), "text/plain")},
    )
    assert response.status_code == 502
