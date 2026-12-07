from uuid import UUID
import json

from sqlalchemy.orm import Session

from app.features.ai.ollama import generate_response,generate_json
from app.features.vector_store.service import (
    search_document_chunks
)
from app.features.conversations import service as conversation_service
from app.features.vector_store.service import (
    search_document_chunks
)
from app.features.ai.schema import GeneratedQuiz
from app.features.quizzes.model import Quiz, QuizQuestion
from app.features.topics.model import Topic


def build_context(chunks: list[str]) -> str:
    return "\n\n---\n\n".join(chunks)


def build_prompt(
    question: str,
    context: str
) -> str:

    return f"""
Tu es l'assistant d'étude de LearnSphere.

Tu dois répondre à la question de l'étudiant en utilisant
uniquement les informations présentes dans le contexte fourni.

Si la réponse n'est pas présente dans le contexte,
dis clairement que l'information n'est pas disponible
dans les documents fournis.

Ne présente pas une information générale de tes connaissances
comme si elle provenait des documents.

Contexte :
{context}

Question de l'étudiant :
{question}

Réponds de manière claire et pédagogique.
""".strip()


def ask_question(
    question: str,
    subject_id: UUID | None = None,
    document_id: UUID | None = None,
    n_results: int = 5
):
    chunks = search_document_chunks(
        query=question,
        subject_id=subject_id,
        document_id=document_id,
        n_results=n_results
    )

    if not chunks:
        return {
            "question": question,
            "answer": "Je n'ai trouvé aucun contenu pertinent dans les documents.",
            "sources": []
        }

    context = build_context(chunks)

    prompt = build_prompt(
        question=question,
        context=context
    )

    answer = generate_response(prompt)

    return {
        "question": question,
        "answer": answer,
        "sources": chunks
    }



def build_conversation_history(messages) -> str:
    if not messages:
        return ""

    history = []

    for message in messages:
        role = (
            "Étudiant"
            if message.role == "user"
            else "Assistant"
        )

        history.append(
            f"{role}: {message.content}"
        )

    return "\n".join(history)



def build_chat_prompt(
    question: str,
    context: str,
    history: str
) -> str:

    return f"""
Tu es l'assistant d'étude de LearnSphere.

Tu aides un étudiant à comprendre et réviser ses cours.

Tu dois utiliser prioritairement les informations présentes
dans le contexte documentaire fourni.

Si l'information demandée n'est pas présente dans le contexte,
indique clairement que tu ne l'as pas trouvée dans les documents.

Ne présente pas une information provenant de tes connaissances
générales comme si elle provenait des documents.

L'historique permet de comprendre le contexte des messages
précédents de l'étudiant.

=== HISTORIQUE DE LA CONVERSATION ===

{history}

=== CONTEXTE DES DOCUMENTS ===

{context}

=== QUESTION ACTUELLE ===

{question}

Réponds de manière claire, naturelle et pédagogique.
""".strip()



def chat(
    db,
    conversation,
    question: str
):
    messages = conversation_service.get_messages(
        db,
        conversation.id
    )

    history = build_conversation_history(
        messages
    )

    chunks = search_document_chunks(
        query=question,
        subject_id=conversation.subject_id,
        document_id=conversation.document_id,
        n_results=5
    )

    context = build_context(chunks)

    prompt = build_chat_prompt(
        question=question,
        context=context,
        history=history
    )

    answer = generate_response(prompt)

    conversation_service.add_message(
        db=db,
        conversation_id=conversation.id,
        role="user",
        content=question
    )

    conversation_service.add_message(
        db=db,
        conversation_id=conversation.id,
        role="assistant",
        content=answer
    )

    return {
        "question": question,
        "answer": answer,
        "sources": chunks
    }


