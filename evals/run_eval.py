import json
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

from football_sql.model import DEFAULT_MODEL, LLMReply
from football_sql.sql_gen import question_to_sql

EVALS_DIR = Path(__file__).parent
CASES_PATH = EVALS_DIR / "cases.jsonl"
DB_PATH = EVALS_DIR.parent / "src" / "football_sql" / "football.db"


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


def collect_cases(path: Path) -> list[dict]:
    """Read a jsonl file with questions and gold SQL."""
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def normalize(rows: list[tuple]) -> list[tuple]:
    """Round floats and sort rows so results are compared by meaning, not order."""
    rounded = [
        tuple(round(v, 2) if isinstance(v, float) else v for v in row) for row in rows
    ]
    return sorted(rounded, key=repr)


def eval_case(conn: sqlite3.Connection, case: dict, model: str) -> CaseResult:
    """Run one case: generate SQL, execute it and compare with the gold result."""
    start = time.perf_counter()
    model_sql, error, ok = "", "", False
    gold_rows: list[tuple] = []
    model_rows: list[tuple] = []
    llm_reply = LLMReply()
    try:
        gold_rows = conn.execute(case["gold_sql"]).fetchall()
        llm_reply = question_to_sql(case["question"], model)
        model_sql = llm_reply.text
        model_rows = conn.execute(model_sql).fetchall()
        ok = normalize(model_rows) == normalize(gold_rows)
    except Exception as e:  # API errors too: one bad case must not stop the run
        error = f"{type(e).__name__}: {e}"
    seconds = round(time.perf_counter() - start, 2)
    status = "OK  " if ok else ("ERR " if error else "FAIL")
    print(f"  {model} [{case['id']}] {status} {seconds}s", flush=True)
    return CaseResult(
        id=case["id"],
        question=case["question"],
        model_sql=model_sql,
        ok=ok,
        error=error,
        expected=repr(gold_rows[:3]),
        got=repr(model_rows[:3]),
        seconds=seconds,
        cost=llm_reply.cost,
        token_in=llm_reply.token_in,
        token_out=llm_reply.token_out,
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
    print(f"\nTotal: {passed}/{len(results)} = {passed / len(results):.0%}")


if __name__ == "__main__":
    print_report(run_eval(collect_cases(CASES_PATH)))
