from pathlib import Path

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.features.vector_store import service as vector_service


STORAGE_DIR = Path("storage/documents")


def get_document_file_path(document):
    file_path = (
        STORAGE_DIR /
        f"{document.id}{document.file_extension}"
    )

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Document file not found"
        )

    return file_path


def extract_text_from_pdf(file_path: Path):
    import fitz

    pdf = fitz.open(file_path)

    pages = []

    for page in pdf:
        text = page.get_text()

        if text.strip():
            pages.append(text)

    pdf.close()

    return "\n\n".join(pages)


def split_text_into_chunks(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200
):
    if not text.strip():
        return []

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        start = end - overlap

    return chunks


def process_document(
    db: Session,
    document
):
    file_path = get_document_file_path(
        document
    )

    text = extract_text_from_pdf(
        file_path
    )

    chunks = split_text_into_chunks(
        text
    )

    vector_result = vector_service.add_document_chunks(
        document_id=document.id,
        subject_id=document.subject_id,
        chunks=chunks
    )

    document.processed = True
    db.commit()
    db.refresh(document)

    return {
        "document_id": str(document.id),
        "text_length": len(text),
        "chunks_count": len(chunks),
        "vector_store": vector_result
    }