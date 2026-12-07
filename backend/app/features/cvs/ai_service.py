import json
from app.features.ai.ollama import generate_json
from app.features.cvs.schema import CVAnalysis,InterviewAnalysis


def build_cv_analysis_prompt(cv_text: str) -> str:
    return f"""
Tu es l'assistant CV de LearnSphere.

Ta tâche est d'analyser le CV fourni par l'étudiant.
Utilise UNIQUEMENT les informations présentes dans le CV. N'invente aucune information.

================ RÈGLES ================

1. Identifie le profil général du candidat.
2. Extrais les compétences réellement présentes.
3. Identifie les formations présentes.
4. Identifie les expériences professionnelles présentes.
5. Identifie les projets présents.
6. Identifie les points forts du CV.
7. Identifie les points faibles ou éléments à améliorer.
8. Donne des suggestions concrètes d'amélioration.
9. Si une information n'est pas présente, retourne une liste vide pour cette catégorie.

================ FORMAT JSON EXIGÉ ================

Tu dois impérativement retourner un dictionnaire JSON avec CES CLÉS EXACTES :

{{
  "profile_summary": "Résumé du profil...",
  "skills": ["Compétence 1", "Compétence 2"],
  "education": ["Formation 1"],
  "experience": ["Expérience 1"],
  "projects": ["Projet 1"],
  "strengths": ["Point fort 1"],
  "weaknesses": ["Point faible 1"],
  "suggestions": ["Suggestion 1"]
}}

================ CV ================

{cv_text}
""".strip()


def analyze_cv(cv_text: str):
    prompt = build_cv_analysis_prompt(cv_text)
    schema = CVAnalysis.model_json_schema()

    raw_response = generate_json(
        prompt=prompt,
        schema=schema
    )

    data = json.loads(raw_response)

    # Normalisation défensive au cas où l'IA utilise "profile" au lieu de "profile_summary"
    if isinstance(data, dict):
        if "profile" in data and "profile_summary" not in data:
            data["profile_summary"] = data.pop("profile")

        # S'assurer que les listes sont bien présentes
        for key in ["skills", "education", "experience", "projects", "strengths", "weaknesses", "suggestions"]:
            if key not in data or data[key] is None:
                data[key] = []

    analysis = CVAnalysis.model_validate(data)

    return analysis






def build_interview_prompt(
    cv_text: str,
    job_title: str,
    number_of_questions: int
) -> str:

    return f"""
Tu es l'assistant carrière de LearnSphere.

Tu dois analyser le CV d'un étudiant afin de le préparer à un poste spécifique.

================ POSTE CIBLÉ ================
{job_title}

================ CV ================
{cv_text}

================ FORMAT JSON EXIGÉ ================

Tu dois IMPÉRATIVEMENT retourner un dictionnaire JSON respectant EXACTEMENT la structure suivante :

{{
  "job_title": "{job_title}",
  "interview_questions": [
    {{
      "question": "Question d'entretien ?",
      "reason": "Pourquoi cette question est posée"
    }}
  ],
  "cv_suggestions": [
    {{
      "section": "Section concernée (ex: Compétences, Expériences)",
      "current": "Ce qui apparaît actuellement",
      "suggestion": "La modification recommandée",
      "reason": "Pourquoi cette modification est pertinente"
    }}
  ]
}}

================ RÈGLES ================

1. Génère exactement {number_of_questions} questions dans "interview_questions".
2. Respecte STRICTEMENT les clés JSON suivantes : "section", "current", "suggestion", "reason".
3. Ne jamais inventer une compétence, expérience ou projet absent du CV.
""".strip()


def generate_interview_analysis(
    cv_text: str,
    job_title: str,
    number_of_questions: int
):
    prompt = build_interview_prompt(
        cv_text=cv_text,
        job_title=job_title,
        number_of_questions=number_of_questions
    )

    schema = InterviewAnalysis.model_json_schema()

    raw_response = generate_json(
        prompt=prompt,
        schema=schema
    )

    data = json.loads(raw_response)

    # Normalisation défensive au cas où l'IA utilise des clés alternatives
    if isinstance(data, dict):
        if not data.get("job_title"):
            data["job_title"] = job_title

        # Normaliser les questions d'entretien
        questions = data.get("interview_questions", [])
        if isinstance(questions, list):
            data["interview_questions"] = [
                {
                    "question": q.get("question") or q.get("q") or "",
                    "reason": q.get("reason") or q.get("explanation") or ""
                }
                for q in questions if isinstance(q, dict)
            ]

        # Normaliser les suggestions CV
        suggestions = data.get("cv_suggestions", [])
        if isinstance(suggestions, list):
            data["cv_suggestions"] = [
                {
                    "section": s.get("section") or "Général",
                    "current": s.get("current") or s.get("existing") or "Non précisé",
                    "suggestion": (
                        s.get("suggestion")
                        or s.get("modification")
                        or s.get("recommendation")
                        or s.get("proposed_change")
                        or ""
                    ),
                    "reason": s.get("reason") or s.get("explanation") or ""
                }
                for s in suggestions if isinstance(s, dict)
            ]

    analysis = InterviewAnalysis.model_validate(data)

    return analysis