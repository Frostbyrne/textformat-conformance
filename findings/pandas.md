# pandas read_csv (python engine): BOM inside a quoted first field is stripped (NEW, minor)

- **Library:** pandas 3.1.2 (the latest on PyPI).
- **Harness impl:** `pandas-python`. 104 non-ragged CSV_MISPARSE and REJECT_VALID results come from the two items below.

## Reproducer
In `findings/repro/python_csv_stdlib.py`.
```python
pd.read_csv(io.StringIO('"﻿ab",x\n'), header=None, dtype=str, engine='python').values.tolist()  # [['ab','x']]
pd.read_csv(io.StringIO('"﻿ab",x\n'), header=None, dtype=str, engine='c').values.tolist()       # [['﻿ab','x']]
pd.read_csv(io.StringIO('""\n'), header=None, engine='python')   # EmptyDataError; engine='c' -> one row
```
- **BOM:** the document does not start with a BOM, it starts with a quote. U+FEFF is data inside a quoted field.
- **Cause:** `PythonParser._check_for_bom` strips it after csv-module dequoting, so it can no longer tell the BOM was quoted.
- **Second item:** a lone `""` record is treated as an empty file by the python engine.

## Verification
- Oracle: `[["﻿ab","x"]]` and `[[""]]`.
- The C engine and CPython `csv` agree with the oracle.

## Tracker
- #31609 (closed 2020) covers a different `_check_for_bom` bug, where fields after the BOM were dropped.
- #72414 (open PR) is about blank records after the header.
- No match for either item: **NEW**, minor.
- **AI policy:** the "Automated contributions policy" in `contributing.rst` requires:
  - disclosure of the specific tool used;
  - full human review;
  - that contributors "must not use AI to speak for you";
  - running the `pandas-review` agent skill before opening a PR.

## Documented behaviour (class a)
- **Ragged rows:** pandas, polars and duckdb return a rectangular table and the harness reports null cells as `""`. Ragged rows therefore look padded. This is a representation choice, not a bug.
- **Blank lines and empty input:** `skip_blank_lines=True` is the default. An empty document raises `EmptyDataError`.
