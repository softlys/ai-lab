import json

import anthropic

from app.config import settings
from app.tools.calculator import CalculatorError, calculate
from app.tools.files import FileToolError, list_files, read_file
from app.tools.weather import WeatherError, get_weather

SYSTEM_PROMPT = """Ты — ассистент, который решает задачи пользователя, используя доступные инструменты.

Правила:
- Используй инструмент, только если он реально нужен для ответа.
- Если задачу можно решить без инструментов — просто ответь.
- После получения результатов инструментов сформулируй понятный итоговый ответ на русском языке.
"""

TOOLS = [
    {
        "name": "calculator",
        "description": "Вычисляет арифметическое выражение (+, -, *, /, **, скобки).",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "Например: (2 + 3) * 4"},
            },
            "required": ["expression"],
        },
    },
    {
        "name": "get_weather",
        "description": "Возвращает текущую погоду в указанном городе.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "Название города, например Москва"},
            },
            "required": ["city"],
        },
    },
    {
        "name": "list_files",
        "description": "Возвращает список файлов, доступных в рабочей папке.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "read_file",
        "description": "Читает содержимое файла из рабочей папки по его имени.",
        "input_schema": {
            "type": "object",
            "properties": {"filename": {"type": "string"}},
            "required": ["filename"],
        },
    },
]

MAX_TURNS = 5


class AgentError(Exception):
    pass


class AgentUnavailableError(AgentError):
    pass


def _execute_tool(name: str, tool_input: dict) -> str:
    try:
        if name == "calculator":
            return json.dumps({"result": calculate(tool_input["expression"])})
        if name == "get_weather":
            return json.dumps(get_weather(tool_input["city"]))
        if name == "list_files":
            return json.dumps({"files": list_files()})
        if name == "read_file":
            return json.dumps({"content": read_file(tool_input["filename"])})
        return json.dumps({"error": f"Неизвестный инструмент: {name}"})
    except (KeyError, TypeError):
        return json.dumps({"error": "Invalid or missing tool arguments"})
    except (CalculatorError, WeatherError, FileToolError) as e:
        return json.dumps({"error": str(e)})


def run_agent(task: str) -> dict:
    if not settings.anthropic_api_key:
        raise AgentUnavailableError("ANTHROPIC_API_KEY не задан в окружении")

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    messages = [{"role": "user", "content": task}]
    trace = []

    for _ in range(MAX_TURNS):
        try:
            response = client.messages.create(
                model=settings.model,
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=messages,
            )
        except anthropic.APIConnectionError as e:
            raise AgentUnavailableError(f"Не удалось связаться с LLM API: {e}") from e
        except anthropic.RateLimitError as e:
            raise AgentUnavailableError(f"Превышен лимит запросов к LLM API: {e}") from e
        except anthropic.APIStatusError as e:
            raise AgentUnavailableError(f"LLM API вернул ошибку {e.status_code}: {e.message}") from e

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            final_text = "".join(block.text for block in response.content if block.type == "text")
            return {"answer": final_text, "trace": trace}

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                result_str = _execute_tool(block.name, block.input)
                trace.append({"tool": block.name, "input": block.input, "result": result_str})
                tool_results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": result_str}
                )
        messages.append({"role": "user", "content": tool_results})

    return {
        "answer": "Достигнут лимит шагов агента — задача слишком сложная для текущей конфигурации.",
        "trace": trace,
    }
