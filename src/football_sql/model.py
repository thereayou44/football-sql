import os
from dataclasses import dataclass

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

DEFAULT_MODEL = "deepseek/deepseek-v4.1-flash-1017"

client = OpenAI(
    base_url=os.getenv("AI_PROVIDER"),
    api_key=os.getenv("AI_API_KEY"),
    timeout=60,
    max_retries=1,
)


@dataclass
class LLMReply:
    text: str = ""
    token_in: int = 0
    token_out: int = 0
    cost: float = 0.0


def ask(text: str, system_prompt: str = "", model: str = DEFAULT_MODEL) -> LLMReply:
    """Send a single user message (with optional system prompt) and return the reply with token usage and cost."""
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": text})

    # noinspection PyTypeChecker
    completion = client.chat.completions.create(model=model, messages=messages)
    reply_text = completion.choices[0].message.content or ""
    usage = completion.usage

    if usage is None:
        return LLMReply(text=reply_text, token_in=0, token_out=0, cost=0.0)

    return LLMReply(
        text=reply_text,
        token_in=usage.prompt_tokens,
        token_out=usage.completion_tokens,
        cost=getattr(usage, "cost", 0.0),
    )