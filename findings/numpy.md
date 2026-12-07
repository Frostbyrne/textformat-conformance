# NumPy datetime64: string with more than 9 fraction digits silently overflows int64 (KNOWN umbrella)

- **Library:** numpy 2.5.5 (the latest on PyPI).
- **Harness impl:** `numpy-datetime64`, 1156 wrong *epochs*.
  - The driver's 5964 DT_WRONG_INSTANT mostly come from the harness always reporting `offset_s` null, because numpy keeps no offset. Judged on epoch alone, 1156 are wrong.
  - All 1156 are unit overflow: 10–13 fraction digits select a ps/fs/as unit; year 0000 overflows at 7–9 digits.
- **Reproducer:** `harness/python/.venv/bin/python -I findings/repro/python_dt.py`
```
np.datetime64('2024-02-29T12:00:00.1234567890')    -> 1969-10-19T15:06:41.268468488712 [datetime64[ps]]
np.datetime64('2024-02-29T12:00:00.1234567890123') -> 1970-01-01T01:48:01.229824574480204 [datetime64[fs]]
```
- **Cause:** the unit is inferred from the digit count, and the ps/fs/as range (about ±106 days to ±9.2 s around 1970) cannot hold 2024. No OverflowError is raised.

## Tracker
- **KNOWN.**
  - #31926 (open) is the umbrella issue for unchecked datetime overflow.
  - #33387 (string → datetime64[ns] silent overflow) was closed as a duplicate of #31926. The maintainer asked that no new issues be opened when an umbrella issue exists.
  - At most, add this unit-inference case to #31926.
- No AI-policy text was found in `doc/source/dev/index.rst` or CONTRIBUTING.
