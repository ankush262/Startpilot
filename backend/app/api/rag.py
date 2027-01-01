from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.api.intelligence import get_intelligence_service
from app.rag.models import DocumentRecord, FolderRecord, KBScope
from app.rag.store import FolderAlreadyExistsError, FolderNotFoundError
from app.schemas.files import DocumentFolderRequest, FolderNameRequest
from app.schemas.rag_assistant import TextIngestRequest
from app.services.intelligence_service import IntelligenceService

router = APIRouter(prefix="/rag", tags=["Knowledge Base & RAG"])


@router.post("/documents/upload", response_model=DocumentRecord)
async def upload_document(
    project_id: str = Form(...),
    folder_id: str | None = Form(None),
    kb_scope: KBScope = Form(KBScope.UPLOADED_PDF),
    title: str | None = Form(None),
    competitor_name: str | None = Form(None),
    approved_for_kb: bool = Form(True),
    file: UploadFile = File(...),
    service: IntelligenceService = Depends(get_intelligence_service),
) -> DocumentRecord:
    """Upload a PDF/Markdown/TXT/JSON/CSV file into a project's isolated KB (FR-021)."""
    if folder_id and not service.get_project_folder(project_id, folder_id):
        raise HTTPException(status_code=404, detail="Folder not found for this project.")
    raw_bytes = await file.read()
    document = await service.upload_document(
        project_id=project_id,
        filename=file.filename or "uploaded_document.txt",
        raw_bytes=raw_bytes,
        kb_scope=kb_scope,
        title=title,
        competitor_name=competitor_name,
        approved_for_kb=approved_for_kb,
    )
    if folder_id:
        try:
            moved_document = service.move_project_document(
                project_id, document.doc_id, folder_id
            )
        except FolderNotFoundError as exc:
            service.delete_project_document(project_id, document.doc_id)
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        if not moved_document:
            service.delete_project_document(project_id, document.doc_id)
            raise HTTPException(status_code=404, detail="Uploaded document not found.")
        return moved_document
    return document


@router.post("/documents/ingest-text", response_model=list[DocumentRecord])
async def ingest_text_documents(
    request: TextIngestRequest,
    service: IntelligenceService = Depends(get_intelligence_service),
) -> list[DocumentRecord]:
    """Ingest structured text, papers, news, or approved artifacts into project KB."""
    return await service.ingest_text_items(request)


@router.get("/projects/{project_id}/documents", response_model=list[DocumentRecord])
async def list_project_documents(
    project_id: str,
    service: IntelligenceService = Depends(get_intelligence_service),
) -> list[DocumentRecord]:
    """List documents and indexing statuses for a specific project."""
    return service.list_project_documents(project_id)


@router.post(
    "/projects/{project_id}/folders",
    response_model=FolderRecord,
    status_code=201,
)
async def create_project_folder(
    project_id: str,
    request: FolderNameRequest,
    service: IntelligenceService = Depends(get_intelligence_service),
) -> FolderRecord:
    try:
        return service.create_project_folder(project_id, request.name)
    except FolderAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get(
    "/projects/{project_id}/folders",
    response_model=list[FolderRecord],
)
async def list_project_folders(
    project_id: str,
    service: IntelligenceService = Depends(get_intelligence_service),
) -> list[FolderRecord]:
    return service.list_project_folders(project_id)


@router.patch(
    "/projects/{project_id}/folders/{folder_id}",
    response_model=FolderRecord,
)
async def rename_project_folder(
    project_id: str,
    folder_id: str,
    request: FolderNameRequest,
    service: IntelligenceService = Depends(get_intelligence_service),
) -> FolderRecord:
    try:
        folder = service.rename_project_folder(project_id, folder_id, request.name)
    except FolderAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found for this project.")
    return folder


@router.delete("/projects/{project_id}/folders/{folder_id}")
async def delete_project_folder(
    project_id: str,
    folder_id: str,
    service: IntelligenceService = Depends(get_intelligence_service),
) -> dict[str, bool]:
    deleted = service.delete_project_folder(project_id, folder_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Folder not found for this project.")
    return {"deleted": True}


@router.patch(
    "/projects/{project_id}/documents/{doc_id}/folder",
    response_model=DocumentRecord,
)
async def move_project_document(
    project_id: str,
    doc_id: str,
    request: DocumentFolderRequest,
    service: IntelligenceService = Depends(get_intelligence_service),
) -> DocumentRecord:
    try:
        document = service.move_project_document(
            project_id, doc_id, request.folder_id
        )
    except FolderNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if not document:
        raise HTTPException(status_code=404, detail="Document not found for this project.")
    return document


@router.delete("/projects/{project_id}/documents/{doc_id}")
async def delete_project_document(
    project_id: str,
    doc_id: str,
    service: IntelligenceService = Depends(get_intelligence_service),
) -> dict[str, bool]:
    """Delete a document from a project's knowledge base."""
    deleted = service.delete_project_document(project_id, doc_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found for this project.")
    return {"deleted": True}
