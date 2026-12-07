#!/usr/bin/env python3
"""Conformance driver: runs every harness/*/impls.json implementation over corpus/{csv,dt}.jsonl,
classifies each outcome against the oracle verdict stored in the corpus, and writes
results/<impl>.jsonl (capped findings), results/<impl>.summary.json and results/SUMMARY.md.

Run under 'nice -n 19' (children inherit niceness); single-threaded, one impl process at a time.

Categories (severity in brackets; 'serious' items are the ones worth reporting upstream)
  CSV_MISPARSE        [serious] valid doc, accepted, records differ from expected and from every
                                documented alternative reading
  CSV_REJECT_VALID    [serious] valid doc rejected, and rejection is not a documented alternative
  CSV_ACCEPT_INVALID  [info]    invalid doc accepted (lenient)
  CSV_AMBIGUOUS_DIFF  [info]    result differs from strict reading but equals a documented alternative
  DT_WRONG_INSTANT    [serious] accepted a valid input, wrong epoch_ns or wrong explicit offset
  DT_REJECT_RFC3339   [serious | minor] rejected an RFC 3339-valid input; minor when the input uses an
                                optional/edge form (space-sep, leap-second, frac>9, year-0000)
  DT_ACCEPT_INVALID   [serious | info] accepted invalid input; serious for impossible dates/times
                                (Feb 30, month 13, hour 25, minute 60, second 61 ...): there is no
                                correct instant, so acceptance means silent normalisation
  DT_PRECISION_LOSS   [info | serious] fraction truncated/rounded to fewer digits; serious only when
                                rounding moves the instant into a different second
  DT_LEAP_POLICY      [info]    leap second mapped to a documented alternative (clamp to :59 ...)
  DT_OFFSET_POLICY    [info]    naive input reported with offset 0, or '-00:00' reported as null
  ERROR               [serious] protocol violation (malformed response, wrong arity, bad types)
  CRASH               [serious] process died on this input
  TIMEOUT             [serious] no response within the time limit for this input
"""
import argparse
import json
import os
import select
import subprocess
import sys
import time
from collections import Counter, defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
NS = 10**9
CAP_PER_CAT = 400          # finding lines kept per category per impl in results/<impl>.jsonl
TRUNC = 400                # max chars of any input/output echoed into results
MINOR_REJECT_TAGS = {"space-sep", "leap-second", "frac>9", "year-0000"}


def trunc(x):
    s = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)
    return s if len(s) <= TRUNC else s[:TRUNC] + f"...<{len(s)} chars>"


class Dead(Exception):
    pass


class Impl:
    def __init__(self, name, argv, cwd, stderr_path):
        self.name, self.argv, self.cwd = name, argv, cwd
        self.stderr_path = stderr_path
        self.p = None

    def start(self):
        self.stop()
        self.err = open(self.stderr_path, "ab")
        self.p = subprocess.Popen(self.argv, cwd=self.cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=self.err)
        self.buf = b""

    def stop(self):
        if self.p is not None:
            try:
                self.p.stdin.close()
            except Exception:
                pass
            try:
                self.p.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.p.kill()  # only the PID we started
                self.p.wait()
            self.err.close()
            self.p = None

    def call(self, req, timeout):
        if self.p is None or self.p.poll() is not None:
            self.start()
        data = (json.dumps(req, ensure_ascii=False) + "\n").encode("utf-8", "surrogatepass")
        try:
            self.p.stdin.write(data)
            self.p.stdin.flush()
        except (BrokenPipeError, OSError):
            raise Dead("crash")
        fd = self.p.stdout.fileno()
        deadline = time.monotonic() + timeout
        while b"\n" not in self.buf:
            left = deadline - time.monotonic()
            if left <= 0:
                self.p.kill()
                self.p.wait()
                self.p = None
                raise Dead("timeout")
            r, _, _ = select.select([fd], [], [], left)
            if r:
                chunk = os.read(fd, 1 << 20)
                if not chunk:
                    self.p.wait()
                    self.p = None
                    raise Dead("crash")
                self.buf += chunk
        line, self.buf = self.buf.split(b"\n", 1)
        return json.loads(line.decode("utf-8", "surrogatepass"))


