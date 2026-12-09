import sqlite3
from dataclasses import dataclass
from typing import Any

from football_sql.model import DEFAULT_MODEL, LLMReply, ask
from football_sql.system_prompt import NO_ANSWER, SYSTEM_PROMPT


@dataclass
class SQLAnswer:
    sql: str
    rows: list[tuple[Any, ...]]
    attempts: int
    token_in: int
    token_out: int
    cost: float
    error: str | None = None
    refused: bool = False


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


def build_retry_prompt(question: str, sql: str, error: str) -> str:
    """Ask the model to fix a query that failed in SQLite."""
    return (
        f"Вопрос: {question}\n\n"
        f"Твой прошлый запрос:\n{sql}\n\n"
        f"SQLite вернул ошибку: {error}\n\n"
        "Исправь запрос. Верни только исправленный SQL."
    )


def answer_question(
    conn: sqlite3.Connection,
    question: str,
    model: str = DEFAULT_MODEL,
    max_attempts: int = 3,
) -> SQLAnswer:
    """Answer a question: generate SQL, execute it, retry with the error on failure."""
    prompt = question
    sql, error = "", None
    token_in = token_out = 0
    cost = 0.0

    for attempt in range(1, max_attempts + 1):
        reply = ask(prompt, SYSTEM_PROMPT, model=model)
        sql = clean_sql(reply.text)
        token_in += reply.token_in
        token_out += reply.token_out
        cost += reply.cost

        if sql.strip().rstrip(".").upper() == NO_ANSWER:
            return SQLAnswer(sql, [], attempt, token_in, token_out, cost, refused=True)
        try:
            rows = conn.execute(sql).fetchall()
            return SQLAnswer(sql, rows, attempt, token_in, token_out, cost)
        except sqlite3.Error as e:
            error = f"{type(e).__name__}: {e}"
            prompt = build_retry_prompt(question, sql, error)

    return SQLAnswer(sql, [], max_attempts, token_in, token_out, cost, error)
