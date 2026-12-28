import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Example:
    text: str
    true_label: str


def load_dataset(path: str | Path) -> list[Example]:
    """
    Датасет — файл в формате JSONL, каждая строка:
    {"text": "...", "true_label": "..."}
    """
    path = Path(path)
    examples = []
    with path.open(encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f"Некорректный JSON в строке {line_number} файла {path}: {e}") from e

            if "text" not in data or "true_label" not in data:
                raise ValueError(
                    f"Строка {line_number} должна содержать поля 'text' и 'true_label', получено: {data}"
                )
            examples.append(Example(text=data["text"], true_label=data["true_label"]))

    if not examples:
        raise ValueError(f"Датасет {path} пуст")

    return examples
