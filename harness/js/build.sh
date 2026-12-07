#!/bin/sh
# JS harness: Node 22.x, exact dependency tree from package-lock.json (npm ci, no install scripts).
# Pinned: papaparse 5.7.1, csv-parse 7.0.3, d3-dsv 3.0.2, fast-csv 5.0.8 (@fast-csv/parse 5.0.8),
# @js-temporal/polyfill 0.5.1, luxon 3.7.2, date-fns 4.4.0, dayjs 1.11.23, moment 2.31.0.
# Creates ./node_modules (~47 MB) and ./run.
set -eu
cd "$(dirname "$0")"
V=$(node -p 'process.versions.node')
case "$V" in 22.*) ;; *) echo "need Node 22.x, found $V" >&2; exit 1;; esac
nice -n 19 npm ci --ignore-scripts --no-audit --no-fund --loglevel=error
cat > run <<'EOS'
#!/bin/sh
# usage: ./run IMPL   (see impls.json; harness.mjs header documents each impl)
D="$(cd "$(dirname "$0")" && pwd)"
export TZ=UTC LC_ALL=C UV_THREADPOOL_SIZE=1
exec node --max-semi-space-size=16 --single-threaded-gc "$D/harness.mjs" "$@"
EOS
chmod +x run
echo '{"op":"info"}' | ./run date-parse
echo "js: built for Node $V with $(node -p 'Object.entries(require("./package.json").dependencies).map(([k,v])=>k+"=="+v).join(" ")')"
