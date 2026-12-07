"""Run: harness/python/.venv/bin/python -I findings/repro/python_csv_stdlib.py"""
import io, sys, datetime as dt
import pandas as pd, duckdb, os, tempfile
print(sys.version.split()[0], 'pandas', pd.__version__, 'duckdb', duckdb.__version__)
def show(label, f, s):
    try: r = f(s)
    except Exception as e: r = f"{type(e).__name__}: {e}"[:200]
    print(f"{label:28s} {s!r:40s} -> {r}")
# CPython datetime.fromisoformat accepting malformed text
for s in ['2024-02-29T00:00:080Z', '2024-02-29T23:59:260Z', '2024-02-29T23:59:59\x00Z', '2024-02-29T12:00:00+05:60', '2024-02-29T12:00:00+05:99', '2024-02-29T12:00:00z']:
    show('datetime.fromisoformat', lambda s: dt.datetime.fromisoformat(s).isoformat(), s)
# pandas python engine: BOM inside a *quoted* first field is stripped
for eng in ('c', 'python'):
    for s in ['"﻿ab",x\n', '""\n']:
        show(f'pd.read_csv engine={eng}', lambda s: pd.read_csv(io.StringIO(s), header=None, dtype=str, keep_default_na=False, engine=eng).values.tolist(), s)
# duckdb read_csv: valid RFC 4180 doc with CR inside a quoted field, dialect fully pinned
for s in ['"a\rb",c\r\nd,e\r\n', '"a\rb",c\nd,e\n', '"a\r\nb",c\r\nd,e\r\n']:
    fd, p = tempfile.mkstemp(suffix='.csv', dir='.'); os.write(fd, s.encode()); os.close(fd)
    show('duckdb.read_csv(pinned)', lambda _: duckdb.sql(f"select * from read_csv('{p}', header=false, all_varchar=true, delim=',', quote='\"', escape='\"')").fetchall(), s)
    os.unlink(p)
