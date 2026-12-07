# textformat-conformance

Differential conformance testing of CSV (RFC 4180) and date-time (RFC 3339 / ISO 8601) parsers
against exact reference oracles.

## Layout

```
oracle/csv_ref.py     strict RFC 4180 (+4180-bis) parser/classifier; decisions D1-D9 + ambiguity table in docstring
oracle/dt_ref.py      exact RFC 3339 parser + ISO 8601 extension profile; decisions R1-R7 in docstring
oracle/selftest.py    oracle checks: dt arithmetic vs CPython datetime (25k random cases),
                      csv oracle vs vendored csv-spectrum / csv-test-data expectations
corpus/fetch_vendor.sh  fetches vendored suites at pinned SHAs into corpus/vendor/ (gitignored)
corpus/gen.py         deterministic generator -> corpus/csv.jsonl, corpus/dt.jsonl (oracle verdicts embedded)
driver/run.py         runs harness/*/impls.json, judges, writes results/
driver/faulty/        deliberately broken harness to self-test CRASH/TIMEOUT/ERROR handling
harness/<dir>/        one dir per language/library: build.sh (pinned versions), impls.json, harness source
harness/python-selftest/  CPython 3.14 csv (excel dialect defaults) + datetime.fromisoformat
results/              <impl>.jsonl (findings, capped 400/category), <impl>.summary.json, SUMMARY.md
```

## Commands

```sh
cd ~/textformat-conformance
corpus/fetch_vendor.sh                       # once; pinned SHAs
nice -n 19 python3 oracle/selftest.py        # oracle self-check (exit 0 = ok)
nice -n 19 python3 corpus/gen.py             # regenerate corpus (byte-identical on rerun)
harness/python-selftest/build.sh             # each harness: build.sh then registered via impls.json
nice -n 19 python3 driver/run.py             # all impls; --impl NAME, --harness DIR, --only csv|dt, --limit N
nice -n 19 python3 driver/run.py --harness-root driver/faulty --out /tmp/x --timeout 3   # driver self-test
```

## Harness protocol

One executable serves ONE implementation; JSON lines on stdin/stdout, flush after each line.

```
{"op":"info"} -> {"impl":"<name + exact version>","ops":["csv","dt"]}
{"op":"csv","docs":[...],"opts":{}} -> {"r":[ [[field,...],...] | "err:<msg>", ...]}
{"op":"dt","s":[...]} -> {"r":[{"epoch_ns":"<int str>","offset_s":<int|null>,"frac_digits_kept":<int>} | "err:<msg>", ...]}
```
CSV: library DEFAULT settings for standard comma CSV, no header interpretation (document any header
neutralisation in the harness), fields exactly as yielded. DT: the library's standard ISO 8601/RFC 3339
parser; naive/local inputs -> epoch as if UTC, offset_s null; leap seconds -> whatever the library does.
Register `harness/<dir>/impls.json` = `{"impl-name": ["argv0 relative to dir", ...]}` and a
`harness/<dir>/build.sh` with pinned versions.

## Categories

See driver/run.py docstring. Serious: CSV_MISPARSE, CSV_REJECT_VALID, DT_WRONG_INSTANT,
DT_REJECT_RFC3339 (core forms), DT_ACCEPT_INVALID (impossible dates/times), DT_PRECISION_LOSS that
changes the second, ERROR, CRASH, TIMEOUT. Informational: CSV_ACCEPT_INVALID, CSV_AMBIGUOUS_DIFF,
DT_PRECISION_LOSS (sub-second), DT_LEAP_POLICY, DT_OFFSET_POLICY, DT_ACCEPT_INVALID (syntax),
DT_REJECT_RFC3339 minor (space-sep, leap-second, frac>9, year-0000).

## Vendored data

- csv-spectrum @ d30e80f8b99d2eecb3778f1d7b9ed1cb425502ec — BSD-2-Clause (declared in package.json; no LICENSE file).
- csv-test-data @ e4c25ebd65902671bc53eedc67275c2328067dbe — no license declared; fetched locally for
  testing only, not redistributed (corpus/vendor/ is gitignored).
- Known vendored disagreement: csv-spectrum `location_coordinates.csv` contains a DQUOTE in a
  non-escaped field (RFC 4180-invalid) and its JSON's phone number does not match the CSV; the oracle
  classifies it invalid (see oracle/selftest.py KNOWN).
