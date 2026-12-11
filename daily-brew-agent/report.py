"""Build a measured cost and answer-quality comparison."""

import csv
import json
import os
from pathlib import Path

from dotenv import load_dotenv


ROOT = Path(__file__).parent
RESULTS = {
    "Baseline": ROOT / "results" / "results_baseline.json",
    "Mine": ROOT / "results" / "results_mine.json",
}
SCORES_FILE = ROOT / "eval" / "score.csv"
EXPECTED_QUESTIONS = 15


def load_results(path: Path) -> list[dict]:
    """Load and validate one set of measured question results."""
    with path.open(encoding="utf-8") as result_file:
        results = json.load(result_file)
    if len(results) != EXPECTED_QUESTIONS:
        raise ValueError(
            f"{path} must contain {EXPECTED_QUESTIONS} results; found {len(results)}"
        )
    return results


def load_scores(path: Path) -> list[dict[str, str]]:
    """Load the manually reviewed answer scores."""
    with path.open(encoding="utf-8", newline="") as score_file:
        reader = csv.DictReader(score_file)
        required_columns = {
            "question_no",
            "baseline_good",
            "mine_good",
            "reason",
        }
        missing_columns = required_columns - set(reader.fieldnames or [])
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"{path} is missing required columns: {missing}")

        scores = list(reader)

    if len(scores) != EXPECTED_QUESTIONS:
        raise ValueError(
            f"{path} must contain {EXPECTED_QUESTIONS} scored questions; "
            f"found {len(scores)}"
        )
    for row in scores:
        for column in ("baseline_good", "mine_good"):
            if row[column] not in {"0", "1"}:
                raise ValueError(
                    f"{path}: question {row['question_no']} has invalid "
                    f"{column} value {row[column]!r}; expected 0 or 1"
                )
    return scores


def average(results: list[dict], field: str) -> float:
    """Calculate the arithmetic mean for one measured result field."""
    return sum(result[field] for result in results) / len(results)


def cost_per_thousand(
    results: list[dict],
    input_usd_per_million: float,
    output_usd_per_million: float,
    usd_inr: float,
) -> float:
    """Calculate projected INR cost for 1,000 questions."""
    average_cost_usd = (
        average(results, "input_tokens") * input_usd_per_million
        + average(results, "output_tokens") * output_usd_per_million
    ) / 1_000_000
    return average_cost_usd * 1_000 * usd_inr


def main() -> None:
    """Print the measured comparison as a Markdown table."""
    load_dotenv(ROOT / ".env")
    input_usd_per_million = float(os.environ["INPUT_USD_PER_M"])
    output_usd_per_million = float(os.environ["OUTPUT_USD_PER_M"])
    usd_inr = float(os.environ["USD_INR"])

    results = {
        version: load_results(path)
        for version, path in RESULTS.items()
    }
    scores = load_scores(SCORES_FILE)
    good_counts = {
        "Baseline": sum(int(row["baseline_good"]) for row in scores),
        "Mine": sum(int(row["mine_good"]) for row in scores),
    }

    print(
        "| version | avg input tokens | avg output tokens | "
        "cost per 1000 questions in INR | avg latency | good out of 15 |"
    )
    print("|---|---:|---:|---:|---:|---:|")
    for version, records in results.items():
        cost = cost_per_thousand(
            records,
            input_usd_per_million,
            output_usd_per_million,
            usd_inr,
        )
        print(
            f"| {version} | {average(records, 'input_tokens'):.2f} | "
            f"{average(records, 'output_tokens'):.2f} | "
            f"₹{cost:.2f} | {average(records, 'latency_s'):.2f}s | "
            f"{good_counts[version]} / 15 |"
        )


if __name__ == "__main__":
    main()
