import sqlite3
from dataclasses import dataclass
from typing import Any

from football_sql.model import DEFAULT_MODEL, LLMReply, ask
from football_sql.system_prompt import SYSTEM_PROMPT


@dataclass
class SQLAnswer:
    sql: str
    rows: list[tuple[Any, ...]]
    attempts: int
    token_in: int
    token_out: int
    cost: float
    error: str | None = None


def clean_sql(raw: str) -> str:
    """Strip markdown code fences (```sql ... ```) if the model added them."""
    text = raw.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return text.strip()


def question_to_sql(question: str, model: str = DEFAULT_MODEL) -> LLMReply:
    """Generate an SQL query for a natural-language question."""
    reply = ask(question, SYSTEM_PROMPT, model=model)
    reply.text = clean_sql(reply.text)

    return reply


def answer_question(
    conn: sqlite3.Connection, question: str, model: str = DEFAULT_MODEL, max_attempts=3
) -> SQLAnswer:
    """Answer a question: generate SQL, execute it, retry on errors."""
