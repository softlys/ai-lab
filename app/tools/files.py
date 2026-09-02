from pathlib import Path

WORKSPACE_DIR = Path(__file__).resolve().parent.parent.parent / "workspace"


class FileToolError(Exception):
    pass


def _safe_path(filename: str) -> Path:
    # Защита от выхода за пределы workspace/ (path traversal, например "../../secret").
    candidate = (WORKSPACE_DIR / filename).resolve()
    if WORKSPACE_DIR.resolve() not in candidate.parents and candidate != WORKSPACE_DIR.resolve():
        raise FileToolError("Доступ разрешён только к файлам внутри workspace/")
    if not candidate.exists() or not candidate.is_file():
        raise FileToolError(f"Файл не найден: {filename}")
    return candidate


def list_files() -> list[str]:
    if not WORKSPACE_DIR.exists():
        return []
    return sorted(p.name for p in WORKSPACE_DIR.iterdir() if p.is_file())


def read_file(filename: str) -> str:
    path = _safe_path(filename)
    return path.read_text(encoding="utf-8", errors="ignore")
