"""Answer questions with BM25-retrieved knowledge-base entries."""

import argparse
import json
import os
import time
from pathlib import Path

from baseline import SYSTEM_PROMPT, call_llm
from retriever import retrieve


def answer(question: str) -> dict:
    """Answer using retrieved KB text and record retrieval plus LLM latency."""
    start = time.time()
    entries = retrieve(question)
    kb_text = "\n".join(
        f"id: {entry.id}\ntopic: {entry.topic}\ntext: {entry.text}"
        for entry in entries
    )
    text, input_tokens, output_tokens = call_llm(
        SYSTEM_PROMPT.format(kb=kb_text), question
    )
    return {
        "question": question,
        "answer": text,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_s": round(time.time() - start, 2),
        "kb_ids": [entry.id for entry in entries],
    }


def save_results(output_file: str, results: list[dict]) -> None:
    """Persist completed answers so interrupted runs keep their progress."""
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as result_file:
        json.dump(results, result_file, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("questions_file", nargs="?", default="eval/questions.txt")
    parser.add_argument("output_file", nargs="?", default="results/results_mine.json")
    args = parser.parse_args()

    with open(args.questions_file, encoding="utf-8") as question_file:
        questions = [question.strip() for question in question_file if question.strip()]

    results = []
    save_results(args.output_file, results)
    delay_seconds = float(os.environ.get("DELAY_SECONDS", "0"))
    for index, question in enumerate(questions):
        results.append(answer(question))
        save_results(args.output_file, results)
        if index < len(questions) - 1:
            time.sleep(delay_seconds)

    print("done:", len(results), "questions")