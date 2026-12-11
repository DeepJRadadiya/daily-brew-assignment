## Retrieval missed the order entry
- Problem: the angry "money back" question did not retrieve kb-004.
- First fix: filler-word filter and synonyms. Tests passed, but kb-004
  was still missing.
- Caught by: reading the before/after ids.
- Second fix: [write the real result]