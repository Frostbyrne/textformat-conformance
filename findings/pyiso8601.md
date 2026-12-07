# iso8601 (pyiso8601) 2.1.0: fractional minute misparsed as seconds (KNOWN)

- **Harness impl:** `iso8601`, 3 DT_WRONG_INSTANT.
- **Reproducer:** `findings/repro/python_dt.py`.
```
iso8601.parse_date('2024-02-29T23:59.5Z') -> 2024-02-29T23:00:59.500000+00:00   (expected 23:59:30, or a rejection)
```
- The regex lets the "59.5" after `hh:` be taken as `second` with the minute absent.
- **KNOWN:** PR micktwomey/pyiso8601#45 (open), "Reject fractional minutes instead of silently misparsing them as seconds". PR #46 (open) covers out-of-range offset minutes.
- **Class a:** lowercase `t`/`z` are rejected, and offset-less input gets UTC by default (documented `default_timezone`).
