from pathlib import Path
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.features.cvs import repository
from app.features.cvs.model import CV
from fastapi import HTTPException

from app.features.document_processing.service import (
    extract_text_from_pdf
)

from app.features.cvs.ai_service import analyze_cv,generate_interview_analysis


STORAGE_DIR = Path("storage/cvs")
STORAGE_DIR.mkdir(parents=True, exist_ok=True)


def create_cv(
    db: Session,
    user_id: UUID,
    title: str,
    file_name: str,
    file_content: bytes
):
    if not file_name.lower().endswith(".pdf"):
        raise ValueError(
            "Only PDF files are supported."
        )

    cv_id = uuid4()

    file_extension = Path(file_name).suffix.lower()

    stored_file_name = (
        f"{cv_id}{file_extension}"
    )

    file_path = STORAGE_DIR / stored_file_name

    file_path.write_bytes(file_content)

    cv = CV(
        id=cv_id,
        user_id=user_id,
        title=title,
        file_name=file_name,
        file_extension=file_extension,
        file_size=len(file_content)
    )

    return repository.create_cv(
        db,
        cv
    )


def get_cvs(
    db: Session,
    user_id: UUID
):
    return repository.get_cvs(
        db,
        user_id
    )


def get_cv(
    db: Session,
    cv_id: UUID,
    user_id: UUID
):
    return repository.get_cv(
        db,
        cv_id,
        user_id
    )


def delete_cv(
    db: Session,
    cv: CV
):
    file_path = (
        STORAGE_DIR /
        f"{cv.id}{cv.file_extension}"
    )

    if file_path.exists():
        file_path.unlink()

    repository.delete_cv(
        db,
        cv
    )


def get_cv_by_id(
    db: Session,
    cv_id: UUID
):
    return repository.get_cv_by_id(
        db,
        cv_id
    )



def analyze_cv_by_id(
    db: Session,
    cv_id: UUID,
    user_id: UUID
):
    cv = repository.get_cv(
        db,
        cv_id,
        user_id
    )

    if not cv:
        raise HTTPException(
            status_code=404,
            detail="CV not found"
        )

    file_path = (
        STORAGE_DIR /
        f"{cv.id}{cv.file_extension}"
    )

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="CV file not found"
        )

    text = extract_text_from_pdf(
        file_path
    )

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from CV"
        )

    analysis = analyze_cv(
        text
    )

    return {
        "cv_id": cv.id,
        "analysis": analysis
    }



def generate_cv_interview(
    db: Session,
    cv_id: UUID,
    user_id: UUID,
    job_title: str,
    number_of_questions: int
):
    cv = repository.get_cv(
        db,
        cv_id,
        user_id
    )

    if not cv:
        raise HTTPException(
            status_code=404,
            detail="CV not found"
        )

    file_path = (
        STORAGE_DIR /
        f"{cv.id}{cv.file_extension}"
    )

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="CV file not found"
        )

    text = extract_text_from_pdf(
        file_path
    )

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from CV"
        )

    analysis = generate_interview_analysis(
        cv_text=text,
        job_title=job_title,
        number_of_questions=number_of_questions
    )

    return {
        "cv_id": cv.id,
        "analysis": analysis
    }