import json
import sqlite3
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from football_sql.sql_gen import answer_question


@dataclass
class Tool:
    name: str
    description: str
    args_model: type[BaseModel]
    fn: Callable[[Any], str]

    def spec(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.args_model.model_json_schema(),
            },
        }


class AskDatabaseArgs(BaseModel):
    question: str


DB_PATH = Path(__file__).parent.parent / "football.db"
MAX_ROWS = 50


def ask_database(args: AskDatabaseArgs) -> str:
    with closing(sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)) as con:
        ans = answer_question(conn=con, question=args.question)

    if ans.error is not None:
        return f"Error: {ans.error}"

    rows = ans.rows[:MAX_ROWS]
    result = json.dumps(rows, ensure_ascii=False)
    if len(ans.rows) > MAX_ROWS:
        result += f"\n(showing first {MAX_ROWS} of {len(ans.rows)} rows)"
    return result


TOOLS: dict[str, Tool] = {
    "ask_database": Tool(
        name="ask_database",
        description=(
            "Answer a question about football matches using the SQL database "
            "(results, goals, teams, seasons). Input is a question in natural language."
        ),
        args_model=AskDatabaseArgs,
        fn=ask_database,
    ),
}
