from uuid import UUID

from sqlalchemy.orm import Session

from app.features.documents.model import Document


def create_document(
    db: Session,
    document: Document
):
    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def get_documents(
    db: Session,
    subject_id: UUID
):
    return (
        db.query(Document)
        .filter(Document.subject_id == subject_id)
        .all()
    )


def get_document(
    db: Session,
    document_id: UUID,
    subject_id: UUID
):
    return (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.subject_id == subject_id
        )
        .first()
    )


def get_document_by_id(
    db: Session,
    document_id: UUID
):
    return (
        db.query(Document)
        .filter(
            Document.id == document_id
        )
        .first()
    )

def delete_document(
    db: Session,
    document: Document
):
    db.delete(document)
    db.commit()