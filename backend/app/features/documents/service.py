from pathlib import Path
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.features.documents import repository
from app.features.documents.model import Document


STORAGE_DIR = Path("storage/documents")
STORAGE_DIR.mkdir(parents=True, exist_ok=True)


def create_document(
    db: Session,
    subject_id: UUID,
    title: str,
    description: str | None,
    document_type: str,
    file_name: str,
    file_content: bytes
):
    document_id = uuid4()

    original_extension = Path(file_name).suffix

    file_extension = original_extension.lower()

    stored_file_name = f"{document_id}{file_extension}"

    file_path = STORAGE_DIR / stored_file_name

    file_path.write_bytes(file_content)

    document = Document(
        id=document_id,
        subject_id=subject_id,

        title=title,
        description=description,

        file_name=file_name,
        file_extension=file_extension,

        file_size=len(file_content),

        document_type=document_type,

        processed=False
    )
    if not file_name.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    return repository.create_document(
        db,
        document
    )


def get_documents(
    db: Session,
    subject_id: UUID
):
    return repository.get_documents(
        db,
        subject_id
    )


def get_document(
    db: Session,
    document_id: UUID,
    subject_id: UUID
):
    return repository.get_document(
        db,
        document_id,
        subject_id
    )


def delete_document(
    db: Session,
    document: Document
):
    file_path = (
        STORAGE_DIR /
        f"{document.id}{document.file_extension}"
    )

    if file_path.exists():
        file_path.unlink()

    repository.delete_document(
        db,
        document
    )


def get_document_by_id(
    db: Session,
    document_id: UUID
):
    return repository.get_document_by_id(
        db,
        document_id
    )