def build_quiz_prompt(
    context: str,
    number_of_questions: int
) -> str:

    return f"""
Tu es un générateur de QCM pédagogique pour LearnSphere.

Ta tâche est de créer EXACTEMENT 5 questions à partir du CONTEXTE fourni et de tes connaissances.

================ RÈGLES GÉNÉRALES ================

1. Chaque question doit tester une notion réellement présente dans le contexte.
2. Chaque question doit être autonome et clairement formulée.
3. Chaque question possède exactement quatre propositions : A, B, C et D.
4. Une seule proposition doit être correcte.
5. Les quatre propositions doivent être plausibles et avoir une longueur et une forme relativement similaires.
6. Les propositions incorrectes doivent être fausses mais crédibles. Elles ne doivent pas être absurdes.
7. Ne copie pas simplement des phrases entières du cours comme propositions.
8. Ne mets pas la réponse correcte dans la formulation de la question.
9. La bonne réponse doit être déterminée uniquement à partir du contexte.
10. L'explication doit JUSTIFIER la bonne réponse et être cohérente avec celle-ci.
11. Vérifie attentivement que :
    - correct_answer correspond réellement à la bonne réponse ;
    - explanation explique correct_answer ;
    - les trois autres réponses sont réellement incorrectes.

================ FORMAT JSON IMPÉRATIF ================

Tu dois STRICTEMENT retourner un unique objet JSON respectant la structure suivante.
Ne change PAS le nom des clés (n'utilise PAS "options", "a", "b", etc.) :

{{
  "questions": [
    {{
      "question": "Intitulé de la question",
      "answer_a": "Texte de la première proposition (A)",
      "answer_b": "Texte de la deuxième proposition (B)",
      "answer_c": "Texte de la troisième proposition (C)",
      "answer_d": "Texte de la quatrième proposition (D)",
      "correct_answer": "A",
      "explanation": "Explication claire et détaillée de la bonne réponse."
    }}
  ]
}}

- "correct_answer" doit être exactement la lettre "A", "B", "C" ou "D".
- "explanation" ne doit jamais contredire "correct_answer".
- Ne donne AUCUN texte, introduction ou conclusion en dehors du JSON.

================ CONTEXTE DU COURS ================

{context}
""".strip()



def generate_quiz(
    context: str,
    number_of_questions: int
) -> GeneratedQuiz:
    prompt = build_quiz_prompt(
        context=context,
        number_of_questions=number_of_questions
    )

    schema = GeneratedQuiz.model_json_schema()

    raw_response = generate_json(
        prompt=prompt,
        schema=schema
    )

    data = json.loads(raw_response)

    if isinstance(data, list):
        data = {"questions": data}

    raw_questions = data.get("questions", [])
    cleaned_questions = []

    for q in raw_questions:
        if not isinstance(q, dict):
            continue

        options = q.get("options") or q.get("choices") or q.get("answers") or []

        # Extraction selon que options soit un dictionnaire ou une liste
        opt_a, opt_b, opt_c, opt_d = "", "", "", ""
        if isinstance(options, dict):
            opt_a = options.get("a") or options.get("A") or options.get("1") or ""
            opt_b = options.get("b") or options.get("B") or options.get("2") or ""
            opt_c = options.get("c") or options.get("C") or options.get("3") or ""
            opt_d = options.get("d") or options.get("D") or options.get("4") or ""
        elif isinstance(options, list):
            opt_a = options[0] if len(options) > 0 else ""
            opt_b = options[1] if len(options) > 1 else ""
            opt_c = options[2] if len(options) > 2 else ""
            opt_d = options[3] if len(options) > 3 else ""

        answer_a = q.get("answer_a") or q.get("a") or q.get("option_a") or opt_a
        answer_b = q.get("answer_b") or q.get("b") or q.get("option_b") or opt_b
        answer_c = q.get("answer_c") or q.get("c") or q.get("option_c") or opt_c
        answer_d = q.get("answer_d") or q.get("d") or q.get("option_d") or opt_d

        cleaned_questions.append({
            "question": q.get("question", ""),
            "answer_a": str(answer_a),
            "answer_b": str(answer_b),
            "answer_c": str(answer_c),
            "answer_d": str(answer_d),
            "correct_answer": str(q.get("correct_answer") or q.get("correctAnswer") or "A"),
            "explanation": q.get("explanation") or ""
        })

    data = {"questions": cleaned_questions}

    return GeneratedQuiz.model_validate(data)


def create_ai_quiz(
    subject_id=None,
    document_id=None,
    number_of_questions=5
):
    chunks = search_document_chunks(
        query=(
            "concepts importants, définitions, "
            "propriétés et notions principales du cours"
        ),
        subject_id=subject_id,
        document_id=document_id,
        n_results=10
    )

    if not chunks:
        raise ValueError(
            "Aucun contenu pertinent trouvé."
        )

    context = build_context(chunks)

    return generate_quiz(
        context=context,
        number_of_questions=number_of_questions
    )