# ------------------------------------------------------------------ judging
def canon(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def judge_csv(c, r):
    """Return (category, severity, sub) or None for a pass."""
    is_err = isinstance(r, str)
    if is_err and not r.startswith("err:"):
        return ("ERROR", "serious", "non-err string")
    if not is_err and not (isinstance(r, list) and all(isinstance(rec, list) and all(isinstance(f, str) for f in rec)
                                                         for rec in r)):
        return ("ERROR", "serious", "bad result type")
    alts = {canon(a) for a in c["alternatives"]}
    got = '"err"' if is_err else canon(r)
    sub = ",".join(c["tags"])
    if c["cls"] == "valid":
        if got == canon(c["expected"]):
            return None
        if got in alts:
            return ("CSV_AMBIGUOUS_DIFF", "info", sub)
        return ("CSV_REJECT_VALID", "serious", sub) if is_err else ("CSV_MISPARSE", "serious", sub)
    if is_err:
        return None
    if got in alts:
        return ("CSV_AMBIGUOUS_DIFF", "info", sub)
    return ("CSV_ACCEPT_INVALID", "info", c["reason"])


def judge_dt(c, r):
    """Return list of (category, severity, sub)."""
    if isinstance(r, str):
        if not r.startswith("err:"):
            return [("ERROR", "serious", "non-err string")]
        if c["cls"] == "rfc3339-valid":
            minor = MINOR_REJECT_TAGS & set(c["tags"])
            return [("DT_REJECT_RFC3339", "minor" if minor else "serious", ",".join(sorted(minor)) or "core")]
        return []
    try:
        ep = int(r["epoch_ns"])
        off = r.get("offset_s")
        assert off is None or isinstance(off, int)
    except Exception:
        return [("ERROR", "serious", "bad dt result")]
    if c["cls"] == "invalid":
        return [("DT_ACCEPT_INVALID", "serious" if c["serious_if_accepted"] else "info", ",".join(c["reasons"]))]
    out = []
    exp, eoff, tags = int(c["epoch_ns"]), c["offset_s"], set(c["tags"])
    if off != eoff:
        if eoff is None and off == 0:
            out.append(("DT_OFFSET_POLICY", "info", "naive-reported-as-utc"))
        elif "unknown-offset" in tags and off is None:
            out.append(("DT_OFFSET_POLICY", "info", "minus-zero-reported-as-null"))
        else:
            out.append(("DT_WRONG_INSTANT", "serious", "offset"))
    if ep != exp:
        if "leap-second" in tags and str(ep) in c.get("leap_alternatives", []):
            out.append(("DT_LEAP_POLICY", "info", "real" if "leap-real" in tags else "nonreal"))
        else:
            cands = set()
            for k in range(9):
                q = 10 ** (9 - k)
                cands.add(exp - exp % q)                 # truncation (floor) to k digits
                cands.add(((exp + q // 2) // q) * q)     # rounding to k digits
            if ep in cands:
                sev = "serious" if ep // NS != exp // NS else "info"
                out.append(("DT_PRECISION_LOSS", sev, "rounds-into-other-second" if sev == "serious" else "sub-second"))
            else:
                out.append(("DT_WRONG_INSTANT", "serious", "epoch"))
    return out


# ------------------------------------------------------------------ running
def batches(cases, key, max_items, max_bytes):
    cur, size = [], 0
    for c in cases:
        n = len(c[key])
        if cur and (len(cur) >= max_items or size + n > max_bytes):
            yield cur
            cur, size = [], 0
        cur.append(c)
        size += n
    if cur:
        yield cur


def run_op(impl, op, cases, key, field, max_items, max_bytes, base_timeout):
    """Yield (case, result) with result = value | ('CRASH'|'TIMEOUT'|'ERROR', msg)."""
    for b in batches(cases, key, max_items, max_bytes):
        tmo = base_timeout + sum(len(c[key]) for c in b) / 2e5  # +1 s per 200 kB
        try:
            resp = impl.call({"op": op, field: [c[key] for c in b]}, tmo)
            res = resp.get("r")
            if not isinstance(res, list) or len(res) != len(b):
                raise ValueError(f"bad response shape: {trunc(resp)}")
            yield from zip(b, res)
            continue
        except Dead:
            pass
        except Exception as e:  # malformed JSON / shape: isolate per item
            if len(b) == 1:
                yield b[0], ("ERROR", str(e))
                continue
        # isolate the failing item(s) one by one
        for c in b:
            try:
                resp = impl.call({"op": op, field: [c[key]]}, base_timeout + len(c[key]) / 2e5)
                res = resp.get("r")
                if not isinstance(res, list) or len(res) != 1:
                    yield c, ("ERROR", f"bad response shape: {trunc(resp)}")
                else:
                    yield c, res[0]
            except Dead as d:
                yield c, ("CRASH" if str(d) == "crash" else "TIMEOUT", str(d))
            except Exception as e:
                yield c, ("ERROR", str(e))


def load(path, limit=None):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            out.append(json.loads(line))
            if limit and len(out) >= limit:
                break
    return out


def run_impl(name, argv, cwd, corpora, outdir, timeout):
    impl = Impl(name, argv, cwd, os.path.join(outdir, f"{name}.stderr.log"))
    summary = {"impl": name, "argv": argv, "dir": os.path.relpath(cwd, ROOT)}
    try:
        info = impl.call({"op": "info"}, 30)
    except Exception as e:
        summary["fatal"] = f"info failed: {e}"
        return summary
    summary["version"] = info.get("impl")
    ops = info.get("ops", [])
    counts = Counter()        # (cat, sev) -> n
    by_tag = defaultdict(Counter)  # cat -> tag -> n
    by_sub = defaultdict(Counter)
    tested = Counter()
    kept = Counter()
    t0 = time.time()
    with open(os.path.join(outdir, f"{name}.jsonl"), "w", encoding="utf-8") as fo:
        def emit(c, kind, cat, sev, sub, got):
            counts[(cat, sev)] += 1
            by_sub[cat][sub] += 1
            for t in c.get("tags", []) or ["-"]:
                by_tag[cat][t] += 1
            if kept[cat] < CAP_PER_CAT:
                kept[cat] += 1
                rec = {"id": c["id"], "cat": cat, "sev": sev, "sub": sub, "src": c["src"], "tags": c.get("tags", []),
                       "input": trunc(c["doc"] if kind == "csv" else c["s"]), "got": trunc(got)}
                if kind == "csv":
                    rec["expected"] = trunc(c["expected"]) if c["cls"] == "valid" else f"invalid:{c['reason']}"
                else:
                    rec["expected"] = ({"epoch_ns": c["epoch_ns"], "offset_s": c["offset_s"]} if c["cls"] != "invalid"
                                       else f"invalid:{','.join(c['reasons'])}")
                fo.write(json.dumps(rec, ensure_ascii=False) + "\n")

        for kind, cases in corpora.items():
            if kind not in ops:
                summary.setdefault("skipped_ops", []).append(kind)
                continue
            if kind == "csv":
                stream = run_op(impl, "csv", cases, "doc", "docs", 200, 4 << 20, timeout)
            else:
                stream = run_op(impl, "dt", cases, "s", "s", 1000, 1 << 20, timeout)
            for c, r in stream:
                tested[kind] += 1
                if isinstance(r, tuple):
                    emit(c, kind, r[0], "serious", r[0].lower(), r[1])
                    continue
                if kind == "csv":
                    v = judge_csv(c, r)
                    vs = [v] if v else []
                else:
                    vs = judge_dt(c, r)
                if not vs:
                    counts[(f"{kind.upper()}_OK", "-")] += 1
                for cat, sev, sub in vs:
                    emit(c, kind, cat, sev, sub, r)
    impl.stop()
    summary["seconds"] = round(time.time() - t0, 1)
    summary["tested"] = dict(tested)
    summary["counts"] = {f"{c}|{s}": n for (c, s), n in sorted(counts.items())}
    summary["by_sub"] = {c: dict(v.most_common(15)) for c, v in sorted(by_sub.items())}
    summary["by_tag"] = {c: dict(v.most_common(15)) for c, v in sorted(by_tag.items())}
    summary["findings_file_cap_per_category"] = CAP_PER_CAT
    return summary


def write_summary_md(summaries, outdir):
    cats = ["CSV_OK", "CSV_MISPARSE", "CSV_REJECT_VALID", "CSV_ACCEPT_INVALID", "CSV_AMBIGUOUS_DIFF",
            "DT_OK", "DT_WRONG_INSTANT", "DT_REJECT_RFC3339", "DT_ACCEPT_INVALID", "DT_PRECISION_LOSS",
            "DT_LEAP_POLICY", "DT_OFFSET_POLICY", "ERROR", "CRASH", "TIMEOUT"]
    L = ["# textformat-conformance results", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M:%S')}. Cells: total (serious/minor/info split where relevant).",
         "", "| impl | version | " + " | ".join(cats) + " |", "|" + "---|" * (len(cats) + 2)]
    for s in summaries:
        cnt = Counter()
        sev = defaultdict(Counter)
        for k, n in s.get("counts", {}).items():
            c, v = k.split("|")
            cnt[c] += n
            sev[c][v] += n
        cells = []
        for c in cats:
            if not cnt[c]:
                cells.append("0")
            elif set(sev[c]) - {"-"} and len(sev[c]) > 1:
                cells.append(f"{cnt[c]} (" + "/".join(f"{v[0]}{n}" for v, n in sorted(sev[c].items())) + ")")
            else:
                cells.append(str(cnt[c]))
        L.append(f"| {s['impl']} | {s.get('version') or s.get('fatal')} | " + " | ".join(cells) + " |")
    L += ["", "Severity letters: s=serious, m=minor, i=info.", ""]
    for s in summaries:
        L += [f"## {s['impl']}", "", f"- version: {s.get('version')}", f"- tested: {s.get('tested')}",
              f"- runtime: {s.get('seconds')} s", ""]
        for c, subs in s.get("by_sub", {}).items():
            L.append(f"- **{c}** by sub-reason: " + ", ".join(f"`{k}` {v}" for k, v in subs.items()))
        L.append("")
        path = os.path.join(outdir, f"{s['impl']}.jsonl")
        if os.path.exists(path):
            shown = Counter()
            ex = []
            for line in open(path, encoding="utf-8"):
                f = json.loads(line)
                if f["sev"] in ("serious", "minor") and shown[f["cat"]] < 4:
                    shown[f["cat"]] += 1
                    ex.append(f"  - `{f['cat']}` [{f['sev']}] {f['id']} input={json.dumps(f['input'], ensure_ascii=False)[:120]}"
                              f" got={json.dumps(f['got'], ensure_ascii=False)[:120]}"
                              f" expected={json.dumps(f['expected'], ensure_ascii=False)[:120]}")
            if ex:
                L += ["Examples (serious/minor):", ""] + ex + [""]
    with open(os.path.join(outdir, "SUMMARY.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--impl", action="append", help="only these impl names")
    ap.add_argument("--harness", action="append", help="only these harness dirs")
    ap.add_argument("--only", choices=["csv", "dt"])
    ap.add_argument("--limit", type=int, help="first N cases per corpus (smoke test)")
    ap.add_argument("--timeout", type=float, default=30.0, help="base per-request timeout (s)")
    ap.add_argument("--out", default=os.path.join(ROOT, "results"))
    ap.add_argument("--harness-root", default=os.path.join(ROOT, "harness"),
                    help="directory containing <dir>/impls.json (driver/faulty is the driver self-test)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    corpora = {}
    for kind in ("csv", "dt"):
        if a.only and a.only != kind:
            continue
        p = os.path.join(ROOT, "corpus", f"{kind}.jsonl")
        if not os.path.exists(p):
            sys.exit(f"missing {p}: run corpus/gen.py")
        corpora[kind] = load(p, a.limit)
    summaries = []
    hdir = os.path.abspath(a.harness_root)
    for d in sorted(os.listdir(hdir)):
        if a.harness and d not in a.harness:
            continue
        ij = os.path.join(hdir, d, "impls.json")
        if not os.path.exists(ij):
            continue
        for name, argv in json.load(open(ij)).items():
            if a.impl and name not in a.impl:
                continue
            cwd = os.path.join(hdir, d)
            argv = [os.path.join(cwd, argv[0]) if not os.path.isabs(argv[0]) else argv[0]] + argv[1:]
            print(f"== {name} ({d})", flush=True)
            s = run_impl(name, argv, cwd, corpora, a.out, a.timeout)
            json.dump(s, open(os.path.join(a.out, f"{name}.summary.json"), "w"), indent=1, ensure_ascii=False)
            print(json.dumps({k: s.get(k) for k in ("version", "tested", "counts", "seconds", "fatal")}, ensure_ascii=False),
                  flush=True)
            summaries.append(s)
    # merge with previous summaries of impls not run this time
    names = {s["impl"] for s in summaries}
    for f in sorted(os.listdir(a.out)):
        if f.endswith(".summary.json") and f[:-13] not in names:
            summaries.append(json.load(open(os.path.join(a.out, f))))
    summaries.sort(key=lambda s: s["impl"])
    write_summary_md(summaries, a.out)
    print(f"wrote {os.path.join(a.out, 'SUMMARY.md')}")


if __name__ == "__main__":
    main()
