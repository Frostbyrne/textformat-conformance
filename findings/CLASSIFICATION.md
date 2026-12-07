# Classification of serious/minor findings (full run 2026-12-07, 72 impls, results/)

## How to read this file
- **(a)** means a documented dialect or leniency choice, a documented format subset or range limit, or a harness representation artefact. These are not bugs.
- **(b)** means a candidate bug, confirmed with a minimal public-API reproducer that was checked against the oracle and against an independent implementation.
- **Not serious:** "info" categories (ACCEPT_INVALID syntax, AMBIGUOUS_DIFF, sub-second PRECISION_LOSS, LEAP/OFFSET_POLICY) and "minor" rejects (space separator, leap second, more than 9 fraction digits, year 0000) are not listed per impl.
- **Uncapped data:** counts come from `results/<impl>.summary.json`. The uncapped groupings come from `.scratch/full.py`, re-run against the same corpus.

## Harness artefacts that inflate counts (a)
- **Table APIs (pandas-c, pandas-python, polars, duckdb, duckdb-comma):** results are rectangular, and the harness reports null/NaN cells as `""`. Every `ragged` document therefore appears as CSV_MISPARSE: pandas 428, polars 437, duckdb 295.
- **numpy-datetime64, gnu-date:** these APIs carry no offset, so `offset_s` is always null. On epoch alone:
  - numpy: 1156 of its 5964 DT_WRONG_INSTANT are real wrong epochs (bug b below).
  - gnu-date: 1 of 7753 is a real wrong epoch. `"2024"` is read as the time 20:24 today, which is documented `date -d` behaviour.
- **php-str_getcsv:** a single-record API. Its 2237 misparses are expected, and it is included only as a reference.
- **rust-jiff-zoned:** `ZonedDateTime` requires a `[zone]` annotation by design. All 3992 rejects are (a).

## CSV implementations
| impl | serious | (a) documented / subset | (b) candidate bugs |
|---|---|---|---|
| py-csv, python-stdlib | 3 | `field_size_limit` 131072 (documented) | none |
| pandas-c | 442 | ragged padding (artefact); `EmptyDataError` on blank or empty docs (documented `skip_blank_lines`) | none |
| pandas-python | 559 | as pandas-c | BOM inside quoted first field stripped; `""` record → EmptyDataError: **pandas.md (NEW, minor)** |
| polars | 439 | ragged (artefact; rows longer than the first rejected unless `truncate_ragged_lines`); empty doc → NoDataError | none |
| duckdb, duckdb-comma | 987 / 726 | sniffer guesses the delimiter; auto-detected `skip` drops a short first row; ragged artefact | quoted bare CR makes new-line detection pick `\r` and reject valid docs even with a pinned dialect (689 each): **duckdb.md (NEW)** |
| clevercsv | 72 | dialect *detection* is heuristic by design (wrong quotechar or none on short docs; NoDetectionResult) | none |
| js-papaparse | 755 | newline auto-detected from the first line, so mixed CRLF/LF is not supported; extra `[""]` record after the final newline (documented; `skipEmptyLines`) | none |
| js-csv-parse | 496 | `record_delimiter` auto-detected from the first line (mixed EOL); `relax_column_count` false (ragged rejected) | none |
| js-fast-csv | 1 | n/a | U+FEFF stripped from the last record at EOF: **fast-csv.md (NEW, minor)** |
| js-d3-dsv | 0 | n/a | none |
| go-encoding-csv (+lazyquotes) | 185 | documented: "\r\n in a quoted field is converted to \n"; FieldsPerRecord enforces equal counts | none |
| rust-csv | 0 | n/a | none |
| java-commons-csv-default / rfc4180, java-jackson-csv | 0 | n/a | none |
| java-opencsv / opencsv-rfc4180 | 430 / 429 | CR inside quoted fields becomes LF (BufferedReader line handling; `keepCarriageReturn` defaults false); default backslash escape | none filed (documented setting) |
| java-fastcsv | 1 | 16384-field limit (documented `maxFields`) | none |
| java-univocity | 224 | whitespace trimming defaults; `maxCharsPerColumn` 4096; `#` comments | NUL dropped from the last quoted value at EOF: **univocity-parsers.md (NEW)** |
| dotnet-csvhelper (+autodetect) | 0 | n/a | none |
| dotnet-textfieldparser | 431 | `TrimWhiteSpace` defaults true (documented) | none |
| dotnet-sylvan (+autodetect) | 8 / 8 | 4 = `MaxBufferSize` on 1 MB fields (documented) | phantom `[""]` record after a quoted CR at a 32-char boundary (4 each): **sylvan-data-csv.md (NEW)** |
| ruby-csv | 719 | `row_sep: :auto` takes the first line's terminator, so mixed EOL raises | none |
| php-fgetcsv | 0 | (default backslash escape documented; not hit by corpus) | none |
| sqlite3-import | 3 | CLI `.import` stops a field at NUL (C strings); 2000-column limit | none (sqlite has no GitHub tracker; not pursued) |

