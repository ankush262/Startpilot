# 07 — RAG & Research Engine

## Project files and folders

Project documents are uploaded to the RAG knowledge base and can be organized with project-scoped folders. Supported upload formats are PDF, Markdown, TXT, JSON, and CSV.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/v1/rag/documents/upload` | Upload and index a document; optional multipart `folder_id` assigns it to a folder. |
| `GET` | `/api/v1/rag/projects/{project_id}/documents` | List documents and indexing status. |
| `DELETE` | `/api/v1/rag/projects/{project_id}/documents/{doc_id}` | Delete a document and its indexed chunks. |
| `POST` | `/api/v1/rag/projects/{project_id}/folders` | Create a folder with a unique project-local name. |
| `GET` | `/api/v1/rag/projects/{project_id}/folders` | List folders, including document counts. |
| `PATCH` | `/api/v1/rag/projects/{project_id}/folders/{folder_id}` | Rename a folder. |
| `DELETE` | `/api/v1/rag/projects/{project_id}/folders/{folder_id}` | Delete a folder; its documents are retained as unfiled files. |
| `PATCH` | `/api/v1/rag/projects/{project_id}/documents/{doc_id}/folder` | Move a document; send `{"folder_id": null}` to unfile it. |
| `POST` | `/api/v1/agents/rag-assistant/run` | Ask a project-scoped question and return grounded answers with source details. |

Folder and document access is scoped to the supplied project ID. The current knowledge store is in-memory, so uploaded documents and folders are lost when the backend process restarts; durable storage is a separate persistence task.
