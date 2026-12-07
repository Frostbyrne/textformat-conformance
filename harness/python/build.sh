#!/bin/sh
# Python harness: pinned venv (requirements.txt, exact versions, wheels only) on CPython 3.14.x.
# Creates ./.venv (~420 MB) and ./run.  Single-threaded: POLARS_MAX_THREADS/OMP/etc = 1.
set -eu
cd "$(dirname "$0")"
PY=$(command -v python3.14 || command -v python3)
V=$("$PY" -c 'import platform;print(platform.python_version())')
case "$V" in 3.14.*) ;; *) echo "need CPython 3.14.x, found $V" >&2; exit 1;; esac
if [ ! -x .venv/bin/python ]; then nice -n 19 "$PY" -m venv .venv; fi
nice -n 19 .venv/bin/pip install -q --disable-pip-version-check --only-binary=:all: -r requirements.txt
cat > run <<'EOS'
#!/bin/sh
# usage: ./run IMPL   (see impls.json)
D="$(cd "$(dirname "$0")" && pwd)"
export POLARS_MAX_THREADS=1 RAYON_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
exec "$D/.venv/bin/python" -I "$D/harness.py" "$@"
EOS
chmod +x run
.venv/bin/python -I -c 'import pandas, numpy, polars, duckdb, clevercsv, dateutil, pendulum, ciso8601, iso8601, arrow'
echo "python: built for CPython $V with $(.venv/bin/pip freeze --disable-pip-version-check | tr '\n' ' ')"
