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


from ollama import Client


client = Client(
    host="http://localhost:11434"
)


MODEL_NAME = "qwen3:8b"


def generate_response(prompt: str) -> str:
    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]


def generate_json(
    prompt: str,
    schema: dict
):
    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        format=schema
    )

    return response["message"]["content"]