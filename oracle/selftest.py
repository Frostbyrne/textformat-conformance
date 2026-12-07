#!/usr/bin/env python3
"""Oracle self-checks: (1) dt_ref integer arithmetic vs Python datetime on random RFC 3339 inputs
(years 1..9999, no leap seconds); (2) csv_ref vs vendored csv-spectrum / csv-test-data expectations."""
import json, os, random, sys
from datetime import datetime, timezone, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dt_ref, csv_ref

def py_epoch_ns(dt):
    td = dt - datetime(1970, 1, 1, tzinfo=timezone.utc)
    return (td.days * 86400 + td.seconds) * 10**9 + td.microseconds * 1000

rng = random.Random(20261207)
bad = 0
for _ in range(20000):
    y = rng.randint(1, 9999); m = rng.randint(1, 12); d = rng.randint(1, dt_ref.mdays(y, m))
    hh, mi, ss = rng.randint(0, 23), rng.randint(0, 59), rng.randint(0, 59)
    us = rng.randint(0, 999999)
    oh, om = rng.randint(0, 23), rng.randint(0, 59); sg = rng.choice("+-")
    s = f"{y:04d}-{m:02d}-{d:02d}T{hh:02d}:{mi:02d}:{ss:02d}.{us:06d}{sg}{oh:02d}:{om:02d}"
    o = dt_ref.classify(s)
    off = timedelta(hours=oh, minutes=om) * (1 if sg == "+" else -1)
    ref = py_epoch_ns(datetime(y, m, d, hh, mi, ss, us, tzinfo=timezone(off)))
    if o["cls"] != "rfc3339-valid" or int(o["epoch_ns"]) != ref or o["offset_s"] != int(off.total_seconds()):
        bad += 1; print("DT MISMATCH", s, o, ref)
# week/ordinal cross-check
for _ in range(5000):
    y = rng.randint(1, 9998); z = dt_ref.days_from_civil(y, 1, 1) + rng.randint(0, 364)
    dd = datetime(1970, 1, 1) + timedelta(days=z)
    iy, iw, idw = dd.isocalendar()
    if 1 <= iy <= 9999:
        o = dt_ref.classify(f"{iy:04d}-W{iw:02d}-{idw}")
        if int(o["epoch_ns"]) != z * 86400 * 10**9: bad += 1; print("WEEK MISMATCH", iy, iw, idw)
    od = dd.timetuple().tm_yday
    o = dt_ref.classify(f"{dd.year:04d}-{od:03d}")
    if int(o["epoch_ns"]) != z * 86400 * 10**9: bad += 1; print("ORD MISMATCH", dd)
print("dt cross-check mismatches:", bad)

vend = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "corpus", "vendor")
cbad = 0; n = 0
KNOWN = {  # documented, reviewed disagreements with vendored expectations
    "spectrum/location_coordinates.csv":
        "contains DQUOTE inside a non-escaped field (37\ufffd36'37.8\"N) => RFC 4180-invalid (bare-quote); "
        "the vendored JSON expects lenient parsing AND its phone number (1234567890) does not match the CSV "
        "(2095257564). Classified invalid by the oracle.",
}
def check(name, doc, exp_records):
    global cbad, n
    n += 1
    if name in KNOWN:
        print("CSV known-disagreement", name, "->", csv_ref.classify(doc)["cls"], ":", KNOWN[name]); return
    o = csv_ref.classify(doc)
    if exp_records is None:
        ok = o["cls"] == "invalid"
    else:
        ok = o["cls"] == "valid" and (o["expected"] == exp_records or exp_records in o["alternatives"])
    note = "" if (exp_records is None or o["expected"] == exp_records) else " (matches an ALTERNATIVE: " + ",".join(o["tags"]) + ")"
    if not ok:
        cbad += 1; print("CSV DISAGREE", name, repr(doc[:80]), o, exp_records)
    elif note:
        print("CSV note", name, note)
sp = os.path.join(vend, "csv-spectrum")
if os.path.isdir(sp):
    for f in sorted(os.listdir(os.path.join(sp, "csvs"))):
        raw = open(os.path.join(sp, "csvs", f), "rb").read()
        try:
            doc = raw.decode("utf-8")
        except UnicodeDecodeError:
            print("CSV note spectrum/" + f + ": not UTF-8 (latin-1 bytes); vendored JSON has U+FFFD -> structural check only")
            o = csv_ref.classify(raw.decode("latin-1")); n_ok = o["cls"] == "valid"
            print("   latin-1 decode ->", o["cls"], [len(r) for r in (o["expected"] or [])])
            continue
        objs = json.load(open(os.path.join(sp, "json", f[:-4] + ".json"), encoding="utf-8"))
        if isinstance(objs, dict):
            objs = [objs]
        hdr = list(objs[0].keys()) if objs else []
        check("spectrum/" + f, doc, [hdr] + [[str(v) for v in ob.values()] for ob in objs])
td = os.path.join(vend, "csv-test-data")
if os.path.isdir(td):
    for f in sorted(os.listdir(os.path.join(td, "csv"))):
        doc = open(os.path.join(td, "csv", f), encoding="utf-8", newline="").read()
        jf = os.path.join(td, "json", f[:-4] + ".json")
        if f.startswith("bad-header-"):
            continue  # header-schema errors, not RFC 4180 syntax errors (see gen.py)
        if f.startswith("bad-"):
            check("csv-test-data/" + f, doc, None); continue
        exp = json.load(open(jf, encoding="utf-8"))
        if f.startswith("header-"):
            exp = [["foo", "bar", "baz"]] + [list(o.values()) for o in exp]
        check("csv-test-data/" + f, doc, exp)
print(f"csv vendored checks: {n}, disagreements: {cbad}")
sys.exit(1 if bad or cbad else 0)
