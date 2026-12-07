# Reproducers (public APIs only; pinned versions as in harness/*/build.sh)

| file | library | command (from repo root) |
|---|---|---|
| dotnet/ (Repro.csproj, Program.cs) | Sylvan.Data.Csv 1.4.4; DateTimeOffset.Parse / XmlConvert (.NET 10.0.9) | `cd findings/repro/dotnet && dotnet run -c Release` |
| python_csv_stdlib.py | CPython 3.14 fromisoformat; pandas 3.1.2; duckdb 2.0.1 | `harness/python/.venv/bin/python -I findings/repro/python_csv_stdlib.py` |
| python_dt.py | arrow, numpy, iso8601, dateutil, pendulum | `harness/python/.venv/bin/python -I findings/repro/python_dt.py` |
| rust-time-frac/ | time 0.3.55 | `cd findings/repro/rust-time-frac && cargo run --release` |
| java/UnivocityNul.java | univocity-parsers 2.9.1 | `java -cp univocity-parsers-2.9.1.jar findings/repro/java/UnivocityNul.java` |
| fast-csv-bom.js | @fast-csv/parse 5.0.8 | `cd harness/js && NODE_PATH=$PWD/node_modules node ../../findings/repro/fast-csv-bom.js` |
| date-fns-parseISO.mjs | date-fns 4.4.0 (Temporal polyfill as the reference) | `cd harness/js && TZ=UTC node ../../findings/repro/date-fns-parseISO.mjs` |
| v8-date-parse.js | V8 (Node 22.23.4) | `node findings/repro/v8-date-parse.js` |
| ruby_time.rb | Ruby 3.4.10, time 0.4.1 | `ruby findings/repro/ruby_time.rb` |
