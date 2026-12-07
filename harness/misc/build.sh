#!/bin/sh
# misc harness: system interpreters/CLIs only -- nothing is installed or downloaded.
# Pinned = the exact versions verified below; build fails if the machine has different ones.
#   Ruby 3.4.10 (csv gem 3.3.5, date 3.4.1, time 0.4.1)   -> harness.rb
#   PHP 8.5.8 (ext/date, core str_getcsv/fgetcsv)          -> harness.php
#   SQLite CLI 3.53.4, GNU coreutils date 9.11             -> harness_cli.py (glue: system python3, stdlib)
# Not available on this machine (skipped, not installed): R (readr, data.table, utils::read.csv),
# Perl Text::CSV / Text::CSV_XS (perl 5.42.2 present but module missing).
set -eu
cd "$(dirname "$0")"
fail=0
chk() { # name actual expected
  case "$2" in "$3") echo "ok   $1 $2";; *) echo "FAIL $1: have '$2', pinned '$3'" >&2; fail=1;; esac; }
chk ruby "$(ruby -e 'print RUBY_VERSION')" 3.4.10
chk ruby-csv "$(ruby -rcsv -e 'print CSV::VERSION')" 3.3.5
chk ruby-date "$(ruby -rdate -e 'print Date::VERSION')" 3.4.1
chk ruby-time "$(ruby -rtime -e 'print Time::VERSION')" 0.4.1
chk php "$(php -r 'echo PHP_VERSION;')" 8.5.8
chk sqlite3 "$(sqlite3 --version | cut -d' ' -f1)" 3.53.4
chk gnu-date "$(date --version | head -1)" "date (GNU coreutils) 9.11"
chk python3 "$(python3 -c 'import sys;print(sys.version_info[0])')" 3
[ "$fail" = 0 ] || exit 1
cat > run <<'EOS'
#!/bin/sh
# usage: ./run IMPL   (see impls.json)
D="$(cd "$(dirname "$0")" && pwd)"
case "$1" in
  ruby-*) TZ='<LCL>-13:17:43' LC_ALL=C.UTF-8 exec ruby -E UTF-8:UTF-8 "$D/harness.rb" "$@";;
  php-*)  exec php -n -d date.timezone=UTC -d error_reporting=0 -d display_errors=stderr "$D/harness.php" "$@";;
  *)      exec python3 -I "$D/harness_cli.py" "$@";;
esac
EOS
chmod +x run
echo "misc: built"
