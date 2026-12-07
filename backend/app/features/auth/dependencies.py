from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

# ⚠️ adapte cet import selon l'emplacement réel de ta fonction get_db
from app.database.connection import get_db

# ⚠️ adapte ce chemin si ton modèle User est ailleurs
from app.features.users.model import User

from app.features.auth.security import decode_access_token

# Remplace OAuth2PasswordBearer par HTTPBearer pour avoir la case texte dans Swagger
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Impossible de valider les identifiants.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token = credentials.credentials  # Extrait le token transmis dans le header Authorization

    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception

    user_id = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception

    return user