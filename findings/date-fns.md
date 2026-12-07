# date-fns parseISO: float fractional seconds and week 53 (KNOWN)

- **Library:** date-fns 4.4.0 (the latest on npm).
- **Harness impl:** `js-date-fns-parseISO`.
  - 618 serious DT_PRECISION_LOSS (the instant moves into the next second).
  - 309 DT_WRONG_INSTANT.
  - 1 DT_ACCEPT_INVALID.
- **Reproducer:** `cd harness/js && TZ=UTC node ../../findings/repro/date-fns-parseISO.mjs`. The reference column comes from Temporal.Instant, floored to ms.
```
1969-12-31T23:59:59.1234Z       parseISO -> 1969-12-31T23:59:59.124Z   reference -> …59.123Z
2024-12-31T23:59:59.999999999Z  parseISO -> 2025-01-01T00:00:00.000Z   reference -> 2024-12-31T23:59:59.999Z
2021-W53-1                      parseISO -> 2022-01-03T00:00:00.000Z   reference -> rejected (2021 has 52 ISO weeks)
```

## Cause
- `parseTime` returns `seconds * 1000` from `parseFloat`, which can be a fractional number of milliseconds.
- `new Date(t)` applies TimeClip, which truncates toward zero.
- **Before 1970:** truncation toward zero moves the result *up* by up to 1 ms. Example: .1234 becomes .124, which is no truncation or rounding of the input.
- **Large epochs:** float addition rounds 999.9999 ms up to 1000.
- **Week 53:** `validateWeekDate` accepts week 53 in every year.

## Tracker
- **KNOWN.**
  - #3194 (open) and #3029 (open) cover rounding into the next second; PRs #3199 and #4416 are open.
  - The pre-1970 direction has the same root cause. It is not mentioned in those issues and could be added there as a comment.
  - Week 53: PR #4223 (open), "fix(parseISO): reject ISO week 53 in 52-week years".
- **Documented subset (class a):** lowercase `t`/`z` are rejected (ISO 8601 rather than RFC 3339).
- No AI-policy text was found in CONTRIBUTING.md.
