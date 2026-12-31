# Outreach

Ready-to-file upstream reports, one per finding. Searches were done on 2026-12-07; check again before filing. **Respect each project's AI policy** (noted below).

| # | Target | Title | Evidence | AI policy |
|---|---|---|---|---|
| 1 | https://github.com/MarkPflug/Sylvan/issues/new | Sylvan.Data.Csv: extra empty record when a quoted bare CR precedes a CRLF at a 32-char buffer boundary | findings/sylvan-data-csv.md | none found |
| 2 | https://github.com/duckdb/duckdb/issues/new | read_csv: CR inside a quoted field makes newline detection pick \r and valid files are rejected | findings/duckdb.md | **strict: no autonomous agents; a human must write the issue in their own words** |
| 3 | https://github.com/dotnet/runtime/issues/new | DateTimeOffset.Parse/XmlConvert round 8-or-more-digit fractions into the next second, day or year; 9999-12-31…99999999Z rejected | findings/dotnet-runtime.md | none found |
| 4 | https://github.com/time-rs/time/issues/new | ISO 8601 parser: fractional minutes and hours computed via floating point (23:59,333Z → :19.979999999) | findings/rust-time.md | **requires human-written communication and disclosure** |
| 5 | https://github.com/uniVocity/univocity-parsers/issues/new | NUL dropped from the last quoted value without a final newline | findings/univocity-parsers.md | none found (project appears unmaintained) |
| 6 | https://github.com/C2FO/fast-csv/issues/new | U+FEFF stripped from the last record when there is no final newline | findings/fast-csv.md | none found |
| 7 | https://github.com/pandas-dev/pandas/issues/new | python engine strips a BOM inside a quoted first field; `""` raises EmptyDataError (C engine is correct) | findings/pandas.md | **disclose tool; human must speak for themselves; run pandas-review** |
| 8 (comment) | https://github.com/date-fns/date-fns/issues/3194 | parseISO is also 1 ms high before 1970 (same root cause) | findings/date-fns.md | none found |

## Log
| Date | Item | Status |
|---|---|---|
| 2026-12-07 | all | drafted |
| 2026-12-07 | 1 Sylvan | filed by monitor outreach fork: https://github.com/MarkPflug/Sylvan/issues/297 |
| 2026-12-07 | 3 dotnet/runtime | filed: https://github.com/dotnet/runtime/issues/138845 |
| 2026-12-07 | 5 univocity-parsers | filed: https://github.com/uniVocity/univocity-parsers/issues/554 |
| 2026-12-07 | 6 fast-csv | filed: https://github.com/C2FO/fast-csv/issues/1335 |
| 2026-12-07 | 8 date-fns #3194 | commented: https://github.com/date-fns/date-fns/issues/3194#issuecomment-7486338588 |
| 2026-12-07 | 2 duckdb, 4 time-rs, 7 pandas | SKIPPED: project policy requires human-written reports (needs the user) |

## Responses and outcomes (maintenance pass 2026-12-07)
- dotnet/runtime#138845: bot-tagged area-System.DateTime, untriaged. No human activity yet.
| 2026-12-07 | dotnet/runtime#138845 | maintainer (tarekgh): rounding is preferred for Parse; STJ consistency left to STJ owners (links #27673). Replied with the MaxValue overflow edge case. |
| 2026-12-07 | dotnet/runtime#138845 | resolved: maintainer confirmed the MaxValue rounding edge case; acknowledged; won't change, documented. STJ consistency left to its owners. |
| 2026-12-12 | 6 fast-csv | #1335: an outside contributor (RafuCyberSec) reproduced it and is working on a fix (strip a BOM only at the very start of input, with tests for the last-record case). No reply needed. https://github.com/C2FO/fast-csv/issues/1335 |
| 2026-12-30 | 1 Sylvan | #297: a third party verified that PR #299 fixes our case (bare CR before CRLF at a 32-char buffer boundary) and found a related LF case, addressed in PR #302. Both PRs open; no reply needed |
