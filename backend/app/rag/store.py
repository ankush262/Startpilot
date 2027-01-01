from collections import Counter
from datetime import datetime
import math
import re
from typing import Protocol
from uuid import uuid4

from app.rag.chunker import chunk_pages
from app.rag.document_loader import extract_pages_from_bytes
from app.rag.embeddings import (
    DefaultEmbeddingProvider,
    EmbeddingProvider,
    cosine_similarity,
)
from app.rag.models import (
    DocumentChunk,
    DocumentProcessingStatus,
    DocumentRecord,
    FolderRecord,
    KBScope,
    PageContent,
    RetrievedChunk,
)

_TOKEN_RE = re.compile(r"[a-z0-9]{2,}")


class FolderAlreadyExistsError(ValueError):
    """Raised when a project already has a folder with the requested name."""


class FolderNotFoundError(LookupError):
    """Raised when a folder does not belong to the requested project."""


class KnowledgeStore(Protocol):
    """Project-isolated hybrid knowledge base interface (swap-ready for pgvector)."""

    async def ingest_bytes(
        self,
        *,
        project_id: str,
        filename: str,
        raw_bytes: bytes,
        kb_scope: KBScope = KBScope.UPLOADED_PDF,
        title: str | None = None,
        competitor_name: str | None = None,
        published_at: datetime | None = None,
        approved_for_kb: bool = True,
    ) -> DocumentRecord: ...

    async def ingest_text(
        self,
        *,
        project_id: str,
        title: str,
        text: str,
        kb_scope: KBScope = KBScope.STARTUP_KB,
        source_url: str | None = None,
        publisher: str | None = None,
        author: str | None = None,
        competitor_name: str | None = None,
        published_at: datetime | None = None,
        page_number: int = 1,
        approved_for_kb: bool = True,
    ) -> DocumentRecord: ...

    async def search(
        self,
        *,
        project_id: str,
        query: str,
        kb_scopes: list[KBScope] | None = None,
        competitor_name: str | None = None,
        approved_only: bool = True,
        top_k: int = 6,
    ) -> list[RetrievedChunk]: ...

    def list_documents(self, project_id: str) -> list[DocumentRecord]: ...
    def delete_document(self, project_id: str, doc_id: str) -> bool: ...
    def create_folder(self, project_id: str, name: str) -> FolderRecord: ...
    def list_folders(self, project_id: str) -> list[FolderRecord]: ...
    def get_folder(self, project_id: str, folder_id: str) -> FolderRecord | None: ...
    def rename_folder(
        self, project_id: str, folder_id: str, name: str
    ) -> FolderRecord | None: ...
    def delete_folder(self, project_id: str, folder_id: str) -> bool: ...
    def move_document(
        self, project_id: str, doc_id: str, folder_id: str | None
    ) -> DocumentRecord | None: ...


