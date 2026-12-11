# Project: Brew Buddy (take-home assignment)

## Goal
Make a coffee support assistant cheaper without making answers worse,
and prove it with measured numbers. Chosen method: retrieval (BM25).

## Structure
baseline.py naive version, sends the whole KB
improved.py retrieval version
retriever.py KB loading and BM25 search
report.py builds the results table
kb/ one .md file per entry
eval/ questions.txt, holdout.txt, expected.md, scores.csv
tests/ unittest tests
ai-logs/ session logs

## Run
pip install -r requirements.txt
cp .env.example .env
python baseline.py
python improved.py
python report.py
python -m unittest discover tests


## Code rules
- Python. Small functions, clear names, short docstrings.
- Keep the flat structure. No frameworks, database or web UI.
- Build on the starter code. Do not rewrite it.
- Only one LLM function: call_llm in baseline.py. improved.py imports it.
- Settings come from .env.

## Safety rules
- kb-003 (health) is always sent with every question.
- Never give medical advice. Never promise refunds or delivery dates.

## Do not
- Do not invent results, token counts, prices or scores.
- Do not commit .env or any API key.
- Do not edit expected answers or questions to make results look better.
- Do not add a library without asking.
- Do not do more than the current task.

## Way of working
1. Say your plan in a few lines before editing.
2. After editing, run the code and show the real output.
3. If something fails or you are unsure, say so.