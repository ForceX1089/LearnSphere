import json
from uuid import UUID

from sqlalchemy.orm import Session

from app.features.topics import repository
from app.features.topics.model import Topic
from app.features.topics.schema import (
    GeneratedTopics,
    TopicCreate,
    TopicUpdate
)
from app.features.ai.ollama import generate_json
from app.features.vector_store.service import search_document_chunks


def create_topic(
    db: Session,
    subject_id: UUID,
    data: TopicCreate
):
    topic = Topic(
        subject_id=subject_id,
        **data.model_dump()
    )

    return repository.create_topic(
        db,
        topic
    )


def get_topics(
    db: Session,
    subject_id: UUID
):
    return repository.get_topics(
        db,
        subject_id
    )


def get_topic(
    db: Session,
    topic_id: UUID,
    subject_id: UUID
):
    return repository.get_topic(
        db,
        topic_id,
        subject_id
    )


def update_topic(
    db: Session,
    topic: Topic,
    data: TopicUpdate
):
    values = data.model_dump(
        exclude_unset=True
    )

    for key, value in values.items():
        setattr(topic, key, value)

    return repository.update_topic(
        db,
        topic
    )


def delete_topic(
    db: Session,
    topic: Topic
):
    repository.delete_topic(
        db,
        topic
    )


def build_topics_context(chunks: list[str]) -> str:
    return "\n\n---\n\n".join(chunks)


def build_topics_prompt(
    context: str
) -> str:
    return f"""
Tu es un assistant pédagogique pour LearnSphere.

À partir du CONTEXTE des documents d'une matière, identifie le nombre
de topics ou chapitres nécessaire pour organiser clairement l'apprentissage.

RÈGLES :

1. Les topics doivent provenir uniquement du contexte fourni.
2. Chaque topic doit représenter une notion ou une partie importante du cours.
3. Les noms doivent être courts, clairs et distincts.
4. La description doit résumer brièvement ce que l'étudiant apprend dans ce topic.
5. Ne crée pas de topic générique qui n'est pas justifié par le contexte.
6. Regroupe les notions proches et évite les doublons.
7. Retourne uniquement le JSON correspondant au schéma fourni.

CONTEXTE DES DOCUMENTS :

{context}
""".strip()


def generate_topics(context: str) -> GeneratedTopics:
    prompt = build_topics_prompt(context=context)
    schema = GeneratedTopics.model_json_schema()

    raw_response = generate_json(
        prompt=prompt,
        schema=schema
    )

    data = json.loads(raw_response)

    if isinstance(data, list):
        formatted_list = []
        for item in data:
            formatted_list.append({
                "name": item.get("name") or item.get("topic") or "",
                "description": item.get("description")
            })
        data = {"topics": formatted_list}

    return GeneratedTopics.model_validate(data)


def create_ai_topics(
    db: Session,
    subject_id: UUID,
):
    chunks = search_document_chunks(
        query=(
            "chapitres, sections, notions principales, concepts importants "
            "et organisation du cours"
        ),
        subject_id=subject_id,
        n_results=20
    )

    if not chunks:
        raise ValueError(
            "Aucun contenu documentaire trouvé pour cette matière."
        )

    context = build_topics_context(chunks)

    generated_topics = generate_topics(
        context=context
    )

    topics = []

    for item in generated_topics.topics:
        topic = Topic(
            subject_id=subject_id,
            name=item.name,
            description=item.description
        )
        db.add(topic)
        topics.append(topic)

    db.commit()

    for topic in topics:
        db.refresh(topic)

    return topics