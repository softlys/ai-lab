import logging

from fastapi import FastAPI, HTTPException, Query, UploadFile
from fastapi.responses import RedirectResponse
from pydantic import ValidationError

from app.document_loader import UnsupportedFileTypeError, extract_text
from app.extraction_client import ExtractionError, LLMUnavailableError, extract_structured
from app.schemas import DOC_TYPE_SCHEMAS, DocTypesResponse, ExtractResponse, HealthResponse

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="AI Document Extractor",
    description=(
        "Загружаешь договор/счёт/резюме — модель извлекает структурированные данные "
        "и возвращает строгий JSON, провалидированный через Pydantic."
    ),
    version="1.0.0",
)


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/doc-types", response_model=DocTypesResponse)
def doc_types() -> DocTypesResponse:
    return DocTypesResponse(doc_types=list(DOC_TYPE_SCHEMAS.keys()))


@app.post("/extract", response_model=ExtractResponse)
async def extract(
    file: UploadFile,
    doc_type: str = Query(..., description="Тип документа: invoice, resume или contract"),
) -> ExtractResponse:
    if doc_type not in DOC_TYPE_SCHEMAS:
        raise HTTPException(
            status_code=422,
            detail=f"Неизвестный тип документа: {doc_type}. Доступные: {list(DOC_TYPE_SCHEMAS)}",
        )

    limit = 10 * 1024 * 1024
    content = await file.read(limit + 1)
    if len(content) > limit:
        raise HTTPException(status_code=413, detail="File exceeds 10 MiB")
    if not content:
        raise HTTPException(status_code=422, detail="Файл пустой")

    try:
        text = extract_text(file.filename or "", content)
    except UnsupportedFileTypeError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

    if not text.strip():
        raise HTTPException(
            status_code=422,
            detail="Не удалось извлечь текст из файла (возможно, это скан без текстового слоя)",
        )

    schema_model = DOC_TYPE_SCHEMAS[doc_type]
    json_schema = schema_model.model_json_schema()

    try:
        raw_data = extract_structured(text, doc_type, json_schema)
    except LLMUnavailableError as e:
        raise HTTPException(status_code=503, detail=f"LLM недоступен: {e}") from e
    except ExtractionError as e:
        raise HTTPException(status_code=502, detail=f"Не удалось извлечь данные: {e}") from e

    try:
        validated = schema_model(**raw_data)
    except ValidationError as e:
        raise HTTPException(status_code=502, detail=f"Ответ LLM не прошёл валидацию: {e}") from e

    return ExtractResponse(doc_type=doc_type, data=validated.model_dump())
