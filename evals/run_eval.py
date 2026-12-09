import json
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

from football_sql.model import DEFAULT_MODEL
from football_sql.sql_gen import SQLAnswer, answer_question

EVALS_DIR = Path(__file__).parent
CASES_PATH = EVALS_DIR / "cases.jsonl"
DB_PATH = EVALS_DIR.parent / "src" / "football_sql" / "football.db"
NO_ANSWER_LABEL = "<refused>"


@dataclass
class CaseResult:
    id: int
    question: str
    model_sql: str
    ok: bool
    error: str
    expected: str
    got: str
    seconds: float
    cost: float
    token_in: int
    token_out: int
    attempts: int
    refused: bool


def collect_cases(path: Path) -> list[dict]:
    """Read a jsonl file with questions and gold SQL (null = model must refuse)."""
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def normalize(rows: list[tuple]) -> list[tuple]:
    """Round floats and sort rows so results are compared by meaning, not order."""
    rounded = [
        tuple(round(v, 2) if isinstance(v, float) else v for v in row) for row in rows
    ]
    return sorted(rounded, key=repr)


def is_correct(answer: SQLAnswer, gold_rows: list[tuple] | None) -> bool:
    """Gold None means the right answer is a refusal; otherwise rows must match."""
    if gold_rows is None:
        return answer.refused
    if answer.refused or answer.error:
        return False
    return normalize(answer.rows) == normalize(gold_rows)


def eval_case(conn: sqlite3.Connection, case: dict, model: str) -> CaseResult:
    """Run one case through answer_question and compare with the gold result."""
    start = time.perf_counter()
    gold_sql: str | None = case["gold_sql"]
    gold_rows = conn.execute(gold_sql).fetchall() if gold_sql else None
    answer = SQLAnswer(sql="", rows=[], attempts=0, token_in=0, token_out=0, cost=0.0)
    try:
        answer = answer_question(conn, case["question"], model)
    except Exception as e:  # API errors too: one bad case must not stop the run
        answer.error = f"{type(e).__name__}: {e}"
    ok = is_correct(answer, gold_rows)
    seconds = round(time.perf_counter() - start, 2)

    status = "OK  " if ok else ("ERR " if answer.error else "FAIL")
    print(
        f"  {model} [{case['id']}] {status} {seconds}s try={answer.attempts}",
        flush=True,
    )
    return CaseResult(
        id=case["id"],
        question=case["question"],
        model_sql=answer.sql,
        ok=ok,
        error=answer.error or "",
        expected=NO_ANSWER_LABEL if gold_rows is None else repr(gold_rows[:3]),
        got=NO_ANSWER_LABEL if answer.refused else repr(answer.rows[:3]),
        seconds=seconds,
        cost=answer.cost,
        token_in=answer.token_in,
        token_out=answer.token_out,
        attempts=answer.attempts,
        refused=answer.refused,
    )


def run_eval(cases: list[dict], model: str = DEFAULT_MODEL) -> list[CaseResult]:
    """Run all cases against one model and return per-case results."""
    with sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True) as conn:
        return [eval_case(conn, case, model) for case in cases]


def print_report(results: list[CaseResult]) -> None:
    """Print OK/FAIL per case and the total score."""
    for r in results:
        if r.ok:
            print(f"OK   [{r.id}] {r.question}")
            continue
        print(f"FAIL [{r.id}] {r.question}")
        print(f"     SQL: {r.model_sql}")
        if r.error:
            print(f"     error: {r.error}")
        else:
            print(f"     expected: {r.expected}")
            print(f"     got:      {r.got}")
    passed = sum(r.ok for r in results)
    retried = sum(r.attempts > 1 for r in results)
    print(f"\nTotal: {passed}/{len(results)} = {passed / len(results):.0%}")
    print(f"Needed a retry: {retried}")


if __name__ == "__main__":
    print_report(run_eval(collect_cases(CASES_PATH)))
