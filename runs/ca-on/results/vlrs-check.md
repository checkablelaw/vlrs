## VLRS check: `ca-on`

- formalisation.json: jurisdiction 'ca-on', as_of '2026-12-19', as_known_on '2026-12-19'
- results/faults.csv: 14 rows, results/faults.jsonl: 14 rows; totals count results/faults.jsonl

| Check | Tested | Issues |
|---|---:|---:|
| formalisation.json parses | 1 | 0 |
| formalisation.json dates are real days | 6 | 0 |
| faults.csv and faults.jsonl hold the same ids | 1 | 0 |
| fields are text | 28 | 0 |
| every row has an id | 28 | 0 |
| ids are unique | 14 | 0 |
| family is one of the five | 28 | 0 |
| basis is proved, mechanical or reading | 28 | 0 |
| dates are real days | 130 | 0 |
| every row names a source | 28 | 0 |
| every reference row names a target | 28 | 0 |
| summary.json parses | 1 | 0 |
| summary.json counts equal the rows | 4 | 0 |

### Notes

- 1 of 4 sources carry neither `sha256` nor `commit` (shared standards, section 7): Ontario e-Laws, consolidated statutes and regulations, current and historical ve....

### What this check does not do

- It asks no register. The dated check runs elsewhere.
- It does not interpret law and is no legal review.
- It does not change repository files; it writes the job summary.
- It reads no token. From the environment it reads its own settings, and with feed on the runner's proxy settings.

