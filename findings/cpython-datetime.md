# CPython datetime.fromisoformat (KNOWN, some already fixed on main)

- **Version:** CPython 3.14.6. Harness impls `python-stdlib` and `py-fromisoformat`.
- **Reproducer:** `harness/python/.venv/bin/python -I findings/repro/python_csv_stdlib.py`, first block.

| input | 3.14.6 result | status |
|---|---|---|
| `2024-02-29T00:00:080Z` | accepted as 00:00:08 | KNOWN, open: #155175, PR #155177 |
| `2024-02-29T23:59:59\x00Z` | accepted | KNOWN, fixed on main: #158501 (closed 2026-10-22) |
| `2024-02-29T12:00:00+05:60` → +06:00; `+05:99` → +06:39 | accepted | KNOWN, fixed on main for 3.15: #126883, PR #127242 (merged 2025-05-19 after the 3.14 branch) |
| `2024-02-29T23:59:59z` (lowercase z, 370 serious rejects) | rejected | class a: fromisoformat documents ISO 8601, not RFC 3339. Lowercase `t` is accepted only because any separator character is. |
| `csv` field > 131072 chars (3 CSV_REJECT_VALID) | `field larger than field limit` | class a: documented `csv.field_size_limit()` |

- No new report is needed.
