from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

# ⚠️ adapte cet import selon l'emplacement réel de ta fonction get_db
from app.database.connection import get_db

from app.features.auth.schema import (
    RegisterRequest,
    LoginRequest,
    ProfileUpdateRequest,
    TokenResponse,
    UserResponse,
)
from app.features.auth.service import (
    register_user,
    authenticate_user,
    build_token_for_user,
    update_user_profile,
)
from app.features.auth.dependencies import get_current_user
from app.features.users.model import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    user = register_user(db, data)
    token = build_token_for_user(user)
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, data)
    token = build_token_for_user(user)
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UserResponse)
def update_me(
    data: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return update_user_profile(db, current_user, data)
