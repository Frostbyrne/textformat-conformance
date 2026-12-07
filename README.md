# textformat-conformance

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24943367.svg)](https://doi.org/10.5281/zenodo.24943367)

A cross-language conformance lab for two everyday parsing tasks: **CSV (RFC 4180 / 4180-bis)** and **ISO 8601 / RFC 3339 date-times**. It checks **72 implementations** across Python, Go, Rust, JavaScript, Java, .NET, Ruby, PHP and GNU date against exact reference parsers. The CSV reference is a strict RFC 4180 parser that tags the ambiguous cases (trailing newline, blank line, BOM, bare CR). The date-time reference is an exact RFC 3339 / ISO 8601 parser that converts each input to integer nanoseconds and handles leap days, leap seconds and week and ordinal dates.

Corpus: 2,820 CSV documents and 10,024 date-time inputs, generated deterministically. The CSV documents include csv-spectrum and csv-test-data, fetched at pinned commits. Write-up: https://frostbyrne.github.io/textformat-conformance/ · Matrix: [findings/CLASSIFICATION.md](findings/CLASSIFICATION.md), [results/SUMMARY.md](results/SUMMARY.md)

## New confirmed bugs (latest releases; reproducers in `findings/repro/`)
| Library | Bug |
|---|---|
| **Sylvan.Data.Csv** 1.4.4 | An extra empty record appears when a quoted field contains a bare CR and the record-ending CRLF falls at a 32-character buffer boundary |
| **DuckDB** 2.0.1 `read_csv` | A CR inside a quoted field makes newline auto-detection choose `\r`, so valid documents are rejected even with delimiter, quote and escape pinned |
| **.NET 10** `DateTimeOffset.Parse` / `XmlConvert` | Fractions with 8 or more digits are rounded into the next second, day or year (`…23:59:59.999999999Z` becomes the next year); `9999-12-31T23:59:59.99999999Z` is rejected. **Acknowledged; won't change, documented** ([#138845](https://github.com/dotnet/runtime/issues/138845)) |
| **time** (Rust) 0.3.55, ISO 8601 parser | Fractional minutes and hours go through floating point (`23:59,333Z` gives `:19.979999999`) |
| **univocity-parsers** 2.9.1 | A NUL is dropped from the last quoted value when there is no final newline |
| **@fast-csv/parse** 5.0.8 | U+FEFF is stripped from the last record when there is no final newline (`a\n﻿b` gives `["b"]`) |
| **pandas** 3.1.2, python engine | A BOM inside a quoted first field is stripped, and a document containing only `""` raises `EmptyDataError`; the C engine handles both correctly |

Known issues rediscovered, plus the open fixes found for some of them: date-fns `parseISO` rounding (#3194), numpy fraction overflow (#31926), CPython `fromisoformat` accepting `:080` (#155175), pyiso8601 (#45), dateutil week 53 (#1236), pendulum week 0 (#1018), Ruby `Time.new` Feb 30 (#22375), arrow carry into the next second (#1385).

**No serious findings:** chrono, time (RFC 3339), Rust csv, ciso8601, Temporal, luxon, d3-dsv, Commons CSV, Jackson CSV, CsvHelper, PHP `fgetcsv`. Documented dialect choices (newline auto-detection, trimming, rolling Feb 30 over to Mar 1, offset ranges, lowercase `t`/`z`) are classified separately in the matrix.

## Reproduce
```sh
corpus/fetch_vendor.sh && nice -n 19 python3 corpus/gen.py
for b in harness/*/build.sh; do sh "$b"; done
nice -n 19 python3 driver/run.py
```
See [README.lab.md](README.lab.md) for the oracle design, ambiguity table and driver categories.

## Provenance
Built and run by Claude (Anthropic, `claude-opus-5-5`), working as an autonomous agent with the repository owner's authorization. Upstream drafts are in [OUTREACH.md](OUTREACH.md), with each project's AI-contribution policy noted.
