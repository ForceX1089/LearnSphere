from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.features.document_processing import service
from app.features.documents import service as document_service


router = APIRouter(
    prefix="/document-processing",
    tags=["Document Processing"]
)


@router.post(
    "/{document_id}/extract"
)
def extract_document(
    document_id: UUID,
    db: Session = Depends(get_db)
):
    document = document_service.get_document_by_id(
        db,
        document_id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = service.get_document_file_path(
        document
    )

    text = service.extract_text_from_pdf(
        file_path
    )

    chunks = service.split_text_into_chunks(
        text
    )

    return {
        "document_id": document_id,
        "text_length": len(text),
        "chunks_count": len(chunks),
        "chunks": chunks
    }



@router.post(
    "/{document_id}/process"
)
def process_document(
    document_id: UUID,
    db: Session = Depends(get_db)
):
    document = document_service.get_document_by_id(
        db,
        document_id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return service.process_document(
        db,
        document
    )