class InMemoryHybridKnowledgeStore:
    """In-memory project-isolated knowledge store combining BM25 + vector similarity."""

    def __init__(self, embedder: EmbeddingProvider | None = None) -> None:
        self._embedder = embedder or DefaultEmbeddingProvider()
        self._documents: dict[str, DocumentRecord] = {}
        self._chunks: dict[str, list[DocumentChunk]] = {}
        self._folders: dict[str, FolderRecord] = {}

    async def ingest_bytes(
        self,
        *,
        project_id: str,
        filename: str,
        raw_bytes: bytes,
        kb_scope: KBScope = KBScope.UPLOADED_PDF,
        title: str | None = None,
        competitor_name: str | None = None,
        published_at: datetime | None = None,
        approved_for_kb: bool = True,
    ) -> DocumentRecord:
        """Parse an uploaded file, chunk by page/section, embed, and track status."""
        doc_id = f"doc_{uuid4().hex[:10]}"
        record = DocumentRecord(
            doc_id=doc_id,
            project_id=project_id,
            title=title or filename,
            kb_scope=kb_scope,
            file_name=filename,
            competitor_name=competitor_name,
            published_at=published_at,
            status=DocumentProcessingStatus.PROCESSING,
            approved_for_kb=approved_for_kb,
        )
        self._documents[doc_id] = record

        try:
            pages = extract_pages_from_bytes(filename, raw_bytes)
            return await self._index_pages(record, pages)
        except Exception as exc:
            record.status = DocumentProcessingStatus.FAILED
            record.error_message = str(exc)
            return record

    async def ingest_text(
        self,
        *,
        project_id: str,
        title: str,
        text: str,
        kb_scope: KBScope = KBScope.STARTUP_KB,
        source_url: str | None = None,
        publisher: str | None = None,
        author: str | None = None,
        competitor_name: str | None = None,
        published_at: datetime | None = None,
        page_number: int = 1,
        approved_for_kb: bool = True,
    ) -> DocumentRecord:
        """Index raw text, research paper abstracts, news, or approved artifacts."""
        doc_id = f"doc_{uuid4().hex[:10]}"
        record = DocumentRecord(
            doc_id=doc_id,
            project_id=project_id,
            title=title,
            kb_scope=kb_scope,
            source_url=source_url,
            publisher=publisher,
            author=author,
            competitor_name=competitor_name,
            published_at=published_at,
            status=DocumentProcessingStatus.PROCESSING,
            approved_for_kb=approved_for_kb,
        )
        self._documents[doc_id] = record
        cleaned = (text or "").strip()
        if not cleaned:
            record.status = DocumentProcessingStatus.FAILED
            record.error_message = "Document text is empty."
            return record
        return await self._index_pages(
            record, [PageContent(page_number=page_number, text=cleaned)]
        )

    async def _index_pages(
        self, record: DocumentRecord, pages: list[PageContent]
    ) -> DocumentRecord:
        chunks = chunk_pages(
            pages,
            doc_id=record.doc_id,
            project_id=record.project_id,
            kb_scope=record.kb_scope,
            title=record.title,
            file_name=record.file_name,
            source_url=record.source_url,
            publisher=record.publisher,
            author=record.author,
            competitor_name=record.competitor_name,
            published_at=record.published_at,
        )
        vectors = await self._embedder.embed_texts([c.text for c in chunks])
        for chunk, vec in zip(chunks, vectors):
            chunk.embedding = vec

        self._chunks[record.doc_id] = chunks
        record.page_count = len(pages)
        record.chunk_count = len(chunks)
        record.status = DocumentProcessingStatus.INDEXED
        return record

    async def search(
        self,
        *,
        project_id: str,
        query: str,
        kb_scopes: list[KBScope] | None = None,
        competitor_name: str | None = None,
        approved_only: bool = True,
        top_k: int = 6,
    ) -> list[RetrievedChunk]:
        """Hybrid BM25 lexical + dense cosine similarity retrieval isolated by project."""
        scope_set = set(kb_scopes) if kb_scopes else None
        comp_lower = competitor_name.lower() if competitor_name else None

        candidates: list[DocumentChunk] = []
        for doc_id, record in self._documents.items():
            if record.project_id != project_id:
                continue
            if record.status != DocumentProcessingStatus.INDEXED:
                continue
            if approved_only and not record.approved_for_kb:
                continue
            if scope_set and record.kb_scope not in scope_set:
                continue
            if comp_lower and (record.competitor_name or "").lower() != comp_lower:
                continue
            candidates.extend(self._chunks.get(doc_id, []))

        if not candidates or not query.strip():
            return []

        query_vec = (await self._embedder.embed_texts([query]))[0]
        lexical_scores = self._bm25_scores(query, [c.text for c in candidates])

        scored: list[RetrievedChunk] = []
        for chunk, lex in zip(candidates, lexical_scores):
            sem = cosine_similarity(query_vec, chunk.embedding)
            hybrid = round(0.45 * lex + 0.55 * sem, 4)
            if lex == 0.0 and sem < 0.52:
                continue
            scored.append(
                RetrievedChunk(
                    chunk=chunk,
                    hybrid_score=min(1.0, hybrid),
                    lexical_score=round(lex, 4),
                    semantic_score=round(sem, 4),
                )
            )

        scored.sort(key=lambda r: r.hybrid_score, reverse=True)
        return scored[:top_k]

    def list_documents(self, project_id: str) -> list[DocumentRecord]:
        """Return all document records belonging to a specific project."""
        return [
            doc
            for doc in self._documents.values()
            if doc.project_id == project_id
        ]

    def delete_document(self, project_id: str, doc_id: str) -> bool:
        """Delete a document and its chunks only if owned by project_id."""
        record = self._documents.get(doc_id)
        if not record or record.project_id != project_id:
            return False
        del self._documents[doc_id]
        self._chunks.pop(doc_id, None)
        return True

    def create_folder(self, project_id: str, name: str) -> FolderRecord:
        clean_name = self._clean_folder_name(name)
        if self._folder_name_exists(project_id, clean_name):
            raise FolderAlreadyExistsError("A folder with this name already exists.")
        folder = FolderRecord(
            folder_id=f"folder_{uuid4().hex[:10]}",
            project_id=project_id,
            name=clean_name,
        )
        self._folders[folder.folder_id] = folder
        return folder

    def list_folders(self, project_id: str) -> list[FolderRecord]:
        """Return project folders with current document counts."""
        folders = []
        for folder in self._folders.values():
            if folder.project_id != project_id:
                continue
            count = sum(
                1
                for document in self._documents.values()
                if document.project_id == project_id
                and document.folder_id == folder.folder_id
            )
            folders.append(folder.model_copy(update={"document_count": count}))
        return sorted(folders, key=lambda item: item.name.casefold())

    def get_folder(self, project_id: str, folder_id: str) -> FolderRecord | None:
        folder = self._folders.get(folder_id)
        if not folder or folder.project_id != project_id:
            return None
        return folder

    def rename_folder(
        self, project_id: str, folder_id: str, name: str
    ) -> FolderRecord | None:
        folder = self.get_folder(project_id, folder_id)
        if not folder:
            return None
        clean_name = self._clean_folder_name(name)
        if self._folder_name_exists(project_id, clean_name, exclude_id=folder_id):
            raise FolderAlreadyExistsError("A folder with this name already exists.")
        folder.name = clean_name
        return folder

    def delete_folder(self, project_id: str, folder_id: str) -> bool:
        """Delete a folder while retaining its documents as unfiled project files."""
        folder = self.get_folder(project_id, folder_id)
        if not folder:
            return False
        for document in self._documents.values():
            if document.project_id == project_id and document.folder_id == folder_id:
                document.folder_id = None
        del self._folders[folder_id]
        return True

    def move_document(
        self, project_id: str, doc_id: str, folder_id: str | None
    ) -> DocumentRecord | None:
        document = self._documents.get(doc_id)
        if not document or document.project_id != project_id:
            return None
        if folder_id is not None and not self.get_folder(project_id, folder_id):
            raise FolderNotFoundError("Folder not found for this project.")
        document.folder_id = folder_id
        return document

    @staticmethod
    def _clean_folder_name(name: str) -> str:
        clean_name = name.strip()
        if not clean_name or len(clean_name) > 80:
            raise ValueError("Folder names must be between 1 and 80 characters.")
        return clean_name

    def _folder_name_exists(
        self, project_id: str, name: str, *, exclude_id: str | None = None
    ) -> bool:
        folded_name = name.casefold()
        return any(
            folder.project_id == project_id
            and folder.folder_id != exclude_id
            and folder.name.casefold() == folded_name
            for folder in self._folders.values()
        )

    @staticmethod
    def _bm25_scores(query: str, docs: list[str]) -> list[float]:
        """Compute normalized BM25 scores in [0.0, 1.0] across candidate chunks."""
        q_tokens = _TOKEN_RE.findall(query.lower())
        if not q_tokens or not docs:
            return [0.0] * len(docs)

        tokenized_docs = [_TOKEN_RE.findall(d.lower()) for d in docs]
        avgdl = sum(len(d) for d in tokenized_docs) / max(1, len(tokenized_docs))
        n_docs = len(tokenized_docs)

        df: Counter[str] = Counter()
        for tokens in tokenized_docs:
            for tok in set(tokens):
                df[tok] += 1

        k1 = 1.5
        b = 0.75
        raw_scores: list[float] = []
        for tokens in tokenized_docs:
            tf = Counter(tokens)
            dl = len(tokens)
            score = 0.0
            for qt in q_tokens:
                freq = tf.get(qt, 0)
                if freq == 0:
                    continue
                idf = math.log(1.0 + (n_docs - df[qt] + 0.5) / (df[qt] + 0.5))
                denom = freq + k1 * (1.0 - b + b * (dl / max(1.0, avgdl)))
                score += idf * (freq * (k1 + 1.0)) / denom
            raw_scores.append(score)

        max_score = max(raw_scores) if raw_scores else 0.0
        if max_score <= 0.0:
            return [0.0] * len(docs)
        return [s / max_score for s in raw_scores]
