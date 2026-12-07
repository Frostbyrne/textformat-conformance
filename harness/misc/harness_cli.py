"""Harness for command-line tools (system python3 stdlib used only as glue; the parser is the CLI).

usage: python3 -I harness_cli.py IMPL

  sqlite3-import  sqlite3 CLI (`sqlite3 -batch :memory:`), `.mode csv` + `.import FILE t` with otherwise
                  default settings (RFC 4180 quoting, "," / "\\n" with \\r\\n also accepted).
                  Header neutralisation: .import uses row 1 as column names only when the table does not
                  exist, so the harness first runs CREATE TABLE t(c1 TEXT, ..., cN TEXT) and every row is
                  data.  N = 1 + max commas on any physical line; if sqlite reports "extras ignored" the doc
                  is re-imported with N = min(2000, 1 + all commas).  Short rows are NULL-filled by sqlite
                  ("filling the rest with NULL" warning); a field value is never NULL (empty field -> ''),
                  so trailing NULL columns are dropped to recover the record's field count.  More than
                  2000 fields (SQLITE_MAX_COLUMN) -> err.  Other stderr diagnostics (e.g. 'unterminated
                  "-quoted field') do NOT stop the import and exit status stays 0; the rows sqlite
                  stored are reported (it accepted the document).  Docs go through a private temp file.
  gnu-date        GNU coreutils `date -d STR +%s%N` with TZ=UTC0, LC_ALL=C, one process per input.
                  date converts to an instant and does NOT retain the input's offset: offset_s is always
                  null (a harness/tool limitation, not a parse result -- judge offsets accordingly).
                  Offset-less input is interpreted in TZ=UTC0, i.e. "as if UTC".  %s%N = floor-seconds and
                  0..999999999 ns, combined exactly.  frac_digits_kept = min(input digits, 9).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

IMPL = sys.argv[1] if len(sys.argv) > 1 else ""
SQLITE = shutil.which("sqlite3")
DATE = shutil.which("date")
TMPDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".tmp")
_FRAC = re.compile(r"[.,]([0-9]+)")
MAXCOL = 2000


def ename(m):
    return ("err:" + m).replace("\n", " ")[:300]


def version(argv):
    return subprocess.run(argv, capture_output=True, text=True).stdout.splitlines()[0].strip()


def sqlite_import(path, ncol):
    cols = ",".join(f"c{i} TEXT" for i in range(1, ncol + 1))
    p = subprocess.run(
        [SQLITE, "-batch", ":memory:", f"CREATE TABLE t({cols});", ".mode csv", f".import '{path}' t",
         ".mode json", "SELECT * FROM t ORDER BY rowid;"],
        capture_output=True, timeout=600)
    return p


def csv_one(doc):
    os.makedirs(TMPDIR, exist_ok=True)
    fd, path = tempfile.mkstemp(dir=TMPDIR, suffix=".csv")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(doc.encode("utf-8", "surrogatepass"))
        ncol = 1 + max((ln.count(",") for ln in re.split(r"\r\n|\r|\n", doc)), default=0)
        ncol = min(ncol, MAXCOL)
        while True:
            p = sqlite_import(path, ncol)
            err = p.stderr.decode("utf-8", "replace")
            if "extras ignored" in err:
                big = min(MAXCOL, 1 + doc.count(","))
                if ncol < big:
                    ncol = big
                    continue
                return ename(f"more than {MAXCOL} fields in a record (SQLITE_MAX_COLUMN); sqlite: "
                             + next(l for l in err.splitlines() if "extras ignored" in l).replace(path, "FILE"))
            break
        if p.returncode != 0:
            return ename(f"sqlite3 exit {p.returncode}: " + err.replace(path, "FILE"))
        out = p.stdout.decode("utf-8", "surrogateescape").strip()
        rows = json.loads(out) if out else []
        res = []
        for row in rows:
            vals = list(row.values())
            while vals and vals[-1] is None:
                vals.pop()
            if any(v is None for v in vals):
                return ename("interior NULL (unexpected)")
            res.append([v if isinstance(v, str) else str(v) for v in vals])
        return res
    except Exception as e:  # noqa: BLE001
        return ename(f"{type(e).__name__}: {e}")
    finally:
        os.unlink(path)


DATE_ENV = dict(os.environ, TZ="UTC0", LC_ALL="C")


def dt_one(s):
    if "\0" in s:
        return ename("NUL in input cannot be passed via argv")
    try:
        p = subprocess.run([DATE, "-d", s, "+%s %N"], capture_output=True, env=DATE_ENV, timeout=10)
    except Exception as e:  # noqa: BLE001
        return ename(f"{type(e).__name__}: {e}")
    if p.returncode != 0:
        return ename(p.stderr.decode("utf-8", "replace").strip())
    sec, ns = p.stdout.decode().split()
    m = _FRAC.findall(s)
    return {"epoch_ns": str(int(sec) * 10**9 + int(ns)), "offset_s": None,
            "frac_digits_kept": min(len(m[-1]) if m else 0, 9)}


def main():
    sys.stdin.reconfigure(encoding="utf-8", errors="surrogatepass")
    if IMPL == "sqlite3-import":
        info = {"impl": f"sqlite3-import (sqlite3 CLI {version([SQLITE, '--version']).split()[0]})", "ops": ["csv"]}
    elif IMPL == "gnu-date":
        info = {"impl": f"gnu-date ({version([DATE, '--version'])})", "ops": ["dt"]}
    else:
        sys.exit(f"unknown impl {IMPL}")
    for line in sys.stdin:
        req = json.loads(line)
        op = req.get("op")
        if op == "info":
            out = info
        elif op == "csv":
            out = {"r": [csv_one(d) for d in req["docs"]]}
        elif op == "dt":
            out = {"r": [dt_one(s) for s in req["s"]]}
        else:
            out = {"error": "unknown op"}
        sys.stdout.write(json.dumps(out) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