def create_ai_subject_quiz(
    db: Session,
    subject_id: UUID,
    number_of_questions: int = 5
):
    generated_quiz = create_ai_quiz(
        subject_id=subject_id,
        number_of_questions=number_of_questions
    )

    quiz = Quiz(
        subject_id=subject_id,
        topic_id=None,
        title="Quiz de la matière",
        difficulty="adaptive",
        score=0
    )
    db.add(quiz)
    db.flush()

    for question in generated_quiz.questions:
        db.add(
            QuizQuestion(
                quiz_id=quiz.id,
                question=question.question,
                answer_a=question.answer_a,
                answer_b=question.answer_b,
                answer_c=question.answer_c,
                answer_d=question.answer_d,
                correct_answer=question.correct_answer,
                explanation=question.explanation
            )
        )

    db.commit()
    db.refresh(quiz)

    questions = (
        db.query(QuizQuestion)
        .filter(QuizQuestion.quiz_id == quiz.id)
        .all()
    )

    return {
        **quiz.__dict__,
        "questions": questions
    }


def create_ai_topic_quiz(
    db: Session,
    topic_id: UUID,
    number_of_questions: int = 5
):
    topic = db.query(Topic).filter(Topic.id == topic_id).first()

    if not topic:
        raise ValueError("Topic introuvable.")

    chunks = search_document_chunks(
        query=(
            f"{topic.name}. {topic.description or ''} "
            "notions, définitions et exercices liés à ce topic"
        ),
        subject_id=topic.subject_id,
        n_results=10
    )

    if not chunks:
        raise ValueError(
            "Aucun contenu documentaire trouvé pour ce topic."
        )

    generated_quiz = generate_quiz(
        context=build_context(chunks),
        number_of_questions=number_of_questions
    )

    quiz = Quiz(
        subject_id=topic.subject_id,
        topic_id=topic.id,
        title=f"Quiz - {topic.name}",
        difficulty="adaptive",
        score=0
    )
    db.add(quiz)
    db.flush()

    for question in generated_quiz.questions:
        db.add(
            QuizQuestion(
                quiz_id=quiz.id,
                question=question.question,
                answer_a=question.answer_a,
                answer_b=question.answer_b,
                answer_c=question.answer_c,
                answer_d=question.answer_d,
                correct_answer=question.correct_answer,
                explanation=question.explanation
            )
        )

    db.commit()
    db.refresh(quiz)

    questions = (
        db.query(QuizQuestion)
        .filter(QuizQuestion.quiz_id == quiz.id)
        .all()
    )

    return {
        **quiz.__dict__,
        "questions": questions
    }

def build_summary_prompt(
    context: str
) -> str:

    return f"""
Tu es l'assistant d'étude de LearnSphere.

Ta tâche est de produire un résumé pédagogique
du contenu fourni.

Utilise UNIQUEMENT les informations présentes
dans le contexte.

Le résumé doit :

- conserver les notions importantes ;
- conserver les définitions essentielles ;
- conserver les formules importantes ;
- conserver les propriétés et théorèmes importants ;
- supprimer les répétitions et détails inutiles ;
- être clair et facile à réviser ;
- être structuré avec des titres et des listes lorsque
  cela améliore la compréhension.

Ne crée aucune information absente du contexte.

Ne transforme pas le résumé en quiz.

CONTEXTE DU COURS :

{context}

Retourne uniquement le résumé.
""".strip()



def generate_summary(
    subject_id=None,
    document_id=None
):
    chunks = search_document_chunks(
        query=(
            "notions principales, définitions, "
            "propriétés, théorèmes, formules et concepts importants"
        ),
        subject_id=subject_id,
        document_id=document_id,
        n_results=20
    )

    if not chunks:
        raise ValueError(
            "Aucun contenu trouvé pour générer le résumé."
        )

    context = build_context(chunks)

    prompt = build_summary_prompt(
        context=context
    )

    summary = generate_response(prompt)

    return {
        "summary": summary
    }