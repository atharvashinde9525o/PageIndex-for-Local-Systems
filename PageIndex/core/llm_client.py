import os

from dotenv import load_dotenv
from openai import OpenAI

from .config import PROJECT_ROOT

load_dotenv(PROJECT_ROOT / ".env")


def call_llm(prompt: str, system: str = "", max_tokens: int = 4096) -> str:
    client = OpenAI(
        api_key=os.environ["LLM_API_KEY"],
        base_url=os.environ["LLM_BASE_URL"],
        max_retries=5,
    )
    messages = [{"role": "system", "content": system}] if system else []
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model=os.environ["MODEL_ID"],
        messages=messages,
        max_tokens=max_tokens,
        temperature=0.0,
    )
    return (response.choices[0].message.content or "").strip()
