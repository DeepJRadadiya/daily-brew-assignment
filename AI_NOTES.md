# AI notes

## How I used AI

- **Claude (chat):** helped me plan the work, drafted the build guides, `AGENTS.md`,
  the extra knowledge-base entries, the test questions and the answer scores
  with review notes, designed the support-tool screens, and reviewed my code.
  Its raw chat and a summary are in `daily-brew-agent/ai-logs/`.
- **GitHub Copilot (VS Code):** wrote the code one section at a time from
  those prompts. Its chats are in the `ai-logs/` folder of each project.
- I ran every step, read the output, and committed only what I understood.

## 3 places the AI got it wrong or weak

### 1. Claude suggested a model I could not afford to test on
- **What happened:** Claude suggested Gemini 3.8 Flash as the baseline model.
- **How I caught it:** I opened the Rate Limit page in AI Studio. It showed
  20 requests per day, and I needed about 66 calls.
- **Fix:** I used Gemini 3.5 Flash-Lite for both versions (500 per day) and
  changed the prices to match.
- **Cost of the fix:** the baseline is a small model, not a big one. This is
  stated in the README.

### 2. Retrieval tests passed, but the retrieved entries were wrong
- **What happened:** after the first retrieval fix, all tests passed, but the
  angry "money back" question still did not retrieve `kb-004` (orders).
  Later, reworded allergy, recipe and parcel questions also missed the right
  entry.
- **How I caught it:** I compared the printed KB ids for all 22 questions
  before and after each change, instead of trusting the tests. Claude's review
  then found the reworded cases, and after each fix I checked the printed
  ids again.
- **Fix:** a small word list and synonyms, plus tests written with new
  wording, not the evaluation questions.
- **Still weak:** a complaint worded in a way my word list does not know can
  still be missed. This is listed in the README.

### 3. A failed run lost finished answers
- **What happened:** Gemini returned a 503 on the seventh call. Results were
  saved only at the end, so six paid answers were lost. A later review found
  `improved.py` still emptied the results file before the first call.
- **How I caught it:** the results file had 3 records instead of 15, and
  `report.py` stopped.
- **Fix:** save after every successful answer, and do not empty the file
  before the loop.

## 1 decision I made against the AI's suggestion

Claude first suggested Python for Part C. I chose React, Express and SQLite
because I understand the MERN stack well and can explain and change every
part of it live. I kept SQLite instead of MongoDB so a reviewer needs no
database server, and because the task rewards it. I accept the trade-off that
it needs more setup than a single Python script.