# Brew Buddy

Brew Buddy is a repository containing two related but independently run coffee
support projects. One explores how to reduce LLM costs while preserving answer
quality; the other helps support staff look up order and ticket information.

## Projects

### Daily Brew Agent

The Python agent compares a baseline that sends the full knowledge base with
an improved version that uses BM25 retrieval to select relevant entries
before calling the same LLM function. It runs evaluations and reports token
usage, estimated cost, latency, and answer scores. The health-safety entry is
always included.

[Read the agent README](./daily-brew-agent/README.md) for setup, evaluation
commands, measured results, assumptions, and limitations.

### Daily Brew Support Tool

The support dashboard uses React, Express, and SQLite. Staff can search order
history by phone number, order ID, or AWB, review open tickets and order flags,
and edit or copy suggested replies. The current CSV files already contain
100,000 orders; the database is rebuilt from those files.

[Read the support-tool README](./daily-brew-support-tool/README.md) for setup,
API details, benchmark results, data assumptions, and safety limitations.

## How they fit together

These are separate parts of the assignment, not a single integrated
application. The agent answers questions using its knowledge base, while the
support tool reads its order and ticket data from CSV files and SQLite.

## Before running

- The agent requires Python 3.10 or newer and a locally configured model API
  key.
- The support tool requires Node.js 20 or newer. It has no login or access
  control; 
- Each project has its own tests and detailed run instructions in its README.
