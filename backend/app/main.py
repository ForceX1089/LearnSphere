from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.features.subjects.router import router as subjects_router
from app.features.documents.router import router as documents_router
from app.features.topics.router import router as topics_router
from app.features.quizzes.router import router as quizzes_router
from app.features.user_topic_progress.router import (
    router as progress_router
)
from app.features.document_processing.router import (
    router as document_processing_router
)
from app.features.vector_store.router import (
    router as vector_store_router
)
from app.features.flashcards.router import router as flashcards_router

from app.features.ai.router import router as ai_router
from app.features.conversations.router import (
    router as conversations_router
)
from app.features.cvs.router import router as cvs_router
from app.features.auth.router import router as auth_router



from app.features.users.model import User


app = FastAPI(
    title="LearnSphere API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Autorise toutes les origines (Flutter Web, Windows, Android)
    allow_credentials=True,
    allow_methods=["*"],  # Autorise toutes les méthodes (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Autorise tous les en-têtes (Authorization, Content-Type, etc.)
)

app.include_router(subjects_router)
app.include_router(documents_router)
app.include_router(topics_router)
app.include_router(progress_router)
app.include_router(quizzes_router)
app.include_router(flashcards_router)
app.include_router(document_processing_router)
app.include_router(vector_store_router)
app.include_router(ai_router)
app.include_router(conversations_router)
app.include_router(cvs_router)
app.include_router(auth_router)

@app.get("/")
def root():
    return {
        "message": "LearnSphere API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


@app.get("/health/database")
def database_health(
    db: Session = Depends(get_db)
):
    result = db.execute(text("SELECT 1"))

    return {
        "status": "ok",
        "database": result.scalar()
    }