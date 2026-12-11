# Problems and fixes (11 Dec 2026)

## 1. Model choice did not fit the free limit (Claude)
- Problem: Claude suggested Gemini 3.8 Flash as the baseline model.
- Caught by: checking AI Studio, which showed 20 requests per day.
- Fix: both versions use Gemini 3.5 Flash-Lite (500 per day).
- Trade-off: the baseline is no longer a "big" model.

## 2. Invalid verification command 
- Problem: a Python one-liner had a syntax error.
- Caught by: Copilot.

## Open findings in baseline answers
- Delivery answer leaves out the 1–2 day shipping time.
- Leaking bottle answer can sound like a refund promise.

## Retrieval missed the order entry
- Problem: the angry "money back" question did not retrieve kb-004.
- First fix: filler-word filter and synonyms. Tests passed, but kb-004
  was still missing.
- Caught by: reading the before/after ids.
- Second fix: complaint words now also search order and delivery terms.
  Before: kb-003, 017, 007, 018. After: kb-003, 004, 017, 016.
  6 tests pass. Limit: new complaint wording may still be missed.

## Retrieval missed reworded questions
- Retrieval missed reworded allergy, recipe and parcel questions (found in
  Claude's review, fixed with synonyms and tests); the rerun hit a 503.

## Run failed halfway (503 from Gemini)
- Problem: call 7 failed and 6 finished answers were lost, because
  results were saved only at the end.
- Fix: improved.py now saves after each successful question.