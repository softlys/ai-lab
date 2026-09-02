import time
from dataclasses import dataclass

import anthropic

from eval.config import settings


@dataclass
class RunResult:
    predicted_label: str
    latency_seconds: float
    input_tokens: int
    output_tokens: int


class LLMRunnerError(Exception):
    pass


def classify_single(text: str, model: str, system_prompt: str) -> RunResult:
    """
    Отправляет один текст в модель с заданным system-промптом и моделью,
    измеряет время ответа и число потраченных токенов.
    Ожидается, что модель ответит одним словом — меткой категории.
    """
    if not settings.anthropic_api_key:
        raise LLMRunnerError("ANTHROPIC_API_KEY не задан в окружении")

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    start = time.perf_counter()
    try:
        message = client.messages.create(
            model=model,
            max_tokens=20,
            system=system_prompt,
            messages=[{"role": "user", "content": text}],
        )
    except anthropic.APIError as e:
        raise LLMRunnerError(f"Ошибка LLM API: {e}") from e
    latency = time.perf_counter() - start

    predicted = "".join(block.text for block in message.content if block.type == "text").strip().lower()

    return RunResult(
        predicted_label=predicted,
        latency_seconds=latency,
        input_tokens=message.usage.input_tokens,
        output_tokens=message.usage.output_tokens,
    )
