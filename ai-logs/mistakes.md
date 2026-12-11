# Problems and fixes (11 Dec 2026)

## 1. Model choice did not fit the free limit (Claude)
- Problem: Claude suggested Gemini 3.8 Flash as the baseline model.
- Caught by: checking AI Studio, which showed 20 requests per day.
- Fix: both versions use Gemini 3.5 Flash-Lite (500 per day).
- Trade-off: the baseline is no longer a "big" model.

## 2. Invalid verification command 
- Problem: a Python one-liner had a syntax error.
- Caught by: me, which replaced it.

## Open findings in baseline answers
- Delivery answer leaves out the 1–2 day shipping time.
- Leaking bottle answer can sound like a refund promise.