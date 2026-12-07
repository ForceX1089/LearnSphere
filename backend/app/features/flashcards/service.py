from uuid import UUID

import json

from sqlalchemy.orm import Session
from app.features.ai.ollama import generate_json

from app.features.flashcards import repository
from app.features.flashcards.model import Flashcard
from app.features.flashcards.schema import (
    FlashcardCreate,
    FlashcardUpdate,
    GeneratedFlashcards,
    SaveGeneratedFlashcardsRequest
)
from app.features.vector_store.service import (
    search_document_chunks
)


def build_context(chunks: list[str]) -> str:
    return "\n\n---\n\n".join(chunks)

def create_flashcard(
    db: Session,
    data: FlashcardCreate
):
    flashcard = Flashcard(
        subject_id=data.subject_id,
        topic_id=data.topic_id,

        question=data.question,
        answer=data.answer,

    )

    return repository.create_flashcard(
        db,
        flashcard
    )


def get_flashcards(
    db: Session,
    subject_id: UUID,
    topic_id: UUID | None = None
):
    return repository.get_flashcards(
        db,
        subject_id,
        topic_id
    )


def get_flashcard(
    db: Session,
    flashcard_id: UUID
):
    return repository.get_flashcard(
        db,
        flashcard_id
    )


def update_flashcard(
    db: Session,
    flashcard: Flashcard,
    data: FlashcardUpdate
):
    values = data.model_dump(
        exclude_unset=True
    )

    for key, value in values.items():
        setattr(
            flashcard,
            key,
            value
        )

    return repository.update_flashcard(
        db,
        flashcard
    )


def delete_flashcard(
    db: Session,
    flashcard: Flashcard
):
    repository.delete_flashcard(
        db,
        flashcard
    )




def build_flashcards_prompt(
    context: str,
    number_of_flashcards: int
) -> str:

    return f"""
Tu es l'assistant d'étude de LearnSphere.

Crée exactement {number_of_flashcards} flashcards
en t'aidant du contexte fourni.

Chaque flashcard contient :

- "question" : une question courte et claire ;
- "answer" : la réponse correspondante.

RÈGLES :

1. Les informations doivent provenir du contexte.

2. La question doit tester une notion importante du cours.

3. Le answer doit répondre directement à la question.

4. Les réponses doivent être suffisamment précises pour
   permettre à un étudiant de réviser.

5. Évite les questions triviales.

6. Évite de créer plusieurs flashcards portant exactement
   sur la même notion.

7. Utilise des formulations différentes lorsque plusieurs
   notions doivent être couvertes.

8. N'ajoute aucune difficulté, catégorie ou métadonnée.

9. Retourne uniquement le JSON demandé.

FORMAT JSON EXIGÉ :
Tu dois impérativement retourner un dictionnaire JSON avec la clé "flashcards" :

{{
  "flashcards": [
    {{
      "question": "Question ici ?",
      "answer": "Réponse ici."
    }}
  ]
}}

CONTEXTE DU COURS :

{context}
""".strip()



def generate_flashcards(
    context: str,
    number_of_flashcards: int
):
    prompt = build_flashcards_prompt(
        context=context,
        number_of_flashcards=number_of_flashcards
    )

    schema = GeneratedFlashcards.model_json_schema()

    raw_response = generate_json(
        prompt=prompt,
        schema=schema
    )

    data = json.loads(raw_response)

    flashcards = GeneratedFlashcards.model_validate(
        data
    )

    return flashcards

def create_ai_flashcards(
    subject_id=None,
    document_id=None,
    number_of_flashcards=10
):
    chunks = search_document_chunks(
        query=(
            "définitions, concepts, propriétés, "
            "formules et notions importantes du cours"
        ),
        subject_id=subject_id,
        document_id=document_id,
        n_results=20
    )

    if not chunks:
        raise ValueError(
            "Aucun contenu trouvé pour générer les flashcards."
        )

    context = build_context(chunks)

    return generate_flashcards(
        context=context,
        number_of_flashcards=number_of_flashcards
    )



def save_generated_flashcards(
    db: Session,
    data: SaveGeneratedFlashcardsRequest
):
    flashcards = []

    for item in data.flashcards:

        flashcard = repository.save_flashcard(
            db=db,
            subject_id=data.subject_id,
            topic_id=data.topic_id,
            question=item.question,
            answer=item.answer
        )

        flashcards.append(flashcard)

    db.commit()

    for flashcard in flashcards:
        db.refresh(flashcard)

    return flashcards