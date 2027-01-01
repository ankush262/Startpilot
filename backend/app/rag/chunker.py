from datetime import datetime
import re
from uuid import uuid4

from app.rag.models import DocumentChunk, KBScope, PageContent

_HEADING_RE = re.compile(r"^\s{0,3}(#{1,6}\s+.+|[A-Z][A-Za-z0-9\s/&-]{3,60}:)\s*$")


def chunk_pages(
    pages: list[PageContent],
    *,
    doc_id: str,
    project_id: str,
    kb_scope: KBScope,
    title: str,
    file_name: str | None = None,
    source_url: str | None = None,
    publisher: str | None = None,
    author: str | None = None,
    competitor_name: str | None = None,
    published_at: datetime | None = None,
    chunk_size: int = 800,
    chunk_overlap: int = 120,
) -> list[DocumentChunk]:
    """Split pages into overlapping chunks while preserving page and section metadata."""
    chunks: list[DocumentChunk] = []
    current_section: str | None = None

    for page in pages:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", page.text) if p.strip()]
        buffer = ""

        for para in paragraphs:
            first_line = para.splitlines()[0].strip()
            if _HEADING_RE.match(first_line):
                current_section = first_line.lstrip("#").strip().rstrip(":")

            if len(buffer) + len(para) + 2 <= chunk_size:
                buffer = f"{buffer}\n\n{para}".strip() if buffer else para
            else:
                if buffer:
                    chunks.append(
                        _make_chunk(
                            doc_id=doc_id,
                            project_id=project_id,
                            kb_scope=kb_scope,
                            title=title,
                            file_name=file_name,
                            source_url=source_url,
                            publisher=publisher,
                            author=author,
                            competitor_name=competitor_name,
                            published_at=published_at,
                            page_number=page.page_number,
                            section_heading=current_section,
                            text=buffer,
                        )
                    )
                if len(para) > chunk_size:
                    for slice_text in _slice_long_text(para, chunk_size, chunk_overlap):
                        chunks.append(
                            _make_chunk(
                                doc_id=doc_id,
                                project_id=project_id,
                                kb_scope=kb_scope,
                                title=title,
                                file_name=file_name,
                                source_url=source_url,
                                publisher=publisher,
                                author=author,
                                competitor_name=competitor_name,
                                published_at=published_at,
                                page_number=page.page_number,
                                section_heading=current_section,
                                text=slice_text,
                            )
                        )
                    buffer = ""
                else:
                    overlap_tail = buffer[-chunk_overlap:] if buffer and chunk_overlap > 0 else ""
                    buffer = f"{overlap_tail}\n{para}".strip() if overlap_tail else para

        if buffer:
            chunks.append(
                _make_chunk(
                    doc_id=doc_id,
                    project_id=project_id,
                    kb_scope=kb_scope,
                    title=title,
                    file_name=file_name,
                    source_url=source_url,
                    publisher=publisher,
                    author=author,
                    competitor_name=competitor_name,
                    published_at=published_at,
                    page_number=page.page_number,
                    section_heading=current_section,
                    text=buffer,
                )
            )

    return chunks


def _slice_long_text(text: str, size: int, overlap: int) -> list[str]:
    step = max(1, size - overlap)
    return [text[i : i + size].strip() for i in range(0, len(text), step) if text[i : i + size].strip()]


def _make_chunk(
    *,
    doc_id: str,
    project_id: str,
    kb_scope: KBScope,
    title: str,
    file_name: str | None,
    source_url: str | None,
    publisher: str | None,
    author: str | None,
    competitor_name: str | None,
    published_at: datetime | None,
    page_number: int,
    section_heading: str | None,
    text: str,
) -> DocumentChunk:
    return DocumentChunk(
        chunk_id=f"chk_{uuid4().hex[:12]}",
        doc_id=doc_id,
        project_id=project_id,
        kb_scope=kb_scope,
        title=title,
        file_name=file_name,
        source_url=source_url,
        publisher=publisher,
        author=author,
        competitor_name=competitor_name,
        published_at=published_at,
        page_number=page_number,
        section_heading=section_heading,
        text=text,
    )
