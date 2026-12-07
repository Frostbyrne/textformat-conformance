# dateutil.isoparse and pendulum.parse: impossible ISO week dates accepted (KNOWN)

- **Reproducer:** `findings/repro/python_dt.py`.
```
dateutil.parser.isoparse('2021-W53-1') -> 2022-01-03   (2021 has 52 ISO weeks; date.fromisocalendar raises)
pendulum.parse('2024-W00-1')            -> 2023-12-25   (week 00 does not exist)
```
- **dateutil 4.0.0: KNOWN.** Issue #1236 (open). Fix PRs #1457, #1551, #1582 and #1659 are all open.
- **pendulum 3.3.0: KNOWN.** PR #1018 (open), "Reject an ISO week date outside week 1-53 or weekday 1-7".
- **pendulum, class a:** rejects lowercase `t`/`z` and attaches UTC to offset-less input (documented default).
