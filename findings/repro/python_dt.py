"""Run: harness/python/.venv/bin/python -I findings/repro/python_dt.py  (pinned versions in harness/python/requirements.txt)"""
import datetime as dt, sys
def show(label, f, s):
    try: r = f(s)
    except Exception as e: r = f"{type(e).__name__}: {e}"
    print(f"{label:22s} {s!r:42s} -> {r}")
import arrow, numpy as np, iso8601, dateutil.parser, pendulum
print(sys.version.split()[0], 'arrow', arrow.__version__, 'numpy', np.__version__, 'iso8601', iso8601.__version__ if hasattr(iso8601,'__version__') else '', 'pendulum', pendulum.__version__)
# arrow: rounds sub-microsecond digits half-up, carrying into the next second/year
for s in ['2024-12-31T23:59:59.9999996Z', '2024-12-31T23:59:59.9999995Z', '2024-02-29T12:00:00.1234567Z']:
    show('arrow.get', lambda s: arrow.get(s).isoformat(), s)
    show('  fromisoformat(ref)', lambda s: dt.datetime.fromisoformat(s).isoformat(), s)
# numpy: >9 fraction digits picks ps/fs/as unit and wraps int64 silently
for s in ['2024-02-29T12:00:00.123456789', '2024-02-29T12:00:00.1234567890', '2024-02-29T12:00:00.1234567890123', '2024-02-29T12:00:00.123456789012345678']:
    show('np.datetime64', lambda s: f"{np.datetime64(s)!s} [{np.datetime64(s).dtype}]", s)
# iso8601: reduced-precision time with fractional minute
for s in ['2024-02-29T23:59.5Z', '2024-02-29T23:59,5Z']:
    show('iso8601.parse_date', lambda s: iso8601.parse_date(s).isoformat(), s)
# dateutil isoparse / pendulum: impossible ISO week dates
for s in ['2021-W53-1', '2021W531']:
    show('dateutil isoparse', lambda s: dateutil.parser.isoparse(s).isoformat(), s)
for s in ['2024-W00-1', '2021-W53-1']:
    show('pendulum.parse', lambda s: pendulum.parse(s).isoformat(), s)
    show('  fromisocalendar(ref)', lambda s: dt.date.fromisocalendar(int(s[:4]), int(s[6:8]), int(s[9])).isoformat(), s)
