import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=ENV_PATH)

_api_key = os.getenv("OPENAI_API_KEY")
if not _api_key:
    raise RuntimeError(f"OPENAI_API_KEY is not set. Expected it in: {ENV_PATH}")

_client = OpenAI(api_key=_api_key)


def ask_llm(
    user_message: str,
    system_prompt: str | None = None,
    model: str | None = None,
) -> str:
    model_name = model or os.getenv("OPENAI_MODEL", "gpt-4o")

    resp = _client.responses.create(
        model=model_name,
        instructions=system_prompt,
        input=user_message,
    )

    return resp.output_text or ""