# Brew Buddy Agent

Brew Buddy is a coffee-support assistant. This project tests whether BM25
retrieval can lower LLM cost without making answers worse.

## Quick setup

The setup steps take under five minutes, not counting package downloads or API
response time.

1. Install Python 3.10 or newer and open a terminal in this project folder.
2. Install the packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Create your local settings file:

   ```powershell
   Copy-Item .env.example .env
   ```

4. Put your Gemini API key in `.env`. Keep `.env` private; it is ignored by Git.
5. Run the scripts and tests:

   ```powershell
   python baseline.py
   python improved.py
   python report.py
   python -m unittest discover tests
   ```

Result JSON files are saved in the `results/` folder.

To run the holdout questions separately:

```powershell
python baseline.py eval/holdout.txt results/results_baseline_holdout.json
python improved.py eval/holdout.txt results/results_mine_holdout.json
```

The baseline sends the full knowledge base. The improved version retrieves
relevant entries before calling the same model and prompt. Each run writes its
results to JSON files in the project folder.

## Why BM25 retrieval

BM25 is a lightweight keyword-ranking method. It selects a small set of
knowledge-base entries for each question rather than sending the whole
knowledge base. This reduces the input tokens sent to the model. The required
health-safety entry is always included.

The word-based approach is simple and inexpensive, but it does not understand
meaning like a person. A small word map and complaint-word list help with some
phrasing, but they do not cover every expression or language.

## Measured results

The following table is the output of `python report.py`. It uses the saved
result files in `results/`, the completed answer scores, and the pricing
settings in `.env`.

| version | avg input tokens | avg output tokens | cost per 1000 questions in INR | avg latency | good out of 15 |
|---|---:|---:|---:|---:|---:|
| Baseline | 929.80 | 34.67 | ₹33.93 | 0.79s | 14 / 15 |
| Mine | 241.87 | 39.27 | ₹15.84 | 1.03s | 15 / 15 |

Cost formula:

```text
((avg input tokens × input USD per million)
 + (avg output tokens × output USD per million))
/ 1,000,000 × 1,000 × USD_INR
```

Prices used: input USD 0.30 per million tokens, output USD 2.50 per million
tokens, and USD_INR 92.8 (11 Dec 2026).

On the holdout set, baseline scored 6/7 and Mine scored 7/7. These scores are
reported as provided; they are separate from the main-set table.

## Limits and things to improve

- This is one run only; results can vary between runs.
- Scoring was AI-assisted and should be checked by a person.
- Retrieval was tuned after seeing the holdout results, so the holdout is not a
  fully independent test.
- Complaint matching uses a word list and may miss other ways of describing an
  order problem.
- One Hinglish question received an English reply.
- The refund request in the angry-customer question was not addressed.
- Extra knowledge-base data is fictional and should not be treated as real
  product information.
- Gemini Flash-Lite was used because Gemini 3.8 Flash allowed 20 free requests
  per day.

## Next steps for one more week

- Review the answers and scores with a person and document corrections.
- Test retrieval changes on new questions that were not used to tune it.
- Expand and test Hinglish and complaint wording; measure whether changes help.
- Repeat runs and compare both cost and answer quality before adopting a
  change.

## Dubai plan

Keep shared application code, with a separate knowledge-base and configuration
folder for each country. Country settings should cover currency, delivery
times, and language. For Dubai, test Arabic search separately: English keyword
matching alone is not enough for reliable Arabic retrieval.
