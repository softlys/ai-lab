import json
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd

from eval.dataset import Example
from eval.llm_runner import classify_single
from eval.metrics import accuracy, estimate_cost_usd, macro_f1


@dataclass
class RunConfig:
    name: str
    model: str
    system_prompt: str


def run_evaluation(examples: list[Example], configs: list[RunConfig]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Прогоняет весь датасет через каждую конфигурацию (модель + промпт).
    Возвращает (summary_df, details_df):
    - summary_df: агрегированные метрики по каждой конфигурации
    - details_df: результат по каждому отдельному примеру (для отладки)
    """
    summary_rows = []
    detail_rows = []

    for config in configs:
        y_true, y_pred = [], []
        total_input_tokens = total_output_tokens = 0
        latencies = []

        for example in examples:
            result = classify_single(example.text, config.model, config.system_prompt)

            y_true.append(example.true_label)
            y_pred.append(result.predicted_label)
            total_input_tokens += result.input_tokens
            total_output_tokens += result.output_tokens
            latencies.append(result.latency_seconds)

            detail_rows.append(
                {
                    "run": config.name,
                    "text": example.text,
                    "true_label": example.true_label,
                    "predicted_label": result.predicted_label,
                    "correct": example.true_label == result.predicted_label,
                    "latency_seconds": round(result.latency_seconds, 3),
                }
            )

        summary_rows.append(
            {
                "run": config.name,
                "model": config.model,
                "accuracy": round(accuracy(y_true, y_pred), 4),
                "macro_f1": round(macro_f1(y_true, y_pred), 4),
                "avg_latency_seconds": round(sum(latencies) / len(latencies), 3) if latencies else 0.0,
                "total_cost_usd": round(estimate_cost_usd(config.model, total_input_tokens, total_output_tokens), 6),
                "examples_count": len(examples),
            }
        )

    return pd.DataFrame(summary_rows), pd.DataFrame(detail_rows)


def load_configs(path: str | Path) -> list[RunConfig]:
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    return [RunConfig(**run) for run in data["runs"]]
