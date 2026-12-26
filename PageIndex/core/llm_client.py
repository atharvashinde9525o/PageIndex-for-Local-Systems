import os

from dotenv import load_dotenv
from openai import OpenAI

from .config import PROJECT_ROOT

load_dotenv(PROJECT_ROOT / ".env")


def _complete(messages, max_tokens, json_mode=False, tools=None):
    client = OpenAI(
        api_key=os.environ["LLM_API_KEY"],
        base_url=os.environ["LLM_BASE_URL"],
        max_retries=5,
    )
    model = os.environ["MODEL_ID"]
    options = {}
    if json_mode:
        options["response_format"] = {"type": "json_object"}
    if tools:
        options["tools"] = tools
        options["tool_choice"] = "auto"
    if model.startswith("openai/gpt-oss"):
        # Reasoning tokens share the completion budget with the final answer.
        options["reasoning_effort"] = "low"
        max_tokens = max(max_tokens, 1500)

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=max_tokens,
        temperature=0.0,
        **options,
    )
    if not response.choices:
        raise ValueError("Groq returned no completion choices.")
    choice = response.choices[0]
    if choice.finish_reason == "length":
        raise ValueError("Groq reached the token limit before finishing its response.")
    return choice.message


def call_llm(prompt: str, system: str = "", max_tokens: int = 4096, json_mode: bool = False) -> str:
    messages = [{"role": "system", "content": system}] if system else []
    messages.append({"role": "user", "content": prompt})
    message = _complete(messages, max_tokens, json_mode=json_mode)
    content = (message.content or "").strip()
    if not content:
        raise ValueError("Groq returned an empty response.")
    return content


def call_with_tools(messages, tools, max_tokens=700):
    return _complete(messages, max_tokens, tools=tools)
