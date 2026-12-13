# Daily Brew Support Tool

A small support dashboard for looking up customer orders and replying to open
tickets. It uses Express, SQLite, and a React client.

## Run locally

With Node.js 20 or newer, from this directory:

```powershell
npm install
npm --prefix client install
node server/db.js
npm --prefix client run build
npm start
```

Open [http://localhost:3000](http://localhost:3000). These steps take under
five minutes on a typical machine with Node.js installed and dependencies
available. The existing CSV files already contain 100,000 orders; no data
generator or extra sample data is needed. `node server/db.js` rebuilds
`data/support.db` from those CSV files (it does not append to the CSVs). Back
up the database first if it contains anything you need to preserve.

Set `PORT` to change the server port. Set `REFERENCE_DATE` to a calendar date
in `YYYY-MM-DD` form to evaluate late shipments against a fixed date; by
default, the server uses the current UTC date.

Run the automated tests with:

```powershell
npm test
```

To measure the current SQLite database, rebuild it from the CSV files and run:

```powershell
node server/db.js
node scripts/benchmark.js
```

## Features

- Search by exact customer phone, order ID, or AWB. Phone searches accept
  spaces and an optional `+91` prefix; order IDs and AWBs are case-insensitive.
- Show all orders for the matched customer, newest first, with an exact
  order/AWB match highlighted.
- Summarize total orders by status and show the search request duration in the
  Search page.
- Show open tickets, each customer's latest order, late-shipment and
  multiple-open-ticket flags, and a suggested reply that can be edited and
  copied.
- Keep order and ticket data in CSV files and rebuild the SQLite database from
  those source files.

The API endpoints are `GET /api/search?q=...` and `GET /api/tickets`.

## Data assumptions

- `data/orders.csv` includes `shipped_at`. It is blank when no shipment time is
  available. An order is flagged late only when its status is `shipped` and
  the shipped calendar date is more than seven days before `REFERENCE_DATE`;
  exactly seven days is not late.
- T503 is an open ticket for Asha, the same customer as T501, so these sample
  tickets demonstrate the multiple-open-tickets flag.
- Replies are templates based on local order statuses. They do not provide
  medical advice, promise refunds, or promise delivery dates.
- The current CSV set contains 100,000 orders and 3 tickets. It is mutable
  sample data; rebuild the database after changing either CSV.

## Search benchmark

The following are real local measurements from a temporary SQLite rebuild of
the 100,000-order CSV dataset, recorded before restoring the four assignment
sample orders. Each query was warmed up for 1,000 iterations, then measured
for 5,000 iterations with result rows materialized. Values are per-query
average, median, and p95 elapsed time in milliseconds; they are SQLite query
timings, not browser or full HTTP request timings. Rebuild and run
`node scripts/benchmark.js` to measure the current CSV data.

| Lookup | Matching customer's orders | Average | Median | p95 |
| --- | ---: | ---: | ---: | ---: |
| Phone search | 79 | 0.3457 ms | 0.3269 ms | 0.4668 ms |
| Order ID `DB57180` | 79 | 0.4827 ms | 0.4176 ms | 0.7659 ms |
| AWB `DBAWB930150` | 79 | 0.7118 ms | 0.4398 ms | 1.9390 ms |

These are machine- and dataset-specific measurements, not a performance
guarantee. The Search page's timer measures from the browser request start
through response JSON parsing, so it includes network and server overhead and
will not equal the benchmark timings above.

## Indexes

- `order_id` is the primary key, so SQLite creates an index used to resolve
  exact order-ID lookups.
- `idx_orders_awb` supports exact AWB lookups without scanning all orders.
- `idx_orders_customer_phone_created_at` supports finding a customer's orders
  and their newest-first ordering. The final `order_id` tie-break can still
  require a temporary sort when timestamps match.

## Limits and safety

- Search is exact; it does not do partial matching, fuzzy matching, or search
  by customer name.
- Search returns the customer's complete order history without pagination.
- Shipment status is the local CSV value; the tool does not contact couriers
  for live tracking.
- There is no login or access control. **Do not expose this app publicly with
  real customer data.** Keep it on a trusted local network and use synthetic
  data for demonstrations.

## Next steps

- Add authentication and authorization before any deployment.
- Add pagination and input/data validation for larger or operational datasets.
- Add a secure CSV import workflow and, if required, live courier status
  integration.
