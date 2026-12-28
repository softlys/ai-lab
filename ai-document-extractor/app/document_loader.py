from io import BytesIO

from pypdf import PdfReader


class UnsupportedFileTypeError(Exception):
    pass


def extract_text(filename: str, content: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        try:
            return _extract_pdf(content)
        except Exception as exc:
            raise UnsupportedFileTypeError("Unreadable or encrypted PDF") from exc
    if lower.endswith(".txt"):
        try:
            return content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise UnsupportedFileTypeError("TXT input must use UTF-8") from exc
    raise UnsupportedFileTypeError(f"Неподдерживаемый тип файла: {filename} (нужен .pdf или .txt)")


def _extract_pdf(content: bytes) -> str:
    reader = PdfReader(BytesIO(content))
    pages_text = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages_text)
