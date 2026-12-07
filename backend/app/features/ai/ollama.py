


import os
from groq import Groq

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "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")

client = Groq(
    api_key=GROQ_API_KEY
)

MODEL_NAME = "openai/gpt-oss-120b"


def generate_response(prompt: str) -> str:
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content


def generate_json(
    prompt: str,
    schema: dict
) -> str:
    # On indique à Groq de forcer un retour au format JSON
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"}
    )

    return response.choices[0].message.content