## Date-time implementations
- The most common serious reject across many libraries is **lowercase `t`/`z`**. RFC 3339 §5.6 allows it, but ISO 8601 does not.
- APIs documented as ISO 8601, or as a fixed layout, are therefore class (a) on this point: Go `time.RFC3339` (Go docs say the RFC layouts "do not accept all the time formats permitted by the RFCs"), date-fns, moment, pendulum, iso8601, arrow, STJ, XmlConvert (XSD), ParseExact, `time` Iso8601, numpy, `Time.new`, `fromisoformat`.
- **Offset range limits are documented (a):**
  - java.time `ZoneOffset`: ±18:00.
  - .NET `DateTimeOffset`: ±14:00.
  - moment: about −12:00…+14:00 (`invalidOffset`).

| impl | serious | (a) | (b) |
|---|---|---|---|
| python-stdlib / py-fromisoformat | 370 | lowercase z (ISO-only API) | garbage accepted (`:080`, `\x00Z`, `+05:60`): KNOWN or fixed on main, **cpython-datetime.md** |
| dateutil-isoparse | 1 | n/a | `2021-W53-1` accepted: KNOWN #1236, **dateutil-pendulum.md** |
| pendulum-parse | 1851 | lowercase t/z | `2024-W00-1` accepted: KNOWN PR #1018 |
| ciso8601 (both) | 0 | n/a | none |
| iso8601 | 1853 | lowercase t/z | fractional minute read as seconds: KNOWN PR #45, **pyiso8601.md** |
| arrow-get | 2259 | lowercase t/z; documented microsecond rounding (384 carry into the next second) | see arrow.md (related PR #1385) |
| pandas-timestamp | 159 | `Timestamp` ns range ends 2262 (documented OutOfBoundsDatetime) | none |
| numpy-datetime64 | 7816 | offset not kept (artefact); lowercase | unit inferred from digit count → silent int64 wrap (1156): KNOWN umbrella #31926, **numpy.md** |
| js-date-parse / js-new-date | 559 | `0000-01-01 00:00:00Z` → year 2000 via implementation-defined legacy parser | day overflow (Feb 30 → Mar 1) accepted: KNOWN non-conformance, **v8-date-parse.md** |
| js-dayjs / dayjs-utc | 573 | inherits Date | inherits the V8 day overflow |
| js-temporal-instant | 0 | leap second clamped (spec) | none |
| js-luxon-fromISO | 0 | n/a | none |
| js-date-fns-parseISO | 2778 | lowercase t/z | float-ms rounding into the next second, pre-1970 off-by-1 ms, week 53 accepted: KNOWN #3194/#3029/PR #4223, **date-fns.md** |
| js-moment-parseZone | 2328 | lowercase; offset range | none |
| go-time-rfc3339(nano) | 1850 | lowercase t/z (documented) | none |
| rust-chrono-rfc3339 / chrono-iso | 0 | n/a | none |
| rust-time-rfc3339 | 0 | n/a | none |
| rust-time-iso8601 | 1851 | lowercase t/z (ISO-only profile) | fractional minute 1 ns low (f64 truncation): **rust-time.md (NEW, minor)** |
| rust-jiff-timestamp | 667 | `Timestamp` range ends 9999-12-30T22:00Z (documented); lowercase | none |
| rust-jiff-zoned | 3992 | requires `[zone]` | none |
| java-instant/odt/zdt/iso-date-time | 798 each | ZoneOffset ±18:00 | none |
| dotnet-dto-parse / dotnet-xmlconvert | 1357 / 2323 | ±14 h; lowercase (XmlConvert) | 8+ fraction digits rounded into the next second/day/year, and `9999-12-31T23:59:59.99999999Z` rejected: **dotnet-runtime.md (NEW → acknowledged; won't change, documented; [#138845](https://github.com/dotnet/runtime/issues/138845))** |
| dotnet-stj, parseexact-o, parseexact-iso | 2356 / 3876 / 2593 | fixed formats; ±14 h; lowercase | none |
| ruby-time-iso8601 | 104 | day rollover documented (#5988, #21307) | minute 95 accepted via offset arithmetic: already fixed in time 0.5.0, **ruby-time.md** |
| ruby-time-new | 1952 | lowercase; rollover; digit string = year | self-inconsistent Time for Feb 30: KNOWN Bug #22375 |
| ruby-datetime-iso8601 | 977 | Julian calendar before 1582 (`Date::ITALY`) | none |
| php-date_create | 302 | PHP documents overflow (Feb 30 → Mar 1); `2024` = time 20:24; `hh:mm.ss` accepts `.` as a time separator | none |
| php-fromformat-rfc3339(-ext) | 3755 / 3445 | fixed format (no fraction, or exactly `.v` 3 digits); documented overflow with warnings | (info only: `+095:30` → 95 s offset, 3-digit year accepted; not pursued) |
| gnu-date | 7753 | offset not recoverable (artefact); `"2024"` read as a time of day | none |

## Crashes, timeouts, protocol errors
None in the full run: 0 ERROR, 0 CRASH, 0 TIMEOUT across all 72 implementations.
