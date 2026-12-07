#!/bin/sh
# Fetch third-party CSV test suites at pinned SHAs into corpus/vendor/ (data only; never executed).
# csv-spectrum  : license BSD-2-Clause (declared in its package.json; repo has no LICENSE file)
# csv-test-data : NO license declared (GitHub API license=null) -> fetched locally for testing only,
#                 not redistributed; corpus/vendor/ is .gitignored.
set -eu
cd "$(dirname "$0")"
mkdir -p vendor
fetch() { # name url sha
  if [ -f "vendor/$1/.pinned" ] && [ "$(cat vendor/$1/.pinned)" = "$3" ]; then return; fi
  rm -rf "vendor/$1"; git clone -q "$2" "vendor/$1"
  git -C "vendor/$1" checkout -q "$3"
  rm -rf "vendor/$1/.git"; echo "$3" > "vendor/$1/.pinned"
}
fetch csv-spectrum  https://github.com/max-mapper/csv-spectrum d30e80f8b99d2eecb3778f1d7b9ed1cb425502ec
fetch csv-test-data https://github.com/sineemore/csv-test-data e4c25ebd65902671bc53eedc67275c2328067dbe
