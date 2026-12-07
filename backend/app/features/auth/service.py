from fastapi import HTTPException, status
from sqlalchemy.orm import Session

# ⚠️ adapte ce chemin si ton modèle User est ailleurs
from app.features.users.model import User

from app.features.auth.schema import (
    LoginRequest,
    ProfileUpdateRequest,
    RegisterRequest
)
from app.features.auth.security import (
    hash_password,
    verify_password,
    create_access_token,
)


def register_user(db: Session, data: RegisterRequest) -> User:
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un compte existe déjà avec cet email.",
        )

    user = User(
        first_name=data.first_name,
        last_name=data.last_name,
        email=data.email,
        password_hash=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, data: LoginRequest) -> User:
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect.",
        )
    return user


def update_user_profile(
    db: Session,
    user: User,
    data: ProfileUpdateRequest
) -> User:
    existing_user = (
        db.query(User)
        .filter(
            User.email == data.email,
            User.id != user.id
        )
        .first()
    )
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un compte existe déjà avec cet email.",
        )

    user.first_name = data.first_name.strip()
    user.last_name = data.last_name.strip()
    user.email = data.email
    db.commit()
    db.refresh(user)
    return user


def build_token_for_user(user: User) -> str:
    return create_access_token(data={"sub": str(user.id)})
