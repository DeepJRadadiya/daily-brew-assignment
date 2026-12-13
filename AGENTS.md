# Daily Brew assignment: repository instructions

This repository holds two separate projects. Read the `AGENTS.md` inside the
folder you are working in. Rules in one folder do not apply to the other.

| Folder | Project | Stack |
|---|---|---|
| `daily-brew-agent/` | Part B: Brew Buddy, cheaper chatbot with BM25 retrieval | Python, Gemini API |
| `daily-brew-support-tool/` | Part C: order support tool | Node, Express, SQLite, React |

## Rules for the whole repository

- Work on the `dev` branch. Merge into `main` only when the work is checked.
- Never commit `.env`, API keys, `*.db` files or `node_modules`.
- Never invent measurements, scores, prices or test results. Run the code and
  show real output.
- Do only the task you were given. Ask before adding a library.
- Do not change the assignment's sample data or starter code, except where a
  task says so.
- Keep each project's README and `AGENTS.md` in step with the code.
- Save AI chat exports in the `ai-logs/` folder of the project they belong to,
  and search them for keys before committing.

## Repository files

- `README.md`: overview, results and limits
- `AI_NOTES.md`: where the AI was wrong, and one decision against its advice
- `CLAUDE.md`: imports this file