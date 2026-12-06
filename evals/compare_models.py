import csv
import json
from dataclasses import asdict
from datetime import datetime

from run_eval import CASES_PATH, EVALS_DIR, collect_cases, run_eval

MODELS: list[str] = [
    "deepseek/deepseek-v4.1-flash-1017",
    "qwen/qwen3-coder-30b-a3b-instruct",
    "mistralai/mistral-small-3.2-24b-instruct",
    "microsoft/phi-4",
    "qwen/qwen3.5-9b",
]
RUNS_PER_MODEL = 1
RESULTS_DIR = EVALS_DIR / "results"


def main() -> None:
    """Run the eval for every model and save summary (csv) and details (jsonl)."""
    cases = collect_cases(CASES_PATH)
    RESULTS_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    summary_path = RESULTS_DIR / f"summary_{stamp}.csv"
    details_path = RESULTS_DIR / f"details_{stamp}.jsonl"

    summary: list[dict] = []
    with open(details_path, "w", encoding="utf-8") as details:
        for model in MODELS:
            for run in range(1, RUNS_PER_MODEL + 1):
                results = run_eval(cases, model)
                for r in results:
                    record = {"model": model, "run": run, **asdict(r)}
                    details.write(json.dumps(record, ensure_ascii=False) + "\n")

                passed = sum(r.ok for r in results)
                row = {
                    "model": model,
                    "run": run,
                    "passed": passed,
                    "total": len(results),
                    "accuracy": round(passed / len(results), 3),
                    "errors": sum(bool(r.error) for r in results),
                    "avg_seconds": round(
                        sum(r.seconds for r in results) / len(results), 2
                    ),
                    "avg_cost": round(sum(r.cost for r in results) / len(results), 6),
                    "total_cost": round(sum(r.cost for r in results), 6),
                    "tokens_in": sum(r.token_in for r in results),
                    "tokens_out": sum(r.token_out for r in results),
                }
                summary.append(row)
                print(row)

    with open(summary_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    print(f"\nSaved: {summary_path}\n       {details_path}")


if __name__ == "__main__":
    main()
