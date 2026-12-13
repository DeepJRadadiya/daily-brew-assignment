# Daily Brew: take-home assignment

Submission for the Tech Intern take-home. "Daily Brew" is a made-up coffee
brand.

| Part | Folder | What it is |
|---|---|---|
| B (required) | [`daily-brew-agent/`](daily-brew-agent/) | Brew Buddy chatbot: cheaper answers using BM25 retrieval |
| C | [`daily-brew-support-tool/`](daily-brew-support-tool/) | "Where is my order?" tool for the support team |

- **Video walkthrough (5 min):** For Part C: https://www.loom.com/share/012db5c8b0334418b21bacf10e927311
- **Video walkthrough (5 min):** For Part B: https://www.loom.com/share/2acd162cdfc7450b8f3710bb2abadf12


- **AI notes:** [`AI_NOTES.md`](AI_NOTES.md)
- **AI instructions and logs:** `AGENTS.md` / `CLAUDE.md` in each folder and
  `ai-logs/` in each folder.
- Each folder has its own README with setup steps. Run Part B and Part C
  separately; they share nothing.

## Part B: results

Same model (Gemini 3.5 Flash-Lite) and same prompt for both versions. Only
the knowledge-base text sent to the model changes.

| Version | Avg input tokens | Avg output tokens | Cost per 1,000 questions | Avg latency | Good answers |
|---|---:|---:|---:|---:|---:|
| Baseline (whole KB) | 929.80 | 34.67 | ₹33.93 | 0.79 s | 14 / 15 |
| Mine (BM25, top 3 + health entry) | 241.87 | 39.27 | ₹15.84 | 1.03 s | 15 / 15 |

- Input tokens fell about **74%** and cost fell about **53%**.
- Output tokens rose about 13%, which reduces the saving.
- Latency was **not** better. Mine was slower in this run.
- Holdout (7 questions that were not part of the 15): baseline 6/7, mine 7/7.
- Cost formula, prices and exchange rate are in the Part B README.

### Why retrieval
It cuts the biggest cost, input tokens, without a second model and keeps the
required health-safety entry in every request. It is simple enough to explain
and change quickly.

## Part C: summary

Search by phone, order ID or AWB (newest first), an editable suggested reply
for each open ticket, flags for late shipped orders and customers with more
than one open ticket. Stack: React, Express, SQLite. The README in that
folder answers "would search still be fast with 1 lakh orders?" and includes
a benchmark.

## Known limits

- One run per version. Results can change between runs.
- Answers were scored by Claude and reviewed by me, not by independent people.
- Retrieval was tuned after I saw the holdout results, so the holdout is not
  fully independent.
- Complaint matching uses a word list and can miss other wording.
- One Hinglish holdout question got an English reply.
- The angry customer's refund request is not directly addressed in the reply.
- Extra knowledge-base facts are made up.
- The support tool has no login. Do not use it with real customer data.

## What I would do with one more week

- Replace the word list with embeddings and measure whether quality improves.
- Run each question several times and report the spread.
- Have another person score the answers.
- Add answers in Hindi and Arabic, and tests for them.
- Add a "skip the LLM" path for order-status questions.