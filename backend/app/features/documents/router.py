from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.features.documents import service
from app.features.documents.schema import DocumentResponse


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.get(
    "/{document_id}/file"
)
def view_document_file(
    document_id: UUID,
    subject_id: UUID,
    db: Session = Depends(get_db)
):
    document = service.get_document(
        db,
        document_id,
        subject_id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = service.STORAGE_DIR / f"{document.id}{document.file_extension}"

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Document file not found"
        )

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=document.file_name,
        content_disposition_type="inline"
    )


@router.post(
    "",
    response_model=DocumentResponse
)
async def create_document(
    subject_id: UUID = Form(...),
    title: str = Form(...),
    document_type: str = Form("Other"),
    description: str | None = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    file_content = await file.read()

    return service.create_document(
        db=db,
        subject_id=subject_id,
        title=title,
        description=description,
        document_type=document_type,
        file_name=file.filename,
        file_content=file_content
    )


@router.get(
    "/subject/{subject_id}",
    response_model=list[DocumentResponse]
)
def get_documents(
    subject_id: UUID,
    db: Session = Depends(get_db)
):
    return service.get_documents(
        db,
        subject_id
    )


@router.get(
    "/{document_id}",
    response_model=DocumentResponse
)
def get_document(
    document_id: UUID,
    subject_id: UUID,
    db: Session = Depends(get_db)
):
    document = service.get_document(
        db,
        document_id,
        subject_id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return document


@router.delete(
    "/{document_id}"
)
def delete_document(
    document_id: UUID,
    subject_id: UUID,
    db: Session = Depends(get_db)
):
    document = service.get_document(
        db,
        document_id,
        subject_id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    service.delete_document(
        db,
        document
    )

    return {
        "message": "Document deleted successfully"
    }