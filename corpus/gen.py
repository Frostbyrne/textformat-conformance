#!/usr/bin/env python3
"""Deterministic corpus generator.

Writes corpus/csv.jsonl and corpus/dt.jsonl.  Every case carries the oracle verdict
(oracle/csv_ref.py, oracle/dt_ref.py) so the driver never re-derives expectations.
Vendored suites are read from corpus/vendor/ (run corpus/fetch_vendor.sh first; pinned SHAs).
Re-running produces byte-identical output (fixed RNG seed, sorted iteration).
"""
import hashlib
import itertools
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "oracle"))
import csv_ref  # noqa: E402
import dt_ref  # noqa: E402

SEED = 20261207


# ------------------------------------------------------------------ CSV
CONTENT = {  # field content classes
    "empty": "",
    "plain": "abc",
    "comma": "a,b",
    "quote": 'a"b',
    "CR": "a\rb",
    "LF": "a\nb",
    "CRLF": "a\r\nb",
    "space-padded": "  ab  ",
    "unicode": "héllo 日本 \U0001F642",
    "BOM-at-start": "﻿ab",
}
EOLS = {"CRLF": ["\r\n"], "LF": ["\n"], "mixed": ["\r\n", "\n"]}


def render(value, quoted):
    return '"' + value.replace('"', '""') + '"' if quoted else value


def join_rows(rows, eol, final):
    seps = EOLS[eol]
    out = []
    for i, r in enumerate(rows):
        out.append(",".join(r))
        if i < len(rows) - 1 or final:
            out.append(seps[i % len(seps)])
    return "".join(out)


