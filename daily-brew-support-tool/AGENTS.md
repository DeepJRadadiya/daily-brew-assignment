# Support tool (Part C): instructions

## Goal
Help the Daily Brew support team answer "Where is my order?" quickly and
correctly.

## Stack
Node 20+, Express, better-sqlite3, csv-parse, React with Vite, `node:test`.
Ask before adding any other library.

## Structure
- `data/`: `orders.csv`, `tickets.csv`
- `server/`: `db.js`, `search.js`, `replies.js`, `flags.js`, `index.js`
- `client/`: React app
- `scripts/`: data generator and benchmark
- `tests/`: server tests
- `ai-logs/`: AI chat exports and `mistakes.md`

## Run (keep in step with README.md)
```text
npm install
npm --prefix client install
npm --prefix client run build
node server/db.js        # rebuild the database from the CSV files
npm start
node --test              # run the tests
```

## Rules
- SQL always uses parameters. Never build queries by joining strings.
- Phone numbers, order ids and AWBs are text, never numbers.
- Search uses exact matches on indexed columns. For an order id or AWB, find
  the customer and return all of their orders, newest first.
- Suggested replies are fixed templates by order status. No LLM calls.
- Never promise a refund, a replacement or a delivery date in a reply.
- Late flag: status is `shipped` and shipped more than 7 days before the
  reference date. Exactly 7 days is not late. Keep the rule in `flags.js` and
  its tests in step.
- Second flag: a customer with more than one open ticket.
- Every status in the data needs a reply template, including processing and
  cancelled.
- The reply box is editable, and edits must survive switching tickets.
- Plain CSS. No login, Redux or UI library.

## Data rules
- The assignment's four sample orders (DB10231 to DB10234) and tickets T501
  and T502 must stay unchanged in the data. `shipped_at` is a column we added.
- Generated data must be realistic: most shipped orders are recent, and each
  customer has a small number of orders.
- Do not commit the `.db` file. It is rebuilt from the CSV files.

## Do not
- Do not commit `.env`, `*.db`, `node_modules` or `client/dist`.
- Do not invent timings or test results. Run the benchmark and show output.
- Do only the current task. Show real output after every change.