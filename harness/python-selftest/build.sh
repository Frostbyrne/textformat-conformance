#!/bin/sh
# Pinned: CPython 3.14.x stdlib (csv, datetime). No third-party packages.
set -eu
cd "$(dirname "$0")"
PY=$(command -v python3.14 || command -v python3)
V=$("$PY" -c 'import platform;print(platform.python_version())')
case "$V" in 3.14.*) ;; *) echo "need CPython 3.14.x, found $V" >&2; exit 1;; esac
printf '#!/bin/sh\nexec %s -I "$(dirname "$0")/harness.py"\n' "$PY" > run
chmod +x run
echo "python-selftest: built for CPython $V ($PY)"