def csv_cases():
    cases = []

    def add(src, doc, gen=None):
        cases.append({"src": src, "doc": doc, "gen": gen or {}})

    # 1. vendored suites
    vend = os.path.join(HERE, "vendor")
    for suite, sub in (("csv-spectrum", "csvs"), ("csv-test-data", "csv")):
        d = os.path.join(vend, suite, sub)
        if not os.path.isdir(d):
            print(f"WARNING: {d} missing; run corpus/fetch_vendor.sh", file=sys.stderr)
            continue
        pin = open(os.path.join(vend, suite, ".pinned")).read().strip()
        for f in sorted(os.listdir(d)):
            raw = open(os.path.join(d, f), "rb").read()
            add(f"vendor:{suite}@{pin[:12]}/{f}", raw.decode("utf-8"), {"file": f})

    # 2. pair combinations: content x quoting (per field) x EOL x final newline
    names = list(CONTENT)
    for c1, q1, c2, q2 in itertools.product(names, (False, True), names, (False, True)):
        f1, f2 = render(CONTENT[c1], q1), render(CONTENT[c2], q2)
        rows = [[f1, f2], [f2, f1], ["p", "q"]]
        for eol, final in itertools.product(EOLS, (True, False)):
            add("gen:pair", join_rows(rows, eol, final),
                {"c1": c1, "q1": q1, "c2": c2, "q2": q2, "eol": eol, "final_eol": final})
    # 3. single-field documents (field alone at document start: BOM-at-start is a leading BOM here)
    for c, q, eol, final in itertools.product(names, (False, True), EOLS, (True, False)):
        add("gen:single", join_rows([[render(CONTENT[c], q)], ["x"]], eol, final),
            {"c": c, "q": q, "eol": eol, "final_eol": final})
        add("gen:single-only", render(CONTENT[c], q) + ("\r\n" if final else ""),
            {"c": c, "q": q, "final_eol": final})
    # 4. varying field counts (ragged and uniform), incl. trailing empty fields
    for counts in ([1], [2], [3, 3, 3], [1, 2, 3], [3, 2, 1], [5, 1, 5], [1, 1, 1, 1], [10, 10], [2, 4]):
        for q, eol, final in itertools.product((False, True), EOLS, (True, False)):
            rows = [[render(f"r{i}f{j}", q) for j in range(n)] for i, n in enumerate(counts)]
            add("gen:fieldcount", join_rows(rows, eol, final),
                {"counts": counts, "q": q, "eol": eol, "final_eol": final})
            rows = [[render(f"r{i}f{j}" if j < n - 1 else "", q) for j in range(n)] for i, n in enumerate(counts)]
            add("gen:fieldcount-trailing-empty", join_rows(rows, eol, final),
                {"counts": counts, "q": q, "eol": eol, "final_eol": final})
    # 5. hand-written edge documents
    edges = ["", "\n", "\r\n", "\n\n", "\r\n\r\n", "\r", "\r\r", ",", ",\n", ",,", '""', '""\n', '"', '"""', '""""',
             '"a""b"', '"a"""', '""""""', 'a,"b"c', 'a, "b"', '"a" ,b', ' "a"', 'a"', 'a""b', '"a"b"c"',
             'a\r', 'a\rb', 'a\r\rb', '"a\rb"', '"a\r"\n', '"a"\r', '"a"\rb', 'a\n\n\nb', 'a\n\nb\n',
             'a\r\n\r\nb\r\n', '\na', '\n\na', '﻿', '﻿\n', '﻿""', '﻿"a",b\n', '﻿a,b\n',
             '﻿﻿a', 'a,﻿b', 'a\x00b,c', 'a\tb,c', '"a\x00b"', 'a\x0bb', '"\n"', '"\r\n"', '"\r"',
             '"a\n\nb"\n', 'a,b,c\n1,2\n', '"",""\n""', 'x\n"', '"unterminated\nline\n', 'a,b\r\nc,"d\r\n',
             " a,b c\n", ' a,b\n', 'a,b\n\n', 'a,b\r\n\r\n', 'a,b\n\n\n', '"a"\n\n"b"\n',
             '"a",\n', '\n,\n', '"﻿"', 'abc"']
    for e in edges:
        add("gen:edge", e)
    # 6. very long fields (1 MB) and many records
    mb = 1 << 20
    add("gen:large", "x" * mb + ",y\n", {"what": "1MB unquoted field"})
    blk = ("q" * 997) + '""' + "\r\n"
    big = (blk * (mb // len(blk) + 1))[:mb]
    add("gen:large", '"' + big + '",tail\r\n', {"what": "1MB quoted field with escaped quotes and CRLF"})
    add("gen:large", '"' + ("é日\U0001F642" * (mb // 3)) + '"\n', {"what": "1M-char unicode quoted field"})
    add("gen:large", ",".join(f"f{i}" for i in range(20000)) + "\n", {"what": "one record, 20000 fields"})
    add("gen:many", "".join(f"{i},v{i},\"q{i}\"\n" for i in range(100000)), {"what": "100000 records LF"})
    add("gen:many", "".join(f"{i},\"a\r\nb\"\r\n" for i in range(50000)), {"what": "50000 records CRLF, embedded CRLF"})
    add("gen:many", "\n" * 10000, {"what": "10000 blank lines"})
    # dedupe (keep first) and classify
    seen, out = set(), []
    for c in cases:
        h = hashlib.sha256(c["doc"].encode("utf-8", "surrogatepass")).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        c["id"] = f"csv-{len(out):05d}"
        c.update(csv_ref.classify(c["doc"]))
        if c["src"].startswith("vendor:csv-test-data") and c["gen"]["file"].startswith("bad-header-"):
            c["tags"] = sorted(set(c["tags"]) | {"header-schema-only"})
            c["note"] = "csv-test-data 'bad-header-*' files are invalid only w.r.t. an expected header; RFC 4180 syntax decides here"
        out.append(c)
    return out


# ------------------------------------------------------------------ datetime
OFFSETS = ["Z", "z", "+00:00", "-00:00", "+05:30", "-08:00", "+23:59", "-23:59", "+14:00"]
SEPS = ["T", "t", " "]
BASES = [  # (date, time) chosen for edge value
    ("2024-02-29", "23:59:59"), ("1970-01-01", "00:00:00"), ("1969-12-31", "23:59:59"),
    ("0000-01-01", "00:00:00"), ("9999-12-31", "23:59:59"), ("2000-03-01", "12:34:56"),
]
FRAC_DIGITS = ["123456789012", "999999999999", "000000000001", "500000000000"]


def dt_inputs():
    S = []

    def add(src, s):
        S.append((src, s))

    # RFC 3339 grammar enumeration
    for (d, t), sep, off in itertools.product(BASES, SEPS, OFFSETS):
        for n in range(0, 13):
            for fd in (FRAC_DIGITS if n else [""]):
                add("rfc:enum", f"{d}{sep}{t}{'.' + fd[:n] if n else ''}{off}")
    # all offsets (hour/minute sweep)
    for oh in range(0, 25):
        for om in (0, 1, 30, 45, 59, 60):
            for sg in "+-":
                add("rfc:offset-sweep", f"2024-06-15T12:00:00{sg}{oh:02d}:{om:02d}")
    # month lengths / leap days
    for y in (1900, 2000, 2100, 2023, 2024, 1600, 2400, 0, 4, 1, 9996, 9999, 1970, 1972):
        for m in range(1, 13):
            last = dt_ref.mdays(y, m)
            for d in (last, last + 1, 0, 1):
                add("rfc:calendar", f"{y:04d}-{m:02d}-{d:02d}T00:00:00Z")
        for d in ("02-28", "02-29", "02-30", "03-01"):
            add("rfc:leapday", f"{y:04d}-{d}T12:00:00Z")
            add("iso:leapday-date-only", f"{y:04d}-{d}")
    for m in (0, 13, 99):
        add("rfc:calendar", f"2024-{m:02d}-01T00:00:00Z")
    # time field ranges
    for hh in (0, 23, 24, 25, 99):
        for mi in (0, 59, 60):
            for ss in (0, 59, 60, 61):
                add("rfc:timefields", f"2024-01-15T{hh:02d}:{mi:02d}:{ss:02d}Z")
    # leap seconds: every real one, UTC and shifted local offsets, with fractions; non-real dates
    for (y, m, d) in sorted(dt_ref.LEAP_SECOND_DAYS):
        add("rfc:leap-real", f"{y:04d}-{m:02d}-{d:02d}T23:59:60Z")
    for s in ["2016-12-31T23:59:60.5Z", "2016-12-31T23:59:60.999999999Z", "2017-01-01T05:29:60+05:30",
              "2016-12-31T15:59:60-08:00", "2016-12-31t23:59:60z", "2016-12-31 23:59:60Z",
              "2016-12-31T23:59:60-00:00", "2015-06-30T23:59:60.123456789012Z",
              "2017-12-31T23:59:60Z", "2024-06-30T23:59:60Z", "2024-02-29T23:59:60Z", "2016-12-31T23:58:60Z",
              "2016-12-31T12:30:60Z", "2016-12-31T23:59:60+05:30", "1971-12-31T23:59:60Z",
              "1969-12-31T23:59:60Z", "0000-12-31T23:59:60Z", "9999-12-31T23:59:60Z",
              "2016-12-31T23:59:60", "20161231T235960Z", "2016-12-31T23:59:60,5Z"]:
        add("rfc:leap-misc", s)
    # year extremes
    for s in ["0000-01-01T00:00:00Z", "0000-01-01T00:00:00+00:01", "0000-01-01T00:00:00-23:59",
              "0000-02-29T00:00:00Z", "0001-01-01T00:00:00Z", "0001-01-01T00:00:00+01:00",
              "9999-12-31T23:59:59.999999999Z", "9999-12-31T23:59:59-23:59", "9999-12-31T23:59:59+23:59",
              "1677-09-21T00:12:43.145224192Z", "1677-09-21T00:12:43.145224191Z",
              "2262-04-11T23:47:16.854775807Z", "2262-04-11T23:47:16.854775808Z",
              "1969-12-31T23:59:59.999999999Z", "1969-12-31T23:59:59.000000001Z",
              "1960-01-01T00:00:00.5-00:30", "1900-01-01T00:00:00Z", "2038-01-19T03:14:07Z", "2038-01-19T03:14:08Z",
              "1582-10-10T00:00:00Z", "1582-10-15T00:00:00Z"]:
        add("rfc:extremes", s)
    # ISO 8601 extensions
    iso = ["20240229T235960Z", "20240229T235959Z", "20240229T235959.5Z", "20240229T235959,5Z", "20240229T235959+0530",
           "20240229T2359Z", "20240229T23Z", "20240229", "20240229T235959", "2024060", "2024060T120000Z",
           "2024-W09-4", "2024-W09-4T12:00:00Z", "2024W094", "2024W094T120000Z", "2020-W53-5", "2021-W53-1",
           "2026-W53-5", "2015-W53-7", "2024-W01-1", "2025-W01-1", "2024-W00-1", "2024-W09-8", "2024-W09",
           "2024-060", "2024-366", "2023-366", "2024-000", "2024-060T23:59:59Z", "2024-001T00:00:00+05:30",
           "2024-02-29T23:59", "2024-02-29T23:59Z", "2024-02-29T23", "2024-02-29T23Z", "2024-02-29T23:59+05:30",
           "2024-02", "2024", "2024-13", "2024-02-29", "2024-02-29T23:59:59,5Z", "2024-02-29T23:59:59,123456789Z",
           "2024-02-29T23:59:59,5+05:30", "2024-02-29T23:59.5Z", "2024-02-29T23,25Z", "2024-02-29T23:59,333Z",
           "2024-02-29T24:00:00Z", "2024-02-29T24:00Z", "2024-02-29T24Z", "2024-02-29T24:00:00.000Z",
           "2024-12-31T24:00:00Z", "2023-02-28T24:00:00+05:30", "2024-02-29T24:00:01Z", "2024-02-29T24:01:00Z",
           "2024-02-29T24:00:00.5Z", "2024-02-29T23:59:59+05", "2024-02-29T23:59:59-08", "2024-02-29T23:59:59+0530",
           "2024-02-29T23:59:59-0000", "2024-02-29T23:59:59-00", "20240229T235959+05:30", "2024-02-29T235959Z",
           "20240229T23:59:59Z", "2024-02-29T23:59:59", "2024-02-29T23:59:59.123456", "2024-02-29T00:00:00.0000000000001Z",
           "2024-02-29T23:59:59.9999999999Z", "2024-02-29T23:59:59.99999999999+05:30",
           "1969-12-31T23:59:59.9999999999Z"]
    for s in iso:
        add("iso:ext", s)
    # invalid set (hand-written)
    inv = ["2024-02-30T00:00:00Z", "2023-02-29T00:00:00Z", "2100-02-29T00:00:00Z", "1900-02-29T00:00:00Z",
           "2024-04-31T00:00:00Z", "2024-13-01T00:00:00Z", "2024-00-10T00:00:00Z", "2024-01-00T00:00:00Z",
           "2024-01-32T00:00:00Z", "2024-02-29T25:00:00Z", "2024-02-29T23:60:00Z", "2024-02-29T23:59:61Z",
           "2024-02-29T00:00:00+24:00", "2024-02-29T00:00:00-24:00", "2024-02-29T00:00:00+05:60",
           "2024-02-29T00:00:00+99:99", "2024-02-2923:59:59Z", "2024-02-29_23:59:59Z", "2024-02-29T23:59:59Zjunk",
           "2024-02-29T23:59:59Z ", " 2024-02-29T23:59:59Z", "2024-02-29T23:59:59Z\n", "2024-02-29T23:59:59.Z",
           "2024-02-29T23:59:59.+05:30", "2024-2-29T23:59:59Z", "2024-02-9T23:59:59Z", "2024-02-29T3:59:59Z",
           "24-02-29T23:59:59Z", "02024-02-29T23:59:59Z", "+2024-02-29T23:59:59Z", "-2024-02-29T23:59:59Z",
           "2024-02-29T23:59:59ZZ", "2024-02-29T23:59:59+05:30Z", "2024-02-29T23:59:59 +05:30",
           "2024-02-29T23:59:59+5:30", "2024-02-29T23:59:59+05:3", "2024-02-29T23:59:59+053", "2024-02-29T23:59:59UTC",
           "2024-02-29T23:59:59GMT", "2024-02-29T23:59:59+05:30:00", "2024-02-29TT23:59:59Z", "2024-02-29T23:59:59..5Z",
           "2024-02-29T23:59:59.5.5Z", "2024/02/29T23:59:59Z", "2024-02-29T23-59-59Z", "２０２４-02-29T23:59:59Z",
           "2024-02-29T23:59:59.١Z", "2024-02-29T23:59:59−05:30", "", "T", "Z", "2024-02-29T",
           "2024-02-29T23:59:59.5e3Z", "2024-02-29T23:59:5Z", "2024-02-29t23:59z", "2024-02-29 23:59",
           "2024-02-29 23:59Z", "2024-02-29T23:59:59.123,5Z", "2024-02-29T23:59:59.-5Z", "2024-02-29T-1:59:59Z",
           "0x7E8-02-29T23:59:59Z", "2024-02-29\tT23:59:59Z", "2024-02-29T23:59:59\x00Z", "Thu, 29 Feb 2024 23:59:59 GMT"]
    for s in inv:
        add("inv:hand", s)
    # deterministic mutations of valid bases
    rng = random.Random(SEED)
    alphabet = "0123456789:-T Z+.,xtz"
    bases = ["2024-02-29T23:59:59.123+05:30", "1970-01-01T00:00:00Z", "2016-12-31T23:59:60Z", "2000-02-29T12:00:00-08:00"]
    for i in range(1500):
        s = list(rng.choice(bases))
        op = rng.randrange(5)
        p = rng.randrange(len(s))
        if op == 0:
            del s[p]
        elif op == 1:
            s.insert(p, rng.choice(alphabet))
        elif op == 2:
            s[p] = rng.choice(alphabet)
        elif op == 3 and p + 1 < len(s):
            s[p], s[p + 1] = s[p + 1], s[p]
        else:
            s.insert(p, s[p])
        add("mut", "".join(s))
    seen, out = set(), []
    for src, s in S:
        if s in seen:
            continue
        seen.add(s)
        o = {"id": f"dt-{len(out):05d}", "src": src, "s": s}
        o.update(dt_ref.classify(s))
        out.append(o)
    return out


def main():
    for name, cases in (("csv", csv_cases()), ("dt", dt_inputs())):
        path = os.path.join(HERE, f"{name}.jsonl")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            for c in cases:
                f.write(json.dumps(c, ensure_ascii=False, separators=(",", ":")) + "\n")
        from collections import Counter
        cnt = Counter(c["cls"] for c in cases)
        print(f"{name}: {len(cases)} cases -> {path} ({os.path.getsize(path)/1e6:.1f} MB) {dict(sorted(cnt.items()))}")


if __name__ == "__main__":
    main()
