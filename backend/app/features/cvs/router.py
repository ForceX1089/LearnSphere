from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile
)
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.features.cvs import service
from app.features.cvs.schema import CVResponse,InterviewRequest
from app.features.auth.dependencies import get_current_user
from app.features.users.model import User


router = APIRouter(
    prefix="/cvs",
    tags=["CVs"]
)


@router.post(
    "",
    response_model=CVResponse
)
async def create_cv(
    title: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    file_content = await file.read()

    try:
        return service.create_cv(
            db=db,
            user_id=current_user.id,
            title=title,
            file_name=file.filename,
            file_content=file_content
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.get(
    "/me",
    response_model=list[CVResponse]
)
def get_cvs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return service.get_cvs(
        db,
        current_user.id
    )


@router.get(
    "/{cv_id}",
    response_model=CVResponse
)
def get_cv(
    cv_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cv = service.get_cv(
        db,
        cv_id,
        current_user.id
    )

    if not cv:
        raise HTTPException(
            status_code=404,
            detail="CV not found"
        )

    return cv


@router.delete(
    "/{cv_id}"
)
def delete_cv(
    cv_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cv = service.get_cv(
        db,
        cv_id,
        current_user.id
    )

    if not cv:
        raise HTTPException(
            status_code=404,
            detail="CV not found"
        )

    service.delete_cv(
        db,
        cv
    )

    return {
        "message": "CV deleted successfully"
    }



@router.post(
    "/{cv_id}/analyze"
)
def analyze_cv(
    cv_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return service.analyze_cv_by_id(
        db=db,
        cv_id=cv_id,
        user_id=current_user.id
    )




@router.post(
    "/{cv_id}/interview"
)
def generate_interview(
    cv_id: UUID,
    request: InterviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return service.generate_cv_interview(
        db=db,
        cv_id=cv_id,
        user_id=current_user.id,
        job_title=request.job_title,
        number_of_questions=request.number_of_questions
    )