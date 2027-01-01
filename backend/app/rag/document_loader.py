from io import BytesIO
from pathlib import Path

from pypdf import PdfReader

from app.rag.models import PageContent

SUPPORTED_EXTENSIONS = frozenset({".pdf", ".txt", ".md", ".markdown", ".json", ".csv"})


class UnsupportedDocumentError(ValueError):
    """Raised when an uploaded file format or payload cannot be parsed."""


def extract_pages_from_bytes(filename: str, raw_bytes: bytes) -> list[PageContent]:
    """Extract page-numbered text from PDF, Markdown, TXT, JSON, or CSV bytes."""
    ext = Path(filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise UnsupportedDocumentError(
            f"Unsupported file extension '{ext or '(none)'}'. Supported: {sorted(SUPPORTED_EXTENSIONS)}"
        )

    if not raw_bytes:
        raise UnsupportedDocumentError("Uploaded file is empty.")

    if ext == ".pdf":
        try:
            reader = PdfReader(BytesIO(raw_bytes))
        except Exception as exc:
            raise UnsupportedDocumentError(f"Failed to parse PDF '{filename}': {exc}") from exc

        pages: list[PageContent] = []
        for idx, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append(PageContent(page_number=idx, text=text))
        if not pages:
            raise UnsupportedDocumentError(
                f"PDF '{filename}' contains no extractable text (may require OCR)."
            )
        return pages

    try:
        decoded = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        decoded = raw_bytes.decode("latin-1", errors="replace")

    cleaned = decoded.strip()
    if not cleaned:
        raise UnsupportedDocumentError(f"Document '{filename}' has no readable text.")
    return [PageContent(page_number=1, text=cleaned)]
