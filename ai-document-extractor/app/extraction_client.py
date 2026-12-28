import anthropic

from app.config import settings


class ExtractionError(Exception):
    pass


class LLMUnavailableError(ExtractionError):
    pass


def extract_structured(document_text: str, doc_type: str, json_schema: dict) -> dict:
    """
    Извлекает структурированные данные из текста документа, используя
    принудительный вызов инструмента (tool_choice) вместо того, чтобы
    просить модель "верни JSON" в свободном тексте.

    Это гарантирует, что ответ соответствует ожидаемой JSON-схеме на уровне
    API, а не полагается на то, что модель аккуратно отформатирует текст —
    более надёжный подход, чем парсинг JSON из текстового ответа.
    """
    if not settings.anthropic_api_key:
        raise LLMUnavailableError("ANTHROPIC_API_KEY не задан в окружении")

    # Anthropic tool input_schema не поддерживает служебные поля Pydantic
    # ($defs/title верхнего уровня не мешают, но title лучше убрать для чистоты).
    tool_schema = {k: v for k, v in json_schema.items() if k != "title"}

    tool = {
        "name": "record_extracted_data",
        "description": f"Записывает структурированные данные, извлечённые из документа типа '{doc_type}'.",
        "input_schema": tool_schema,
    }

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    try:
        message = client.messages.create(
            model=settings.model,
            max_tokens=1024,
            tools=[tool],
            tool_choice={"type": "tool", "name": "record_extracted_data"},
            messages=[
                {
                    "role": "user",
                    "content": f"Извлеки данные из следующего документа:\n\n{document_text}",
                }
            ],
        )
    except anthropic.APIConnectionError as e:
        raise LLMUnavailableError(f"Не удалось связаться с LLM API: {e}") from e
    except anthropic.RateLimitError as e:
        raise LLMUnavailableError(f"Превышен лимит запросов к LLM API: {e}") from e
    except anthropic.APIStatusError as e:
        raise LLMUnavailableError(f"LLM API вернул ошибку {e.status_code}: {e.message}") from e

    for block in message.content:
        if block.type == "tool_use":
            return block.input

    raise ExtractionError("LLM не вернул структурированные данные через tool_use")
