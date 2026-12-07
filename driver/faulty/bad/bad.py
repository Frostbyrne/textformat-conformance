"""Deliberately faulty harness used to self-test the driver's CRASH/TIMEOUT/ERROR handling."""
import json, os, sys, time
for line in sys.stdin:
    q = json.loads(line)
    if q["op"] == "info":
        out = {"impl": "faulty-selftest 0", "ops": ["csv", "dt"]}
    elif q["op"] == "csv":
        r = []
        for d in q["docs"]:
            if len(d) > 1_000_000: os._exit(3)          # CRASH
            if d == "\r\r": time.sleep(60)              # TIMEOUT
            r.append(7 if d == "," else [[d]])          # ERROR on ',' ; otherwise naive one-field parse
        out = {"r": r}
    else:
        r = []
        for s in q["s"]:
            if s == "2024-02-29T23:59:59Z": r.append({"epoch_ns": "1709251198000000000", "offset_s": 0})  # wrong instant
            elif s == "2024-02-30T00:00:00Z": r.append({"epoch_ns": "1709251200000000000", "offset_s": 0})  # Feb30 -> Mar 1
            else: r.append("err:nope")
        out = {"r": r}
    print(json.dumps(out), flush=True)
