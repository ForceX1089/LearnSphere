from uuid import UUID

from fastapi import APIRouter

from app.features.vector_store import service


router = APIRouter(
    prefix="/vector-store",
    tags=["Vector Store"]
)


@router.post(
    "/documents/{document_id}/index"
)
def index_document(
    document_id: UUID,
    subject_id: UUID,
    chunks: list[str]
):
    return service.add_document_chunks(
        document_id=document_id,
        subject_id=subject_id,
        chunks=chunks
    )


@router.get(
    "/search"
)
def search(
    query: str,
    subject_id: UUID | None = None,
    document_id: UUID | None = None,
    n_results: int = 5
):
    return service.search_documents(
        query=query,
        subject_id=subject_id,
        document_id=document_id,
        n_results=n_results
    )