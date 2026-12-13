# baseline.py: the naive version. Sends the WHOLE knowledge base every time.
import argparse
import glob
import json
import time
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

def load_kb():
    text = ""
    for path in sorted(glob.glob("kb/*")):
        text += open(path, encoding="utf-8").read() + "\n"
    return text

SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew
coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you
are not sure and offer to connect the customer to the support team.
Never give medical advice.
KNOWLEDGE BASE:
{kb}
"""

def call_llm(system, user):
    """Call Gemini and return answer text and token usage."""
    api_key = os.environ.get("GEMINI_API_KEY")
    model = os.environ.get("MODEL_NAME")
    if not api_key or not model:
        raise RuntimeError("GEMINI_API_KEY and MODEL_NAME must be set in .env")

    client = genai.Client(api_key=api_key)
    try:
        response = client.models.generate_content(
            model=model,
            contents=user,
            config=types.GenerateContentConfig(system_instruction=system),
        )
    finally:
        client.close()

    usage = response.usage_metadata
    print("raw usage_metadata:", usage)

    input_tokens = int(getattr(usage, "prompt_token_count", 0) or 0)
    visible_output_tokens = (
        getattr(usage, "candidates_token_count", None)
        if getattr(usage, "candidates_token_count", None) is not None
        else getattr(usage, "response_token_count", 0)
    )
    output_tokens = int(
        (visible_output_tokens or 0)
        + (getattr(usage, "thoughts_token_count", 0) or 0)
    )
    return response.text or "", input_tokens, output_tokens

def answer(question):
    kb = load_kb()
    start = time.time()
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb), question)
    return {"question": question, "answer": text,
            "input_tokens": tok_in, "output_tokens": tok_out,
            "latency_s": round(time.time() - start, 2)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("questions_file", nargs="?", default="eval/questions.txt")
    parser.add_argument(
        "output_file", nargs="?", default="results/results_baseline.json"
    )
    args = parser.parse_args()

    with open(args.questions_file, encoding="utf-8") as question_file:
        questions = [q.strip() for q in question_file if q.strip()]

    results = []
    delay_seconds = float(os.environ.get("DELAY_SECONDS", "0"))
    for index, question in enumerate(questions):
        results.append(answer(question))
        if index < len(questions) - 1:
            time.sleep(delay_seconds)

    output_path = Path(args.output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as output_file:
        json.dump(results, output_file, indent=2, ensure_ascii=False)
    print("done:", len(results), "questions")