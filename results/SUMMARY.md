# textformat-conformance: cross-implementation summary

Full run on 2026-12-07 with `driver/run.py`: 2 driver processes, nice 19, about 5 min wall time in total.
- **Coverage:** 72 implementations from 6 harnesses: python-selftest, python, js, go-rust, jvm-dotnet, misc.
- **Corpus:** `corpus/csv.jsonl` (2820 docs) and `corpus/dt.jsonl` (10024 inputs).
- **Robustness:** 0 ERROR, 0 CRASH, 0 TIMEOUT.
- **Classification:** documented choices vs candidate bugs are in `findings/CLASSIFICATION.md`; per-library reports and reproducers are in `findings/`.

## Candidate bugs (confirmed with public-API reproducers; checked against the oracle and an independent implementation)

| library | finding | status |
|---|---|---|
| Sylvan.Data.Csv 1.4.4 | phantom empty record after a quoted bare CR when the CRLF falls on a 32-char boundary | NEW |
| duckdb 2.0.1 read_csv | CR inside a quoted field makes new-line auto-detection pick `\r`; valid docs rejected even with the dialect pinned | NEW |
| .NET 10 DateTimeOffset.Parse / XmlConvert | 8+ fraction digits rounded into the next second, day or year; `9999-12-31T23:59:59.99999999Z` rejected | NEW (may be by-design) |
| time 0.3.55 (Rust) Iso8601 | fractional minutes and hours truncated via f64 (1 ns low) | NEW, minor |
| univocity-parsers 2.9.1 | NUL dropped from the last quoted value at EOF | NEW (unmaintained) |
| @fast-csv/parse 5.0.8 | U+FEFF stripped from the last record when there is no final newline | NEW, minor |
| pandas 3.1.2 (python engine) | BOM inside a quoted first field stripped; `""` record → EmptyDataError | NEW, minor |
| date-fns 4.4.0 parseISO | float ms: rounds into the next second, pre-1970 off by +1 ms; week 53 in 52-week years | KNOWN (#3194, #3029, PR #4223) |
| numpy 2.5.5 datetime64 | more than 9 fraction digits picks ps/fs/as → silent int64 wrap | KNOWN (#31926 umbrella) |
| V8 Date.parse | Feb 30 / Apr 31 / 1900-02-29 rolled over | KNOWN (TC39 interchange proposal; Mozilla bug 1872333) |
| CPython 3.14 fromisoformat | `:080`, `\x00Z`, `+05:60` accepted | KNOWN (#155175 open; #158501 and #126883 fixed on main) |
| pyiso8601 2.1.0 | `T23:59.5Z` → 23:00:59.5 | KNOWN (PR #45) |
| dateutil 4.0.0 / pendulum 3.3.0 | impossible ISO week dates accepted | KNOWN (#1236 / PR #1018) |
| Ruby 3.4 Time | `Time.new("…02-30…Z")` self-inconsistent; `Time.iso8601` minute 95 | KNOWN (#22375) / fixed in time 0.5.0 |

## Per-implementation matrix

Counts are from `results/<impl>.summary.json`. "serious" includes harness artefacts; see the CLASSIFICATION section "Harness artefacts".

| impl | tested | OK | serious | minor | info | serious breakdown |
|---|---|---|---|---|---|---|
| arrow-get | dt 10024 | 4822 | 2259 | 2333 | 610 | DT_REJECT_RFC3339 1874, DT_PRECISION_LOSS 384, DT_ACCEPT_INVALID 1 |
| ciso8601-datetime | dt 10024 | 6975 | 0 | 1416 | 1633 |  |
| ciso8601-rfc3339 | dt 10024 | 6983 | 0 | 1416 | 1625 |  |
| clevercsv | csv 2820 | 2107 | 72 | 0 | 641 | CSV_MISPARSE 61, CSV_REJECT_VALID 11 |
| dateutil-isoparse | dt 10024 | 6964 | 1 | 1416 | 1643 | DT_ACCEPT_INVALID 1 |
| dotnet-csvhelper-autodetect | csv 2820 | 2284 | 0 | 0 | 536 |  |
| dotnet-csvhelper | csv 2820 | 2284 | 0 | 0 | 536 |  |
| dotnet-dto-parse | dt 10024 | 5807 | 1357 | 2285 | 575 | DT_REJECT_RFC3339 937, DT_PRECISION_LOSS 420 |
| dotnet-dto-parseexact-iso | dt 10024 | 2719 | 2593 | 4702 | 10 | DT_REJECT_RFC3339 2593 |
| dotnet-dto-parseexact-o | dt 10024 | 1446 | 3876 | 4702 | 0 | DT_REJECT_RFC3339 3876 |
| dotnet-stj | dt 10024 | 3018 | 2356 | 4353 | 297 | DT_REJECT_RFC3339 2356 |
| dotnet-sylvan-autodetect | csv 2820 | 2208 | 8 | 0 | 604 | CSV_MISPARSE 4, CSV_REJECT_VALID 4 |
| dotnet-sylvan | csv 2820 | 2208 | 8 | 0 | 604 | CSV_MISPARSE 4, CSV_REJECT_VALID 4 |
| dotnet-textfieldparser | csv 2820 | 1756 | 431 | 0 | 633 | CSV_MISPARSE 431 |
| dotnet-xmlconvert | dt 10024 | 3179 | 2323 | 4311 | 211 | DT_REJECT_RFC3339 2183, DT_PRECISION_LOSS 140 |
| duckdb-comma | csv 2820 | 1294 | 726 | 0 | 800 | CSV_REJECT_VALID 690, CSV_MISPARSE 36 |
| duckdb | csv 2820 | 1268 | 987 | 0 | 565 | CSV_REJECT_VALID 690, CSV_MISPARSE 297 |
| gnu-date | dt 10024 | 1095 | 7753 | 66 | 1110 | DT_WRONG_INSTANT 7753 |
| go-encoding-csv-lazyquotes | csv 2820 | 1396 | 185 | 0 | 1239 | CSV_MISPARSE 185 |
| go-encoding-csv | csv 2820 | 1618 | 185 | 0 | 1017 | CSV_MISPARSE 185 |
| go-time-rfc3339 | dt 10024 | 4302 | 1850 | 3802 | 70 | DT_REJECT_RFC3339 1850 |
| go-time-rfc3339nano | dt 10024 | 4302 | 1850 | 3802 | 70 | DT_REJECT_RFC3339 1850 |
| iso8601 | dt 10024 | 4816 | 1853 | 2261 | 1094 | DT_REJECT_RFC3339 1850, DT_WRONG_INSTANT 3 |
| java-commons-csv-default | csv 2820 | 2173 | 0 | 0 | 647 |  |
| java-commons-csv-rfc4180 | csv 2820 | 2215 | 0 | 0 | 605 |  |
| java-fastcsv | csv 2820 | 1776 | 1 | 0 | 1043 | CSV_REJECT_VALID 1 |
| java-instant-parse | dt 10024 | 5064 | 798 | 4102 | 60 | DT_REJECT_RFC3339 798 |
| java-iso-date-time | dt 10024 | 5063 | 798 | 4157 | 6 | DT_REJECT_RFC3339 798 |
| java-jackson-csv | csv 2820 | 2215 | 0 | 0 | 605 |  |
| java-offsetdatetime-parse | dt 10024 | 5063 | 798 | 4157 | 6 | DT_REJECT_RFC3339 798 |
| java-opencsv-rfc4180 | csv 2820 | 1808 | 429 | 0 | 583 | CSV_MISPARSE 429 |
| java-opencsv | csv 2820 | 1806 | 430 | 0 | 584 | CSV_MISPARSE 430 |
| java-univocity | csv 2820 | 2059 | 224 | 0 | 537 | CSV_MISPARSE 220, CSV_REJECT_VALID 4 |
| java-zoneddatetime-parse | dt 10024 | 5063 | 798 | 4157 | 6 | DT_REJECT_RFC3339 798 |
| js-csv-parse | csv 2820 | 1544 | 496 | 0 | 780 | CSV_REJECT_VALID 464, CSV_MISPARSE 32 |
| js-d3-dsv | csv 2820 | 2206 | 0 | 0 | 614 |  |
| js-date-fns-parseISO | dt 10024 | 4852 | 2778 | 1450 | 944 | DT_REJECT_RFC3339 1850, DT_PRECISION_LOSS 618, DT_WRONG_INSTANT 309, DT_ACCEPT_INVALID 1 |
| js-date-parse | dt 10024 | 6583 | 559 | 66 | 2816 | DT_WRONG_INSTANT 441, DT_ACCEPT_INVALID 118 |
| js-dayjs-utc | dt 10024 | 6566 | 573 | 66 | 2831 | DT_WRONG_INSTANT 452, DT_ACCEPT_INVALID 121 |
| js-dayjs | dt 10024 | 6603 | 573 | 66 | 2782 | DT_WRONG_INSTANT 452, DT_ACCEPT_INVALID 121 |
| js-fast-csv | csv 2820 | 2292 | 1 | 0 | 527 | CSV_MISPARSE 1 |
| js-luxon-fromISO | dt 10024 | 5264 | 0 | 2712 | 2048 |  |
| js-moment-parseZone | dt 10024 | 4065 | 2328 | 2256 | 1376 | DT_REJECT_RFC3339 2328 |
| js-new-date | dt 10024 | 6583 | 559 | 66 | 2816 | DT_WRONG_INSTANT 441, DT_ACCEPT_INVALID 118 |
| js-papaparse | csv 2820 | 812 | 755 | 0 | 1253 | CSV_MISPARSE 445, CSV_REJECT_VALID 310 |
| js-temporal-instant | dt 10024 | 8001 | 0 | 1946 | 77 |  |
| numpy-datetime64 | dt 10024 | 1271 | 7816 | 1450 | 641 | DT_WRONG_INSTANT 5964, DT_REJECT_RFC3339 1852 |
| pandas-c | csv 2820 | 1754 | 442 | 0 | 624 | CSV_MISPARSE 428, CSV_REJECT_VALID 14 |
| pandas-python | csv 2820 | 1640 | 559 | 0 | 621 | CSV_MISPARSE 532, CSV_REJECT_VALID 27 |
| pandas-timestamp | dt 10024 | 7650 | 159 | 1349 | 866 | DT_REJECT_RFC3339 159 |
| pendulum-parse | dt 10024 | 4839 | 1851 | 2261 | 1073 | DT_REJECT_RFC3339 1850, DT_ACCEPT_INVALID 1 |
| php-date_create | dt 10024 | 7582 | 302 | 0 | 2140 | DT_ACCEPT_INVALID 299, DT_WRONG_INSTANT 3 |
| php-fgetcsv | csv 2820 | 2164 | 0 | 0 | 656 |  |
| php-fromformat-rfc3339-ext | dt 10024 | 1957 | 3445 | 4593 | 29 | DT_REJECT_RFC3339 3432, DT_ACCEPT_INVALID 13 |
| php-fromformat-rfc3339 | dt 10024 | 1533 | 3755 | 4606 | 130 | DT_REJECT_RFC3339 3317, DT_ACCEPT_INVALID 438 |
| php-str_getcsv | csv 2820 | 75 | 2237 | 0 | 508 | CSV_MISPARSE 2237 |
| polars | csv 2820 | 1881 | 439 | 0 | 500 | CSV_MISPARSE 437, CSV_REJECT_VALID 2 |
| py-csv | csv 2820 | 2161 | 3 | 0 | 656 | CSV_REJECT_VALID 3 |
| py-fromisoformat | dt 10024 | 6345 | 370 | 1781 | 1528 | DT_REJECT_RFC3339 370 |
| python-stdlib | csv 2820+dt 10024 | 8506 | 373 | 1781 | 2184 | DT_REJECT_RFC3339 370, CSV_REJECT_VALID 3 |
| ruby-csv | csv 2820 | 1597 | 719 | 0 | 504 | CSV_REJECT_VALID 719 |
| ruby-datetime-iso8601 | dt 10024 | 6148 | 977 | 2647 | 262 | DT_WRONG_INSTANT 974, DT_ACCEPT_INVALID 2, DT_REJECT_RFC3339 1 |
| ruby-time-iso8601 | dt 10024 | 7161 | 104 | 2647 | 112 | DT_ACCEPT_INVALID 104 |
| ruby-time-new | dt 10024 | 6634 | 1952 | 1387 | 51 | DT_REJECT_RFC3339 1850, DT_ACCEPT_INVALID 100, DT_WRONG_INSTANT 2 |
| rust-chrono-iso | dt 10024 | 9949 | 0 | 0 | 75 |  |
| rust-chrono-rfc3339 | dt 10024 | 10023 | 0 | 0 | 1 |  |
| rust-csv | csv 2820 | 1875 | 0 | 0 | 945 |  |
| rust-jiff-timestamp | dt 10024 | 6989 | 667 | 2280 | 88 | DT_REJECT_RFC3339 667 |
| rust-jiff-zoned | dt 10024 | 1330 | 3992 | 4702 | 0 | DT_REJECT_RFC3339 3992 |
| rust-time-iso8601 | dt 10024 | 4205 | 1851 | 3896 | 72 | DT_REJECT_RFC3339 1850, DT_WRONG_INSTANT 1 |
| rust-time-rfc3339 | dt 10024 | 9945 | 0 | 12 | 67 |  |
| sqlite3-import | csv 2820 | 2324 | 3 | 0 | 493 | CSV_MISPARSE 2, CSV_REJECT_VALID 1 |


---

# textformat-conformance results

Generated 2026-12-07 08:38:48. Cells: total (serious/minor/info split where relevant).

| impl | version | CSV_OK | CSV_MISPARSE | CSV_REJECT_VALID | CSV_ACCEPT_INVALID | CSV_AMBIGUOUS_DIFF | DT_OK | DT_WRONG_INSTANT | DT_REJECT_RFC3339 | DT_ACCEPT_INVALID | DT_PRECISION_LOSS | DT_LEAP_POLICY | DT_OFFSET_POLICY | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| arrow-get | arrow 1.4.0 arrow.get(str) | 0 | 0 | 0 | 0 | 0 | 4822 | 0 | 4207 (m2333/s1874) | 72 (i71/s1) | 870 (i486/s384) | 0 | 53 | 0 | 0 | 0 |
| ciso8601-datetime | ciso8601 2.4.1 parse_datetime | 0 | 0 | 0 | 0 | 0 | 6975 | 0 | 1416 | 7 | 1626 | 0 | 0 | 0 | 0 | 0 |
| ciso8601-rfc3339 | ciso8601 2.4.1 parse_rfc3339 | 0 | 0 | 0 | 0 | 0 | 6983 | 0 | 1416 | 0 | 1625 | 0 | 0 | 0 | 0 | 0 |
| clevercsv | clevercsv 0.8.5 read_table(path, encoding='utf-8') (dialect auto-detected) | 2107 | 61 | 11 | 252 | 389 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dateutil-isoparse | python-dateutil 4.0.0 parser.isoparse | 0 | 0 | 0 | 0 | 0 | 6964 | 0 | 1416 | 18 (i17/s1) | 1626 | 0 | 0 | 0 | 0 | 0 |
| dotnet-csvhelper | CsvHelper 34.1.0 CsvReader.FromText(HasHeader=false, Separator=',') (.NET 10.0.9) | 2284 | 0 | 0 | 261 | 275 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dotnet-csvhelper-autodetect | CsvHelper 34.1.0 CsvReader.FromText(HasHeader=false, separator auto-detect) (.NET 10.0.9) | 2284 | 0 | 0 | 261 | 275 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dotnet-dto-parse | DateTimeOffset.Parse(s, InvariantCulture, RoundtripKind) (.NET 10.0.9) | 0 | 0 | 0 | 0 | 0 | 5807 | 0 | 3222 (m2285/s937) | 59 | 936 (i516/s420) | 0 | 0 | 0 | 0 | 0 |
| dotnet-dto-parseexact-iso | DateTimeOffset.ParseExact(s, ["yyyy'-'MM'-'dd'T'HH':'mm':'ss.FFFFFFFK", "yyyy'-'MM'-'dd'T'HH':'mm':'ss.FFFFFFFzzz"], InvariantCulture, None) (.NET 10.0.9) | 0 | 0 | 0 | 0 | 0 | 2719 | 0 | 7295 (m4702/s2593) | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| dotnet-dto-parseexact-o | DateTimeOffset.ParseExact(s, "o", InvariantCulture, None) (.NET 10.0.9) | 0 | 0 | 0 | 0 | 0 | 1446 | 0 | 8578 (m4702/s3876) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dotnet-stj | System.Text.Json JsonSerializer.Deserialize<DateTimeOffset> (.NET 10.0.9) | 0 | 0 | 0 | 0 | 0 | 3018 | 0 | 6709 (m4353/s2356) | 2 | 295 | 0 | 0 | 0 | 0 | 0 |
| dotnet-sylvan | Sylvan.Data.Csv 1.4.4 CsvDataReader(HasHeaders=false, Delimiter=',') (.NET 10.0.9) | 2208 | 4 | 4 | 248 | 356 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dotnet-sylvan-autodetect | Sylvan.Data.Csv 1.4.4 CsvDataReader(HasHeaders=false, delimiter auto-detect) (.NET 10.0.9) | 2208 | 4 | 4 | 248 | 356 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dotnet-textfieldparser | Microsoft.VisualBasic.FileIO.TextFieldParser SetDelimiters(",") (.NET 10.0.9) | 1756 | 431 | 0 | 270 | 363 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dotnet-xmlconvert | System.Xml.XmlConvert.ToDateTimeOffset(s) (.NET 10.0.9) | 0 | 0 | 0 | 0 | 0 | 3179 | 0 | 6494 (m4311/s2183) | 36 | 315 (i175/s140) | 0 | 0 | 0 | 0 | 0 |
| duckdb | duckdb 2.0.1 read_csv(header=false, all_varchar=true) | 1268 | 297 | 690 | 148 | 417 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| duckdb-comma | duckdb 2.0.1 read_csv(header=false, all_varchar=true, delim=',', quote='"', escape='"') | 1294 | 36 | 690 | 124 | 676 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gnu-date | gnu-date (date (GNU coreutils) 9.11) | 0 | 0 | 0 | 0 | 0 | 1095 | 7753 | 66 | 226 | 0 | 0 | 884 | 0 | 0 | 0 |
| go-encoding-csv | Go go1.26.5-X:nodwarf5 encoding/csv Reader (defaults) | 1618 | 185 | 0 | 14 | 1003 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| go-encoding-csv-lazyquotes | Go go1.26.5-X:nodwarf5 encoding/csv Reader (LazyQuotes=true) | 1396 | 185 | 0 | 230 | 1009 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| go-time-rfc3339 | Go go1.26.5-X:nodwarf5 time.Parse(time.RFC3339) | 0 | 0 | 0 | 0 | 0 | 4302 | 0 | 5652 (m3802/s1850) | 70 | 0 | 0 | 0 | 0 | 0 | 0 |
| go-time-rfc3339nano | Go go1.26.5-X:nodwarf5 time.Parse(time.RFC3339Nano) | 0 | 0 | 0 | 0 | 0 | 4302 | 0 | 5652 (m3802/s1850) | 70 | 0 | 0 | 0 | 0 | 0 | 0 |
| iso8601 | iso8601 2.1.0 parse_date (default_timezone=UTC) | 0 | 0 | 0 | 0 | 0 | 4816 | 3 | 4111 (m2261/s1850) | 86 | 966 | 0 | 42 | 0 | 0 | 0 |
| java-commons-csv-default | Apache Commons CSV 1.14.1 CSVFormat.DEFAULT.parse(Reader) | 2173 | 0 | 0 | 246 | 401 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| java-commons-csv-rfc4180 | Apache Commons CSV 1.14.1 CSVFormat.RFC4180.parse(Reader) | 2215 | 0 | 0 | 243 | 362 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| java-fastcsv | FastCSV 4.4.1 CsvReader.builder().ofCsvRecord(String) | 1776 | 0 | 1 | 202 | 841 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| java-instant-parse | java.time Instant.parse (Temurin 21.0.13.1+2-LTS) | 0 | 0 | 0 | 0 | 0 | 5064 | 0 | 4900 (m4102/s798) | 5 | 0 | 55 | 0 | 0 | 0 | 0 |
| java-iso-date-time | java.time DateTimeFormatter.ISO_DATE_TIME.parse (Temurin 21.0.13.1+2-LTS) | 0 | 0 | 0 | 0 | 0 | 5063 | 0 | 4955 (m4157/s798) | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| java-jackson-csv | jackson-dataformat-csv 2.23.0 CsvMapper.readerForListOf(String).with(WRAP_AS_ARRAY) | 2215 | 0 | 0 | 243 | 362 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| java-offsetdatetime-parse | java.time OffsetDateTime.parse (Temurin 21.0.13.1+2-LTS) | 0 | 0 | 0 | 0 | 0 | 5063 | 0 | 4955 (m4157/s798) | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| java-opencsv | OpenCSV 5.12.0 new CSVReader(Reader).readNext (default CSVParser) | 1806 | 430 | 0 | 266 | 318 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| java-opencsv-rfc4180 | OpenCSV 5.12.0 CSVReaderBuilder.withCSVParser(new RFC4180Parser()).readNext | 1808 | 429 | 0 | 264 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| java-univocity | univocity-parsers 2.9.1 CsvParser(new CsvParserSettings()).parseAll(Reader) (null->"") | 2059 | 220 | 4 | 272 | 265 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| java-zoneddatetime-parse | java.time ZonedDateTime.parse (Temurin 21.0.13.1+2-LTS) | 0 | 0 | 0 | 0 | 0 | 5063 | 0 | 4955 (m4157/s798) | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| js-csv-parse | js-csv-parse: csv-parse 7.0.3 sync parse(doc) defaults on node 22.23.4 | 1544 | 32 | 464 | 6 | 774 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| js-d3-dsv | js-d3-dsv: d3-dsv 3.0.2 csvParseRows on node 22.23.4 | 2206 | 0 | 0 | 252 | 362 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| js-date-fns-parseISO | js-date-fns-parseISO: date-fns 4.4.0 parseISO on node 22.23.4 | 0 | 0 | 0 | 0 | 0 | 4852 | 309 | 3300 (m1450/s1850) | 130 (i129/s1) | 1433 (i815/s618) | 0 | 0 | 0 | 0 | 0 |
| js-date-parse | js-date-parse: Date.parse (node 22.23.4, V8 12.4.254.21-node.57) | 0 | 0 | 0 | 0 | 0 | 6583 | 441 | 66 | 129 (i11/s118) | 2767 | 0 | 38 | 0 | 0 | 0 |
| js-dayjs | js-dayjs: dayjs 1.11.23 dayjs(s) (utc plugin loaded) on node 22.23.4 | 0 | 0 | 0 | 0 | 0 | 6603 | 452 | 66 | 136 (i15/s121) | 2767 | 0 | 0 | 0 | 0 | 0 |
| js-dayjs-utc | js-dayjs-utc: dayjs 1.11.23 dayjs.utc(s) (utc plugin) on node 22.23.4 | 0 | 0 | 0 | 0 | 0 | 6566 | 452 | 66 | 136 (i15/s121) | 2767 | 0 | 49 | 0 | 0 | 0 |
| js-fast-csv | js-fast-csv: fast-csv 5.0.8 (@fast-csv/parse 5.0.8) parseString defaults on node 22.23.4 | 2292 | 1 | 0 | 252 | 275 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| js-luxon-fromISO | js-luxon-fromISO: luxon 3.7.2 DateTime.fromISO(s,{setZone:true}) on node 22.23.4 | 0 | 0 | 0 | 0 | 0 | 5264 | 0 | 2712 | 90 | 1958 | 0 | 0 | 0 | 0 | 0 |
| js-moment-parseZone | js-moment-parseZone: moment 2.31.0 parseZone(s, ISO_8601) on node 22.23.4 | 0 | 0 | 0 | 0 | 0 | 4065 | 0 | 4584 (m2256/s2328) | 10 | 1310 | 0 | 56 | 0 | 0 | 0 |
| js-new-date | js-new-date: new Date(string) (node 22.23.4, V8 12.4.254.21-node.57) | 0 | 0 | 0 | 0 | 0 | 6583 | 441 | 66 | 129 (i11/s118) | 2767 | 0 | 38 | 0 | 0 | 0 |
| js-papaparse | js-papaparse: papaparse 5.7.1 Papa.parse(header:false, defaults incl. delimiter auto-detect) on node 22.23.4 | 812 | 445 | 310 | 414 | 839 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| js-temporal-instant | js-temporal-instant: @js-temporal/polyfill 0.5.1 Temporal.Instant.from on node 22.23.4 | 0 | 0 | 0 | 0 | 0 | 8001 | 0 | 1946 | 9 | 0 | 68 | 0 | 0 | 0 | 0 |
| numpy-datetime64 | numpy 2.5.5 datetime64(str) (no tz support: offset_s always null) | 0 | 0 | 0 | 0 | 0 | 1271 | 5964 | 3302 (m1450/s1852) | 51 | 0 | 0 | 590 | 0 | 0 | 0 |
| pandas-c | pandas 3.1.2 read_csv(engine='c', header=None, dtype=str, keep_default_na=False, na_filter=False) | 1754 | 428 | 14 | 331 | 293 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pandas-python | pandas 3.1.2 read_csv(engine='python', header=None, dtype=str, keep_default_na=False, na_filter=False) | 1640 | 532 | 27 | 327 | 294 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pandas-timestamp | pandas 3.1.2 Timestamp(str) | 0 | 0 | 0 | 0 | 0 | 7650 | 0 | 1508 (m1349/s159) | 204 | 662 | 0 | 0 | 0 | 0 | 0 |
| pendulum-parse | pendulum 3.3.0 parse (defaults: strict=True, tz=UTC) | 0 | 0 | 0 | 0 | 0 | 4839 | 0 | 4111 (m2261/s1850) | 55 (i54/s1) | 966 | 0 | 53 | 0 | 0 | 0 |
| php-date_create | php-date_create (php 8.5.8, ext/date 8.5.8) | 0 | 0 | 0 | 0 | 0 | 7582 | 3 | 0 | 488 (i189/s299) | 1951 | 0 | 0 | 0 | 0 | 0 |
| php-fgetcsv | php-fgetcsv (php 8.5.8) | 2164 | 0 | 0 | 255 | 401 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| php-fromformat-rfc3339 | php-fromformat-rfc3339 (php 8.5.8, ext/date 8.5.8) | 0 | 0 | 0 | 0 | 0 | 1533 | 0 | 7923 (m4606/s3317) | 568 (i130/s438) | 0 | 0 | 0 | 0 | 0 | 0 |
| php-fromformat-rfc3339-ext | php-fromformat-rfc3339-ext (php 8.5.8, ext/date 8.5.8) | 0 | 0 | 0 | 0 | 0 | 1957 | 0 | 8025 (m4593/s3432) | 42 (i29/s13) | 0 | 0 | 0 | 0 | 0 | 0 |
| php-str_getcsv | php-str_getcsv (php 8.5.8) | 75 | 2237 | 0 | 487 | 21 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| polars | polars 2.2.0 read_csv(has_header=False, infer_schema=False) | 1881 | 437 | 2 | 41 | 459 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| py-csv | CPython 3.14.6 csv.reader (excel dialect defaults) | 2161 | 0 | 3 | 255 | 401 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| py-fromisoformat | CPython 3.14.6 datetime.fromisoformat | 0 | 0 | 0 | 0 | 0 | 6345 | 0 | 2151 (m1781/s370) | 82 | 1446 | 0 | 0 | 0 | 0 | 0 |
| python-stdlib | CPython 3.14.6 csv(excel dialect, defaults) + datetime.fromisoformat | 2161 | 0 | 3 | 255 | 401 | 6345 | 0 | 2151 (m1781/s370) | 82 | 1446 | 0 | 0 | 0 | 0 | 0 |
| ruby-csv | ruby-csv (ruby 3.4.10p104, csv 3.3.5) | 1597 | 0 | 719 | 3 | 501 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ruby-datetime-iso8601 | ruby-datetime-iso8601 (ruby 3.4.10p104, date 3.4.1) | 0 | 0 | 0 | 0 | 0 | 6148 | 974 | 2648 (m2647/s1) | 141 (i139/s2) | 0 | 68 | 55 | 0 | 0 | 0 |
| ruby-time-iso8601 | ruby-time-iso8601 (ruby 3.4.10p104, time 0.4.1) | 0 | 0 | 0 | 0 | 0 | 7161 | 0 | 2647 | 216 (i112/s104) | 0 | 0 | 0 | 0 | 0 | 0 |
| ruby-time-new | ruby-time-new (ruby 3.4.10p104, time 0.4.1) | 0 | 0 | 0 | 0 | 0 | 6634 | 2 | 3237 (m1387/s1850) | 151 (i51/s100) | 0 | 0 | 0 | 0 | 0 | 0 |
| rust-chrono-iso | Rust chrono 0.4.45 DateTime::parse_from_str("%+") | 0 | 0 | 0 | 0 | 0 | 9949 | 0 | 0 | 75 | 0 | 0 | 0 | 0 | 0 | 0 |
| rust-chrono-rfc3339 | Rust chrono 0.4.45 DateTime::parse_from_rfc3339 | 0 | 0 | 0 | 0 | 0 | 10023 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| rust-csv | Rust csv 1.4.0 (csv-core 0.1.13) ReaderBuilder default + has_headers(false) | 1875 | 0 | 0 | 212 | 733 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rust-jiff-timestamp | Rust jiff 1.1.0 Timestamp::from_str | 0 | 0 | 0 | 0 | 0 | 6989 | 0 | 2947 (m2280/s667) | 21 | 0 | 67 | 0 | 0 | 0 | 0 |
| rust-jiff-zoned | Rust jiff 1.1.0 ZonedDateTime::from_str | 0 | 0 | 0 | 0 | 0 | 1330 | 0 | 8694 (m4702/s3992) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rust-time-iso8601 | Rust time 0.3.55 OffsetDateTime::parse(Iso8601::DEFAULT) | 0 | 0 | 0 | 0 | 0 | 4205 | 1 | 5746 (m3896/s1850) | 19 | 0 | 53 | 0 | 0 | 0 | 0 |
| rust-time-rfc3339 | Rust time 0.3.55 OffsetDateTime::parse(Rfc3339) | 0 | 0 | 0 | 0 | 0 | 9945 | 0 | 12 | 13 | 0 | 54 | 0 | 0 | 0 | 0 |
| sqlite3-import | sqlite3-import (sqlite3 CLI 3.53.4) | 2324 | 2 | 1 | 260 | 233 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Severity letters: s=serious, m=minor, i=info.

## arrow-get

- version: arrow 1.4.0 arrow.get(str)
- tested: {'dt': 10024}
- runtime: 3.3 s

- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 48, `syntax` 17, `mixed-basic-extended` 6, `impossible-date` 1
- **DT_OFFSET_POLICY** by sub-reason: `naive-reported-as-utc` 53
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 486, `rounds-into-other-second` 384
- **DT_REJECT_RFC3339** by sub-reason: `core` 1874, `year-0000` 693, `frac>9` 624, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `space-sep` 209, `frac>9,space-sep,year-0000` 108, `frac>9,space-sep` 84, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_PRECISION_LOSS` [serious] dt-00026 input="2024-02-29T23:59:59.9999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 6}" expected={"epoch_ns": "1709251199999999900", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00030 input="2024-02-29T23:59:59.99999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 6}" expected={"epoch_ns": "1709251199999999990", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00034 input="2024-02-29T23:59:59.999999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 6}" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00038 input="2024-02-29T23:59:59.9999999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 6}" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:ParserError: Could not parse timezone expression 'z'." expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:ParserError: Could not parse timezone expression 'z'." expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:ParserError: Could not parse timezone expression 'z'." expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:ParserError: Could not parse timezone expression 'z'." expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-09169 input="2023-366" got="{\"epoch_ns\": \"1704067200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"

## ciso8601-datetime

- version: ciso8601 2.4.1 parse_datetime
- tested: {'dt': 10024}
- runtime: 0.2 s

- **DT_ACCEPT_INVALID** by sub-reason: `mixed-basic-extended` 4, `syntax` 3
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 1626
- **DT_REJECT_RFC3339** by sub-reason: `year-0000` 693, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-03969 input="0000-01-01T00:00:00Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03970 input="0000-01-01T00:00:00.1Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03971 input="0000-01-01T00:00:00.9Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03972 input="0000-01-01T00:00:00.0Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}

## ciso8601-rfc3339

- version: ciso8601 2.4.1 parse_rfc3339
- tested: {'dt': 10024}
- runtime: 0.2 s

- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 1625
- **DT_REJECT_RFC3339** by sub-reason: `year-0000` 693, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-03969 input="0000-01-01T00:00:00Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03970 input="0000-01-01T00:00:00.1Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03971 input="0000-01-01T00:00:00.9Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03972 input="0000-01-01T00:00:00.0Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}

## clevercsv

- version: clevercsv 0.8.5 read_table(path, encoding='utf-8') (dialect auto-detected)
- tested: {'csv': 2820}
- runtime: 36.4 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 235, `bare-cr` 9, `unterminated-quote` 5, `chars-after-closing-quote` 3
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 202, `bom,trailing-linebreak` 27, `bom,no-final-linebreak` 26, `bare-cr,non-ascii` 24, `bom,mixed-eol,trailing-linebreak` 13, `bom,mixed-eol,no-final-linebreak` 13, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bom` 6, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5
- **CSV_MISPARSE** by sub-reason: `trailing-linebreak` 15, `no-final-linebreak` 15, `non-ascii,trailing-linebreak` 7, `no-final-linebreak,non-ascii` 6, `bom,no-final-linebreak` 5, `mixed-eol,trailing-linebreak` 4, `bom,trailing-linebreak` 3, `mixed-eol,non-ascii,trailing-linebreak` 2, `bom,mixed-eol,trailing-linebreak` 1, `bom,empty-doc` 1, `blank-line,bom,trailing-blank-line,trailing-linebreak` 1, `control-char,no-final-linebreak` 1
- **CSV_REJECT_VALID** by sub-reason: `trailing-linebreak` 4, `control-char,no-final-linebreak` 3, `no-final-linebreak` 2, `bom,trailing-linebreak` 1, `non-ascii,trailing-linebreak` 1

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-02470 input="\"a,b\"\r\nx\r\n" got="[[\"\\\"a\", \"b\\\"\"], [\"x\"]]" expected="[[\"a,b\"], [\"x\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02471 input="\"a,b\"\r\n" got="err:NoDetectionResult: " expected="[[\"a,b\"]]"
  - `CSV_MISPARSE` [serious] csv-02472 input="\"a,b\"\r\nx" got="[[\"\\\"a\", \"b\\\"\"], [\"x\"]]" expected="[[\"a,b\"], [\"x\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02473 input="\"a,b\"" got="err:NoDetectionResult: " expected="[[\"a,b\"]]"
  - `CSV_MISPARSE` [serious] csv-02474 input="\"a,b\"\nx\n" got="[[\"\\\"a\", \"b\\\"\"], [\"x\"]]" expected="[[\"a,b\"], [\"x\"]]"
  - `CSV_MISPARSE` [serious] csv-02475 input="\"a,b\"\nx" got="[[\"\\\"a\", \"b\\\"\"], [\"x\"]]" expected="[[\"a,b\"], [\"x\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02787 input="﻿a,b\n" got="err:NoDetectionResult: " expected="[[\"a\", \"b\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02789 input="a,﻿b" got="err:NoDetectionResult: " expected="[[\"a\", \"﻿b\"]]"

## dateutil-isoparse

- version: python-dateutil 4.0.0 parser.isoparse
- tested: {'dt': 10024}
- runtime: 0.4 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 11, `mixed-basic-extended` 6, `impossible-date` 1
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 1626
- **DT_REJECT_RFC3339** by sub-reason: `year-0000` 693, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-03969 input="0000-01-01T00:00:00Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03970 input="0000-01-01T00:00:00.1Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03971 input="0000-01-01T00:00:00.9Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03972 input="0000-01-01T00:00:00.0Z" got="err:ValueError: year must be in 1..9999, not 0" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-09159 input="2021-W53-1" got="{\"epoch_ns\": \"1641168000000000000\", \"offset_s\": null, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"

## dotnet-csvhelper

- version: CsvHelper 34.1.0 CsvReader.FromText(HasHeader=false, Separator=',') (.NET 10.0.9)
- tested: {'csv': 2820}
- runtime: 1.7 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 242, `bare-cr` 9, `unterminated-quote` 6, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 202, `bare-cr,non-ascii` 24, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bare-cr,bom` 6, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak,ragged` 4, `blank-line,mixed-eol,ragged,trailing-linebreak` 2, `blank-line,mixed-eol,no-final-linebreak,ragged` 2, `blank-line,mixed-eol,trailing-blank-line,trailing-linebreak` 2, `blank-line,mixed-eol,trailing-linebreak` 1, `blank-line,mixed-eol,ragged,trailing-blank-line,trailing-linebreak` 1, `blank-line,bom,trailing-blank-line,trailing-linebreak` 1

## dotnet-csvhelper-autodetect

- version: CsvHelper 34.1.0 CsvReader.FromText(HasHeader=false, separator auto-detect) (.NET 10.0.9)
- tested: {'csv': 2820}
- runtime: 1.8 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 242, `bare-cr` 9, `unterminated-quote` 6, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 202, `bare-cr,non-ascii` 24, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bare-cr,bom` 6, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak,ragged` 4, `blank-line,mixed-eol,ragged,trailing-linebreak` 2, `blank-line,mixed-eol,no-final-linebreak,ragged` 2, `blank-line,mixed-eol,trailing-blank-line,trailing-linebreak` 2, `blank-line,mixed-eol,trailing-linebreak` 1, `blank-line,mixed-eol,ragged,trailing-blank-line,trailing-linebreak` 1, `blank-line,bom,trailing-blank-line,trailing-linebreak` 1

## dotnet-dto-parse

- version: DateTimeOffset.Parse(s, InvariantCulture, RoundtripKind) (.NET 10.0.9)
- tested: {'dt': 10024}
- runtime: 0.3 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 56, `mixed-basic-extended` 3
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 516, `rounds-into-other-second` 420
- **DT_REJECT_RFC3339** by sub-reason: `core` 937, `year-0000` 693, `space-sep` 419, `space-sep,year-0000` 333, `frac>9` 300, `frac>9,year-0000` 216, `frac>9,space-sep` 150, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_PRECISION_LOSS` [serious] dt-00030 input="2024-02-29T23:59:59.99999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 7}" expected={"epoch_ns": "1709251199999999990", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00034 input="2024-02-29T23:59:59.999999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 7}" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00038 input="2024-02-29T23:59:59.9999999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 7}" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00042 input="2024-02-29T23:59:59.99999999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 7}" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00294 input="2024-02-29T23:59:59+23:59" got="err:FormatException: The time zone offset of string '2024-02-29T23:59:59+23:59' must be within plus or minus 14 hours." expected={"epoch_ns": "1709164859000000000", "offset_s": 86340}
  - `DT_REJECT_RFC3339` [serious] dt-00295 input="2024-02-29T23:59:59.1+23:59" got="err:FormatException: The time zone offset of string '2024-02-29T23:59:59.1+23:59' must be within plus or minus 14 hours expected={"epoch_ns": "1709164859100000000", "offset_s": 86340}
  - `DT_REJECT_RFC3339` [serious] dt-00296 input="2024-02-29T23:59:59.9+23:59" got="err:FormatException: The time zone offset of string '2024-02-29T23:59:59.9+23:59' must be within plus or minus 14 hours expected={"epoch_ns": "1709164859900000000", "offset_s": 86340}
  - `DT_REJECT_RFC3339` [serious] dt-00297 input="2024-02-29T23:59:59.0+23:59" got="err:FormatException: The time zone offset of string '2024-02-29T23:59:59.0+23:59' must be within plus or minus 14 hours expected={"epoch_ns": "1709164859000000000", "offset_s": 86340}

## dotnet-dto-parseexact-iso

- version: DateTimeOffset.ParseExact(s, ["yyyy'-'MM'-'dd'T'HH':'mm':'ss.FFFFFFFK", "yyyy'-'MM'-'dd'T'HH':'mm':'ss.FFFFFFFzzz"], InvariantCulture, None) (.NET 10.0.9)
- tested: {'dt': 10024}
- runtime: 0.2 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 7, `mixed-basic-extended` 3
- **DT_REJECT_RFC3339** by sub-reason: `core` 2593, `space-sep` 1665, `frac>9` 1081, `year-0000` 693, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00029 input="2024-02-29T23:59:59.12345678Z" got="err:FormatException: String '2024-02-29T23:59:59.12345678Z' was not recognized as a valid DateTime." expected={"epoch_ns": "1709251199123456780", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00030 input="2024-02-29T23:59:59.99999999Z" got="err:FormatException: String '2024-02-29T23:59:59.99999999Z' was not recognized as a valid DateTime." expected={"epoch_ns": "1709251199999999990", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00031 input="2024-02-29T23:59:59.00000000Z" got="err:FormatException: String '2024-02-29T23:59:59.00000000Z' was not recognized as a valid DateTime." expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00032 input="2024-02-29T23:59:59.50000000Z" got="err:FormatException: String '2024-02-29T23:59:59.50000000Z' was not recognized as a valid DateTime." expected={"epoch_ns": "1709251199500000000", "offset_s": 0}

## dotnet-dto-parseexact-o

- version: DateTimeOffset.ParseExact(s, "o", InvariantCulture, None) (.NET 10.0.9)
- tested: {'dt': 10024}
- runtime: 0.2 s

- **DT_REJECT_RFC3339** by sub-reason: `core` 3876, `space-sep` 1665, `frac>9` 1081, `year-0000` 693, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00000 input="2024-02-29T23:59:59Z" got="err:FormatException: String '2024-02-29T23:59:59Z' was not recognized as a valid DateTime." expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00001 input="2024-02-29T23:59:59.1Z" got="err:FormatException: String '2024-02-29T23:59:59.1Z' was not recognized as a valid DateTime." expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00002 input="2024-02-29T23:59:59.9Z" got="err:FormatException: String '2024-02-29T23:59:59.9Z' was not recognized as a valid DateTime." expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00003 input="2024-02-29T23:59:59.0Z" got="err:FormatException: String '2024-02-29T23:59:59.0Z' was not recognized as a valid DateTime." expected={"epoch_ns": "1709251199000000000", "offset_s": 0}

## dotnet-stj

- version: System.Text.Json JsonSerializer.Deserialize<DateTimeOffset> (.NET 10.0.9)
- tested: {'dt': 10024}
- runtime: 0.4 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 2
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 295
- **DT_REJECT_RFC3339** by sub-reason: `core` 2356, `space-sep` 1665, `frac>9` 732, `year-0000` 693, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:JsonException: The JSON value could not be converted to System.DateTimeOffset. Path: $ | LineNumber: 0 | BytePositi expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:JsonException: The JSON value could not be converted to System.DateTimeOffset. Path: $ | LineNumber: 0 | BytePositi expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:JsonException: The JSON value could not be converted to System.DateTimeOffset. Path: $ | LineNumber: 0 | BytePositi expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:JsonException: The JSON value could not be converted to System.DateTimeOffset. Path: $ | LineNumber: 0 | BytePositi expected={"epoch_ns": "1709251199000000000", "offset_s": 0}

## dotnet-sylvan

- version: Sylvan.Data.Csv 1.4.4 CsvDataReader(HasHeaders=false, Delimiter=',') (.NET 10.0.9)
- tested: {'csv': 2820}
- runtime: 1.6 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 236, `bare-cr` 12
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 205, `bom,trailing-linebreak` 31, `bom,no-final-linebreak` 31, `bare-cr,non-ascii` 18, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `bom` 6, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `bom,ragged,trailing-linebreak` 4, `bom,no-final-linebreak,ragged` 4, `bom,non-ascii,trailing-linebreak` 4, `bom,no-final-linebreak,non-ascii` 4, `bom,mixed-eol,non-ascii,trailing-linebreak` 2
- **CSV_MISPARSE** by sub-reason: `non-ascii,trailing-linebreak` 1, `no-final-linebreak,non-ascii` 1, `mixed-eol,non-ascii,trailing-linebreak` 1, `mixed-eol,no-final-linebreak,non-ascii` 1
- **CSV_REJECT_VALID** by sub-reason: `trailing-linebreak` 3, `non-ascii,trailing-linebreak` 1

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-01212 input="\"a\rb\",héllo 日本 🙂\r\nhéllo 日本 🙂,\"a\rb\"\r\np,q\r\n" got="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]" expected="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-01213 input="\"a\rb\",héllo 日本 🙂\r\nhéllo 日本 🙂,\"a\rb\"\r\np,q" got="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]" expected="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-01216 input="\"a\rb\",héllo 日本 🙂\r\nhéllo 日本 🙂,\"a\rb\"\np,q\r\n" got="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]" expected="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-01217 input="\"a\rb\",héllo 日本 🙂\r\nhéllo 日本 🙂,\"a\rb\"\np,q" got="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]" expected="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02813 input="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx got="err:CsvRecordTooLargeException: Row 0 was too large. Try increasing the MaxBufferSize setting." expected="[[\"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
  - `CSV_REJECT_VALID` [serious] csv-02814 input="\"qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq got="err:CsvRecordTooLargeException: Row 0 was too large. Try increasing the MaxBufferSize setting." expected="[[\"qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq
  - `CSV_REJECT_VALID` [serious] csv-02815 input="\"é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂 got="err:CsvRecordTooLargeException: Row 0 was too large. Try increasing the MaxBufferSize setting." expected="[[\"é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é
  - `CSV_REJECT_VALID` [serious] csv-02816 input="f0,f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13,f14,f15,f16,f17,f18,f19,f20,f21,f22,f23,f24,f25,f26,f27,f28,f29,f30,f31,f got="err:CsvRecordTooLargeException: Row 0 was too large. Try increasing the MaxBufferSize setting." expected="[[\"f0\", \"f1\", \"f2\", \"f3\", \"f4\", \"f5\", \"f6\", \"f7\", \"f8\", \"f9\", \"f10\", \"f11\", \"f12\", \"f13\", \

## dotnet-sylvan-autodetect

- version: Sylvan.Data.Csv 1.4.4 CsvDataReader(HasHeaders=false, delimiter auto-detect) (.NET 10.0.9)
- tested: {'csv': 2820}
- runtime: 1.4 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 236, `bare-cr` 12
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 205, `bom,trailing-linebreak` 31, `bom,no-final-linebreak` 31, `bare-cr,non-ascii` 18, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `bom` 6, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `bom,ragged,trailing-linebreak` 4, `bom,no-final-linebreak,ragged` 4, `bom,non-ascii,trailing-linebreak` 4, `bom,no-final-linebreak,non-ascii` 4, `bom,mixed-eol,non-ascii,trailing-linebreak` 2
- **CSV_MISPARSE** by sub-reason: `non-ascii,trailing-linebreak` 1, `no-final-linebreak,non-ascii` 1, `mixed-eol,non-ascii,trailing-linebreak` 1, `mixed-eol,no-final-linebreak,non-ascii` 1
- **CSV_REJECT_VALID** by sub-reason: `trailing-linebreak` 3, `non-ascii,trailing-linebreak` 1

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-01212 input="\"a\rb\",héllo 日本 🙂\r\nhéllo 日本 🙂,\"a\rb\"\r\np,q\r\n" got="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]" expected="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-01213 input="\"a\rb\",héllo 日本 🙂\r\nhéllo 日本 🙂,\"a\rb\"\r\np,q" got="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]" expected="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-01216 input="\"a\rb\",héllo 日本 🙂\r\nhéllo 日本 🙂,\"a\rb\"\np,q\r\n" got="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]" expected="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-01217 input="\"a\rb\",héllo 日本 🙂\r\nhéllo 日本 🙂,\"a\rb\"\np,q" got="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]" expected="[[\"a\\rb\", \"héllo 日本 🙂\"], [\"héllo 日本 🙂\", \"a\\rb\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02813 input="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx got="err:CsvRecordTooLargeException: Row 0 was too large. Try increasing the MaxBufferSize setting." expected="[[\"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
  - `CSV_REJECT_VALID` [serious] csv-02814 input="\"qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq got="err:CsvRecordTooLargeException: Row 0 was too large. Try increasing the MaxBufferSize setting." expected="[[\"qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq
  - `CSV_REJECT_VALID` [serious] csv-02815 input="\"é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂 got="err:CsvRecordTooLargeException: Row 0 was too large. Try increasing the MaxBufferSize setting." expected="[[\"é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é
  - `CSV_REJECT_VALID` [serious] csv-02816 input="f0,f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13,f14,f15,f16,f17,f18,f19,f20,f21,f22,f23,f24,f25,f26,f27,f28,f29,f30,f31,f got="err:CsvRecordTooLargeException: Row 0 was too large. Try increasing the MaxBufferSize setting." expected="[[\"f0\", \"f1\", \"f2\", \"f3\", \"f4\", \"f5\", \"f6\", \"f7\", \"f8\", \"f9\", \"f10\", \"f11\", \"f12\", \"f13\", \

## dotnet-textfieldparser

- version: Microsoft.VisualBasic.FileIO.TextFieldParser SetDelimiters(",") (.NET 10.0.9)
- tested: {'csv': 2820}
- runtime: 4.1 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 236, `bare-cr` 33, `chars-after-closing-quote` 1
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 178, `bom,trailing-linebreak` 26, `bom,no-final-linebreak` 26, `bare-cr,non-ascii` 24, `bom,mixed-eol,trailing-linebreak` 12, `bom,mixed-eol,no-final-linebreak` 11, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bom` 6, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5
- **CSV_MISPARSE** by sub-reason: `no-final-linebreak` 103, `trailing-linebreak` 100, `mixed-eol,trailing-linebreak` 48, `mixed-eol,no-final-linebreak` 46, `mixed-eol,ragged,trailing-linebreak` 20, `mixed-eol,no-final-linebreak,ragged` 20, `non-ascii,trailing-linebreak` 18, `ragged,trailing-linebreak` 16, `no-final-linebreak,ragged` 16, `no-final-linebreak,non-ascii` 16, `mixed-eol,non-ascii,trailing-linebreak` 8, `mixed-eol,no-final-linebreak,non-ascii` 8, `bom,trailing-linebreak` 4, `bom,no-final-linebreak` 4, `bom,mixed-eol,trailing-linebreak` 2

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-00024 input="foo,bar,baz\n1, leading space,3" got="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"leading space\", \"3\"]]" expected="[[\"foo\", \"bar\", \"baz\"], [\"1\", \" leading space\", \"3\"]]"
  - `CSV_MISPARSE` [serious] csv-00034 input="foo,bar,baz\n1,trailing space ,3" got="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"trailing space\", \"3\"]]" expected="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"trailing space \", \"3\"]]"
  - `CSV_MISPARSE` [serious] csv-00120 input=",  ab  \r\n  ab  ,\r\np,q\r\n" got="[[\"\", \"ab\"], [\"ab\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"  ab  \"], [\"  ab  \", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00121 input=",  ab  \r\n  ab  ,\r\np,q" got="[[\"\", \"ab\"], [\"ab\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"  ab  \"], [\"  ab  \", \"\"], [\"p\", \"q\"]]"

## dotnet-xmlconvert

- version: System.Xml.XmlConvert.ToDateTimeOffset(s) (.NET 10.0.9)
- tested: {'dt': 10024}
- runtime: 0.2 s

- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 30, `syntax` 6
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 175, `rounds-into-other-second` 140
- **DT_REJECT_RFC3339** by sub-reason: `core` 2183, `space-sep` 1665, `year-0000` 693, `frac>9` 690, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_PRECISION_LOSS` [serious] dt-00030 input="2024-02-29T23:59:59.99999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 7}" expected={"epoch_ns": "1709251199999999990", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00034 input="2024-02-29T23:59:59.999999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 7}" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00038 input="2024-02-29T23:59:59.9999999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 7}" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00042 input="2024-02-29T23:59:59.99999999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 7}" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00294 input="2024-02-29T23:59:59+23:59" got="err:ArgumentOutOfRangeException: Offset must be within plus or minus 14 hours. (Parameter 'offset')" expected={"epoch_ns": "1709164859000000000", "offset_s": 86340}
  - `DT_REJECT_RFC3339` [serious] dt-00295 input="2024-02-29T23:59:59.1+23:59" got="err:ArgumentOutOfRangeException: Offset must be within plus or minus 14 hours. (Parameter 'offset')" expected={"epoch_ns": "1709164859100000000", "offset_s": 86340}
  - `DT_REJECT_RFC3339` [serious] dt-00296 input="2024-02-29T23:59:59.9+23:59" got="err:ArgumentOutOfRangeException: Offset must be within plus or minus 14 hours. (Parameter 'offset')" expected={"epoch_ns": "1709164859900000000", "offset_s": 86340}
  - `DT_REJECT_RFC3339` [serious] dt-00297 input="2024-02-29T23:59:59.0+23:59" got="err:ArgumentOutOfRangeException: Offset must be within plus or minus 14 hours. (Parameter 'offset')" expected={"epoch_ns": "1709164859000000000", "offset_s": 86340}

## duckdb

- version: duckdb 2.0.1 read_csv(header=false, all_varchar=true)
- tested: {'csv': 2820}
- runtime: 32.8 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 139, `unterminated-quote` 5, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `mixed-eol,ragged,trailing-linebreak` 158, `mixed-eol,no-final-linebreak,ragged` 153, `mixed-eol,non-ascii,ragged,trailing-linebreak` 20, `mixed-eol,no-final-linebreak,non-ascii,ragged` 20, `ragged,trailing-linebreak` 16, `no-final-linebreak,ragged` 16, `bare-cr` 7, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,no-final-linebreak` 4, `blank-line,ragged,trailing-linebreak` 3, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 3, `blank-line,trailing-linebreak` 2, `blank-line,no-final-linebreak,ragged` 2, `blank-line,mixed-eol,ragged,trailing-blank-line,trailing-linebreak` 1
- **CSV_MISPARSE** by sub-reason: `ragged,trailing-linebreak` 123, `no-final-linebreak,ragged` 121, `non-ascii,ragged,trailing-linebreak` 16, `no-final-linebreak,non-ascii,ragged` 16, `bom,ragged,trailing-linebreak` 4, `bom,no-final-linebreak,ragged` 4, `header-schema-only,no-final-linebreak,ragged` 2, `blank-line,ragged,trailing-linebreak` 2, `blank-line,no-final-linebreak,ragged` 2, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 2, `blank-line,mixed-eol,ragged,trailing-linebreak` 1, `blank-line,mixed-eol,no-final-linebreak,ragged` 1, `mixed-eol,ragged,trailing-linebreak` 1, `bom,no-final-linebreak` 1, `bom,trailing-linebreak` 1
- **CSV_REJECT_VALID** by sub-reason: `mixed-eol,trailing-linebreak` 170, `mixed-eol,no-final-linebreak` 152, `trailing-linebreak` 95, `no-final-linebreak` 92, `mixed-eol,non-ascii,trailing-linebreak` 54, `mixed-eol,no-final-linebreak,non-ascii` 52, `non-ascii,trailing-linebreak` 17, `no-final-linebreak,non-ascii` 16, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `bom,trailing-linebreak` 4, `bom,no-final-linebreak` 4, `bom,mixed-eol,non-ascii,trailing-linebreak` 2, `bom,mixed-eol,no-final-linebreak,non-ascii` 2, `blank-line,mixed-eol,trailing-blank-line,trailing-linebreak` 2

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-00013 input="foo,bar,baz\n1,2" got="[[\"foo,bar,baz\"], [\"1,2\"]]" expected="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"2\"]]"
  - `CSV_MISPARSE` [serious] csv-00014 input="foo,bar,baz\n1,2,3,4" got="[[\"1\", \"2\", \"3\", \"4\"]]" expected="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"2\", \"3\", \"4\"]]"
  - `CSV_MISPARSE` [serious] csv-00060 input=",a,b\r\na,b,\r\np,q\r\n" got="[[\",a,b\"], [\"a,b,\"], [\"p,q\"]]" expected="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00061 input=",a,b\r\na,b,\r\np,q" got="[[\",a,b\"], [\"a,b,\"], [\"p,q\"]]" expected="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00090 input=",\"a\rb\"\r\n\"a\rb\",\r\np,q\r\n" got="err:InvalidInputException: Invalid Input Error: Error when sniffing file \"/home/frost/textformat-conformance/harness/p expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00091 input=",\"a\rb\"\r\n\"a\rb\",\r\np,q" got="err:InvalidInputException: Invalid Input Error: Error when sniffing file \"/home/frost/textformat-conformance/harness/p expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00092 input=",\"a\rb\"\n\"a\rb\",\np,q\n" got="err:InvalidInputException: Invalid Input Error: Error when sniffing file \"/home/frost/textformat-conformance/harness/p expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00093 input=",\"a\rb\"\n\"a\rb\",\np,q" got="err:InvalidInputException: Invalid Input Error: Error when sniffing file \"/home/frost/textformat-conformance/harness/p expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"

## duckdb-comma

- version: duckdb 2.0.1 read_csv(header=false, all_varchar=true, delim=',', quote='"', escape='"')
- tested: {'csv': 2820}
- runtime: 25.4 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 123, `chars-after-closing-quote` 1
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `mixed-eol,ragged,trailing-linebreak` 158, `mixed-eol,no-final-linebreak,ragged` 153, `ragged,trailing-linebreak` 125, `no-final-linebreak,ragged` 123, `mixed-eol,non-ascii,ragged,trailing-linebreak` 20, `mixed-eol,no-final-linebreak,non-ascii,ragged` 20, `non-ascii,ragged,trailing-linebreak` 16, `no-final-linebreak,non-ascii,ragged` 16, `bare-cr` 7, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5, `bom,ragged,trailing-linebreak` 4, `bom,no-final-linebreak,ragged` 4, `blank-line,no-final-linebreak` 4
- **CSV_MISPARSE** by sub-reason: `ragged,trailing-linebreak` 14, `no-final-linebreak,ragged` 14, `blank-line,ragged,trailing-linebreak` 2, `blank-line,no-final-linebreak,ragged` 2, `header-schema-only,no-final-linebreak,ragged` 1, `blank-line,mixed-eol,ragged,trailing-linebreak` 1, `blank-line,mixed-eol,no-final-linebreak,ragged` 1, `mixed-eol,ragged,trailing-linebreak` 1
- **CSV_REJECT_VALID** by sub-reason: `mixed-eol,trailing-linebreak` 170, `mixed-eol,no-final-linebreak` 152, `trailing-linebreak` 95, `no-final-linebreak` 92, `mixed-eol,non-ascii,trailing-linebreak` 54, `mixed-eol,no-final-linebreak,non-ascii` 52, `non-ascii,trailing-linebreak` 17, `no-final-linebreak,non-ascii` 16, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `bom,trailing-linebreak` 4, `bom,no-final-linebreak` 4, `bom,mixed-eol,non-ascii,trailing-linebreak` 2, `bom,mixed-eol,no-final-linebreak,non-ascii` 2, `blank-line,mixed-eol,trailing-blank-line,trailing-linebreak` 2

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-00014 input="foo,bar,baz\n1,2,3,4" got="[[\"1\", \"2\", \"3\", \"4\"]]" expected="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"2\", \"3\", \"4\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00090 input=",\"a\rb\"\r\n\"a\rb\",\r\np,q\r\n" got="err:InvalidInputException: Invalid Input Error: Error when sniffing file \"/home/frost/textformat-conformance/harness/p expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00091 input=",\"a\rb\"\r\n\"a\rb\",\r\np,q" got="err:InvalidInputException: Invalid Input Error: Error when sniffing file \"/home/frost/textformat-conformance/harness/p expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00092 input=",\"a\rb\"\n\"a\rb\",\np,q\n" got="err:InvalidInputException: Invalid Input Error: Error when sniffing file \"/home/frost/textformat-conformance/harness/p expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00093 input=",\"a\rb\"\n\"a\rb\",\np,q" got="err:InvalidInputException: Invalid Input Error: Error when sniffing file \"/home/frost/textformat-conformance/harness/p expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-02619 input="r0f0\r\nr1f0,r1f1\r\nr2f0,r2f1,r2f2\r\n" got="[[\"r2f0\", \"r2f1\", \"r2f2\"]]" expected="[[\"r0f0\"], [\"r1f0\", \"r1f1\"], [\"r2f0\", \"r2f1\", \"r2f2\"]]"
  - `CSV_MISPARSE` [serious] csv-02620 input="\r\nr1f0,\r\nr2f0,r2f1,\r\n" got="[[\"r1f0\", \"\"], [\"r2f0\", \"r2f1\"]]" expected="[[\"\"], [\"r1f0\", \"\"], [\"r2f0\", \"r2f1\", \"\"]]"
  - `CSV_MISPARSE` [serious] csv-02621 input="r0f0\r\nr1f0,r1f1\r\nr2f0,r2f1,r2f2" got="[[\"r2f0\", \"r2f1\", \"r2f2\"]]" expected="[[\"r0f0\"], [\"r1f0\", \"r1f1\"], [\"r2f0\", \"r2f1\", \"r2f2\"]]"

## gnu-date

- version: gnu-date (date (GNU coreutils) 9.11)
- tested: {'dt': 10024}
- runtime: 25.6 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 169, `offset-range` 54, `mixed-basic-extended` 3
- **DT_OFFSET_POLICY** by sub-reason: `minus-zero-reported-as-null` 884
- **DT_REJECT_RFC3339** by sub-reason: `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1
- **DT_WRONG_INSTANT** by sub-reason: `offset` 7752, `epoch` 1

Examples (serious/minor):

  - `DT_WRONG_INSTANT` [serious] dt-00000 input="2024-02-29T23:59:59Z" got="{\"epoch_ns\": \"1709251199000000000\", \"offset_s\": null, \"frac_digits_kept\": 0}" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-00001 input="2024-02-29T23:59:59.1Z" got="{\"epoch_ns\": \"1709251199100000000\", \"offset_s\": null, \"frac_digits_kept\": 1}" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-00002 input="2024-02-29T23:59:59.9Z" got="{\"epoch_ns\": \"1709251199900000000\", \"offset_s\": null, \"frac_digits_kept\": 1}" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-00003 input="2024-02-29T23:59:59.0Z" got="{\"epoch_ns\": \"1709251199000000000\", \"offset_s\": null, \"frac_digits_kept\": 1}" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09025 input="2024-01-15T00:00:60Z" got="err:date: invalid date '2024-01-15T00:00:60Z'" expected={"epoch_ns": "1705276860000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09029 input="2024-01-15T00:59:60Z" got="err:date: invalid date '2024-01-15T00:59:60Z'" expected={"epoch_ns": "1705280400000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09037 input="2024-01-15T23:00:60Z" got="err:date: invalid date '2024-01-15T23:00:60Z'" expected={"epoch_ns": "1705359660000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09041 input="2024-01-15T23:59:60Z" got="err:date: invalid date '2024-01-15T23:59:60Z'" expected={"epoch_ns": "1705363200000000000", "offset_s": 0}

## go-encoding-csv

- version: Go go1.26.5-X:nodwarf5 encoding/csv Reader (defaults)
- tested: {'csv': 2820}
- runtime: 1.1 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-cr` 14
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `mixed-eol,ragged,trailing-linebreak` 159, `bare-cr` 154, `mixed-eol,no-final-linebreak,ragged` 153, `ragged,trailing-linebreak` 139, `no-final-linebreak,ragged` 137, `bom,trailing-linebreak` 29, `bom,no-final-linebreak` 29, `bare-cr,non-ascii` 24, `mixed-eol,non-ascii,ragged,trailing-linebreak` 20, `mixed-eol,no-final-linebreak,non-ascii,ragged` 20, `non-ascii,ragged,trailing-linebreak` 16, `no-final-linebreak,non-ascii,ragged` 16, `bom,mixed-eol,trailing-linebreak` 13, `bom,mixed-eol,no-final-linebreak` 12, `blank-line,trailing-blank-line,trailing-linebreak` 10
- **CSV_MISPARSE** by sub-reason: `trailing-linebreak` 54, `no-final-linebreak` 52, `mixed-eol,trailing-linebreak` 25, `mixed-eol,no-final-linebreak` 24, `non-ascii,trailing-linebreak` 8, `no-final-linebreak,non-ascii` 8, `mixed-eol,non-ascii,trailing-linebreak` 4, `mixed-eol,no-final-linebreak,non-ascii` 4, `bom,trailing-linebreak` 2, `bom,no-final-linebreak` 2, `bom,mixed-eol,trailing-linebreak` 1, `bom,mixed-eol,no-final-linebreak` 1

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-00007 input="a,b,c\r\n1,2,3\r\n\"Once upon \r\na time\",5,6\r\n7,8,9\r\n" got="[[\"a\", \"b\", \"c\"], [\"1\", \"2\", \"3\"], [\"Once upon \\na time\", \"5\", \"6\"], [\"7\", \"8\", \"9\"]]" expected="[[\"a\", \"b\", \"c\"], [\"1\", \"2\", \"3\"], [\"Once upon \\r\\na time\", \"5\", \"6\"], [\"7\", \"8\", \"9\"]]"
  - `CSV_MISPARSE` [serious] csv-00114 input=",\"a\r\nb\"\r\n\"a\r\nb\",\r\np,q\r\n" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\r\\nb\"], [\"a\\r\\nb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00115 input=",\"a\r\nb\"\r\n\"a\r\nb\",\r\np,q" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\r\\nb\"], [\"a\\r\\nb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00116 input=",\"a\r\nb\"\n\"a\r\nb\",\np,q\n" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\r\\nb\"], [\"a\\r\\nb\", \"\"], [\"p\", \"q\"]]"

## go-encoding-csv-lazyquotes

- version: Go go1.26.5-X:nodwarf5 encoding/csv Reader (LazyQuotes=true)
- tested: {'csv': 2820}
- runtime: 1.1 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 200, `bare-cr` 21, `unterminated-quote` 5, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `mixed-eol,ragged,trailing-linebreak` 159, `bare-cr` 154, `mixed-eol,no-final-linebreak,ragged` 153, `ragged,trailing-linebreak` 139, `no-final-linebreak,ragged` 137, `bom,trailing-linebreak` 29, `bom,no-final-linebreak` 29, `bare-cr,non-ascii` 24, `mixed-eol,non-ascii,ragged,trailing-linebreak` 20, `mixed-eol,no-final-linebreak,non-ascii,ragged` 20, `non-ascii,ragged,trailing-linebreak` 16, `no-final-linebreak,non-ascii,ragged` 16, `bom,mixed-eol,trailing-linebreak` 13, `bom,mixed-eol,no-final-linebreak` 12, `blank-line,trailing-blank-line,trailing-linebreak` 10
- **CSV_MISPARSE** by sub-reason: `trailing-linebreak` 54, `no-final-linebreak` 52, `mixed-eol,trailing-linebreak` 25, `mixed-eol,no-final-linebreak` 24, `non-ascii,trailing-linebreak` 8, `no-final-linebreak,non-ascii` 8, `mixed-eol,non-ascii,trailing-linebreak` 4, `mixed-eol,no-final-linebreak,non-ascii` 4, `bom,trailing-linebreak` 2, `bom,no-final-linebreak` 2, `bom,mixed-eol,trailing-linebreak` 1, `bom,mixed-eol,no-final-linebreak` 1

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-00007 input="a,b,c\r\n1,2,3\r\n\"Once upon \r\na time\",5,6\r\n7,8,9\r\n" got="[[\"a\", \"b\", \"c\"], [\"1\", \"2\", \"3\"], [\"Once upon \\na time\", \"5\", \"6\"], [\"7\", \"8\", \"9\"]]" expected="[[\"a\", \"b\", \"c\"], [\"1\", \"2\", \"3\"], [\"Once upon \\r\\na time\", \"5\", \"6\"], [\"7\", \"8\", \"9\"]]"
  - `CSV_MISPARSE` [serious] csv-00114 input=",\"a\r\nb\"\r\n\"a\r\nb\",\r\np,q\r\n" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\r\\nb\"], [\"a\\r\\nb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00115 input=",\"a\r\nb\"\r\n\"a\r\nb\",\r\np,q" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\r\\nb\"], [\"a\\r\\nb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00116 input=",\"a\r\nb\"\n\"a\r\nb\",\np,q\n" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\r\\nb\"], [\"a\\r\\nb\", \"\"], [\"p\", \"q\"]]"

## go-time-rfc3339

- version: Go go1.26.5-X:nodwarf5 time.Parse(time.RFC3339)
- tested: {'dt': 10024}
- runtime: 0.1 s

- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 64, `syntax` 6
- **DT_REJECT_RFC3339** by sub-reason: `core` 1850, `space-sep` 1665, `frac>9` 600, `frac>9,space-sep` 540, `year-0000` 370, `space-sep,year-0000` 333, `frac>9,year-0000` 120, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:parsing time \"2024-02-29T23:59:59z\" as \"2006-01-02T15:04:05Z07:00\": cannot parse \"z\" as \"Z07:00\"" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:parsing time \"2024-02-29T23:59:59.1z\" as \"2006-01-02T15:04:05Z07:00\": cannot parse \"z\" as \"Z07:00\"" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:parsing time \"2024-02-29T23:59:59.9z\" as \"2006-01-02T15:04:05Z07:00\": cannot parse \"z\" as \"Z07:00\"" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:parsing time \"2024-02-29T23:59:59.0z\" as \"2006-01-02T15:04:05Z07:00\": cannot parse \"z\" as \"Z07:00\"" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}

## go-time-rfc3339nano

- version: Go go1.26.5-X:nodwarf5 time.Parse(time.RFC3339Nano)
- tested: {'dt': 10024}
- runtime: 0.1 s

- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 64, `syntax` 6
- **DT_REJECT_RFC3339** by sub-reason: `core` 1850, `space-sep` 1665, `frac>9` 600, `frac>9,space-sep` 540, `year-0000` 370, `space-sep,year-0000` 333, `frac>9,year-0000` 120, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:parsing time \"2024-02-29T23:59:59z\" as \"2006-01-02T15:04:05.999999999Z07:00\": cannot parse \"z\" as \"Z07:00\"" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:parsing time \"2024-02-29T23:59:59.1z\" as \"2006-01-02T15:04:05.999999999Z07:00\": cannot parse \"z\" as \"Z07:00\ expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:parsing time \"2024-02-29T23:59:59.9z\" as \"2006-01-02T15:04:05.999999999Z07:00\": cannot parse \"z\" as \"Z07:00\ expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:parsing time \"2024-02-29T23:59:59.0z\" as \"2006-01-02T15:04:05.999999999Z07:00\": cannot parse \"z\" as \"Z07:00\ expected={"epoch_ns": "1709251199000000000", "offset_s": 0}

## iso8601

- version: iso8601 2.1.0 parse_date (default_timezone=UTC)
- tested: {'dt': 10024}
- runtime: 0.3 s

- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 48, `syntax` 32, `mixed-basic-extended` 6
- **DT_OFFSET_POLICY** by sub-reason: `naive-reported-as-utc` 42
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 966
- **DT_REJECT_RFC3339** by sub-reason: `core` 1850, `year-0000` 693, `frac>9` 600, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `space-sep` 185, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `frac>9,space-sep` 60, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1
- **DT_WRONG_INSTANT** by sub-reason: `epoch` 3

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:ParseError: Unable to parse date string '2024-02-29T23:59:59z'" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:ParseError: Unable to parse date string '2024-02-29T23:59:59.1z'" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:ParseError: Unable to parse date string '2024-02-29T23:59:59.9z'" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:ParseError: Unable to parse date string '2024-02-29T23:59:59.0z'" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-09184 input="2024-02-29T23:59.5Z" got="{\"epoch_ns\": \"1709247659500000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "1709251170000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-09186 input="2024-02-29T23:59,333Z" got="{\"epoch_ns\": \"1709247659333000000\", \"offset_s\": 0, \"frac_digits_kept\": 3}" expected={"epoch_ns": "1709251159980000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-09682 input="2016-12-31T23:59.60Z" got="{\"epoch_ns\": \"1483225259600000000\", \"offset_s\": 0, \"frac_digits_kept\": 2}" expected={"epoch_ns": "1483228776000000000", "offset_s": 0}

## java-commons-csv-default

- version: Apache Commons CSV 1.14.1 CSVFormat.DEFAULT.parse(Reader)
- tested: {'csv': 2820}
- runtime: 2.0 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 236, `bare-cr` 9, `chars-after-closing-quote` 1
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 202, `bom,trailing-linebreak` 31, `bom,no-final-linebreak` 31, `bare-cr,non-ascii` 24, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bom` 6, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5

## java-commons-csv-rfc4180

- version: Apache Commons CSV 1.14.1 CSVFormat.RFC4180.parse(Reader)
- tested: {'csv': 2820}
- runtime: 2.4 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 236, `bare-cr` 6, `chars-after-closing-quote` 1
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 205, `bom,trailing-linebreak` 31, `bom,no-final-linebreak` 31, `bare-cr,non-ascii` 24, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `bom` 6, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `bom,ragged,trailing-linebreak` 4, `bom,no-final-linebreak,ragged` 4, `bom,non-ascii,trailing-linebreak` 4, `bom,no-final-linebreak,non-ascii` 4, `bom,mixed-eol,non-ascii,trailing-linebreak` 2

## java-fastcsv

- version: FastCSV 4.4.1 CsvReader.builder().ofCsvRecord(String)
- tested: {'csv': 2820}
- runtime: 2.1 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 194, `unterminated-quote` 5, `bare-cr` 3
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `mixed-eol,ragged,trailing-linebreak` 159, `mixed-eol,no-final-linebreak,ragged` 153, `ragged,trailing-linebreak` 139, `no-final-linebreak,ragged` 137, `bom,trailing-linebreak` 31, `bom,no-final-linebreak` 31, `mixed-eol,non-ascii,ragged,trailing-linebreak` 20, `mixed-eol,no-final-linebreak,non-ascii,ragged` 20, `non-ascii,ragged,trailing-linebreak` 16, `no-final-linebreak,non-ascii,ragged` 16, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bare-cr` 10, `bom` 6
- **CSV_REJECT_VALID** by sub-reason: `trailing-linebreak` 1

Examples (serious/minor):

  - `CSV_REJECT_VALID` [serious] csv-02816 input="f0,f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13,f14,f15,f16,f17,f18,f19,f20,f21,f22,f23,f24,f25,f26,f27,f28,f29,f30,f31,f got="err:CsvParseException: Record starting at line 1 has surpassed the maximum limit of 16384 fields" expected="[[\"f0\", \"f1\", \"f2\", \"f3\", \"f4\", \"f5\", \"f6\", \"f7\", \"f8\", \"f9\", \"f10\", \"f11\", \"f12\", \"f13\", \

## java-instant-parse

- version: java.time Instant.parse (Temurin 21.0.13.1+2-LTS)
- tested: {'dt': 10024}
- runtime: 0.4 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 5
- **DT_LEAP_POLICY** by sub-reason: `real` 33, `nonreal` 22
- **DT_REJECT_RFC3339** by sub-reason: `space-sep` 1665, `frac>9` 1081, `core` 798, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `year-0000` 148, `frac>9,space-sep,year-0000` 108, `leap-second` 9, `leap-second,space-sep` 1, `frac>9,leap-second` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-00037 input="2024-02-29T23:59:59.1234567890Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.1234567890Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199123456789", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00038 input="2024-02-29T23:59:59.9999999999Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.9999999999Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00039 input="2024-02-29T23:59:59.0000000000Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.0000000000Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00040 input="2024-02-29T23:59:59.5000000000Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.5000000000Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199500000000", "offset_s": 0}

## java-iso-date-time

- version: java.time DateTimeFormatter.ISO_DATE_TIME.parse (Temurin 21.0.13.1+2-LTS)
- tested: {'dt': 10024}
- runtime: 0.5 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 6
- **DT_REJECT_RFC3339** by sub-reason: `space-sep` 1665, `frac>9` 1081, `core` 798, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `year-0000` 148, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-00037 input="2024-02-29T23:59:59.1234567890Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.1234567890Z' could not be parsed, unparsed text found at index 29 expected={"epoch_ns": "1709251199123456789", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00038 input="2024-02-29T23:59:59.9999999999Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.9999999999Z' could not be parsed, unparsed text found at index 29 expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00039 input="2024-02-29T23:59:59.0000000000Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.0000000000Z' could not be parsed, unparsed text found at index 29 expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00040 input="2024-02-29T23:59:59.5000000000Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.5000000000Z' could not be parsed, unparsed text found at index 29 expected={"epoch_ns": "1709251199500000000", "offset_s": 0}

## java-jackson-csv

- version: jackson-dataformat-csv 2.23.0 CsvMapper.readerForListOf(String).with(WRAP_AS_ARRAY)
- tested: {'csv': 2820}
- runtime: 2.1 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 236, `bare-cr` 6, `chars-after-closing-quote` 1
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 205, `bom,trailing-linebreak` 31, `bom,no-final-linebreak` 31, `bare-cr,non-ascii` 24, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `bom` 6, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `bom,ragged,trailing-linebreak` 4, `bom,no-final-linebreak,ragged` 4, `bom,non-ascii,trailing-linebreak` 4, `bom,no-final-linebreak,non-ascii` 4, `bom,mixed-eol,non-ascii,trailing-linebreak` 2

## java-offsetdatetime-parse

- version: java.time OffsetDateTime.parse (Temurin 21.0.13.1+2-LTS)
- tested: {'dt': 10024}
- runtime: 0.6 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 6
- **DT_REJECT_RFC3339** by sub-reason: `space-sep` 1665, `frac>9` 1081, `core` 798, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `year-0000` 148, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-00037 input="2024-02-29T23:59:59.1234567890Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.1234567890Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199123456789", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00038 input="2024-02-29T23:59:59.9999999999Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.9999999999Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00039 input="2024-02-29T23:59:59.0000000000Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.0000000000Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00040 input="2024-02-29T23:59:59.5000000000Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.5000000000Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199500000000", "offset_s": 0}

## java-opencsv

- version: OpenCSV 5.12.0 new CSVReader(Reader).readNext (default CSVParser)
- tested: {'csv': 2820}
- runtime: 2.8 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 233, `bare-cr` 30, `chars-after-closing-quote` 3
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 181, `bom,trailing-linebreak` 26, `bom,no-final-linebreak` 26, `bare-cr,non-ascii` 24, `bom,mixed-eol,trailing-linebreak` 12, `bom,mixed-eol,no-final-linebreak` 11, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `bom,ragged,trailing-linebreak` 4, `bom,no-final-linebreak,ragged` 4, `bom,non-ascii,trailing-linebreak` 4, `bom,no-final-linebreak,non-ascii` 4, `bom,mixed-eol,non-ascii,trailing-linebreak` 2, `bom,mixed-eol,no-final-linebreak,non-ascii` 2
- **CSV_MISPARSE** by sub-reason: `trailing-linebreak` 102, `no-final-linebreak` 100, `mixed-eol,trailing-linebreak` 48, `mixed-eol,no-final-linebreak` 46, `mixed-eol,ragged,trailing-linebreak` 20, `mixed-eol,no-final-linebreak,ragged` 20, `ragged,trailing-linebreak` 16, `no-final-linebreak,ragged` 16, `non-ascii,trailing-linebreak` 16, `no-final-linebreak,non-ascii` 16, `mixed-eol,non-ascii,trailing-linebreak` 8, `mixed-eol,no-final-linebreak,non-ascii` 8, `bom,trailing-linebreak` 5, `bom,no-final-linebreak` 5, `bom,mixed-eol,trailing-linebreak` 2

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-00007 input="a,b,c\r\n1,2,3\r\n\"Once upon \r\na time\",5,6\r\n7,8,9\r\n" got="[[\"a\", \"b\", \"c\"], [\"1\", \"2\", \"3\"], [\"Once upon \\na time\", \"5\", \"6\"], [\"7\", \"8\", \"9\"]]" expected="[[\"a\", \"b\", \"c\"], [\"1\", \"2\", \"3\"], [\"Once upon \\r\\na time\", \"5\", \"6\"], [\"7\", \"8\", \"9\"]]"
  - `CSV_MISPARSE` [serious] csv-00090 input=",\"a\rb\"\r\n\"a\rb\",\r\np,q\r\n" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00091 input=",\"a\rb\"\r\n\"a\rb\",\r\np,q" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00092 input=",\"a\rb\"\n\"a\rb\",\np,q\n" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"

## java-opencsv-rfc4180

- version: OpenCSV 5.12.0 CSVReaderBuilder.withCSVParser(new RFC4180Parser()).readNext
- tested: {'csv': 2820}
- runtime: 6.2 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 233, `bare-cr` 30, `chars-after-closing-quote` 1
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 181, `bom,trailing-linebreak` 27, `bom,no-final-linebreak` 26, `bare-cr,non-ascii` 24, `bom,mixed-eol,trailing-linebreak` 12, `bom,mixed-eol,no-final-linebreak` 11, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `bom,ragged,trailing-linebreak` 4, `bom,no-final-linebreak,ragged` 4, `bom,non-ascii,trailing-linebreak` 4, `bom,no-final-linebreak,non-ascii` 4, `bom,mixed-eol,non-ascii,trailing-linebreak` 2, `bom,mixed-eol,no-final-linebreak,non-ascii` 2
- **CSV_MISPARSE** by sub-reason: `trailing-linebreak` 102, `no-final-linebreak` 100, `mixed-eol,trailing-linebreak` 48, `mixed-eol,no-final-linebreak` 46, `mixed-eol,ragged,trailing-linebreak` 20, `mixed-eol,no-final-linebreak,ragged` 20, `ragged,trailing-linebreak` 16, `no-final-linebreak,ragged` 16, `non-ascii,trailing-linebreak` 16, `no-final-linebreak,non-ascii` 16, `mixed-eol,non-ascii,trailing-linebreak` 8, `mixed-eol,no-final-linebreak,non-ascii` 8, `bom,no-final-linebreak` 5, `bom,trailing-linebreak` 4, `bom,mixed-eol,trailing-linebreak` 2

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-00007 input="a,b,c\r\n1,2,3\r\n\"Once upon \r\na time\",5,6\r\n7,8,9\r\n" got="[[\"a\", \"b\", \"c\"], [\"1\", \"2\", \"3\"], [\"Once upon \\na time\", \"5\", \"6\"], [\"7\", \"8\", \"9\"]]" expected="[[\"a\", \"b\", \"c\"], [\"1\", \"2\", \"3\"], [\"Once upon \\r\\na time\", \"5\", \"6\"], [\"7\", \"8\", \"9\"]]"
  - `CSV_MISPARSE` [serious] csv-00090 input=",\"a\rb\"\r\n\"a\rb\",\r\np,q\r\n" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00091 input=",\"a\rb\"\r\n\"a\rb\",\r\np,q" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00092 input=",\"a\rb\"\n\"a\rb\",\np,q\n" got="[[\"\", \"a\\nb\"], [\"a\\nb\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"a\\rb\"], [\"a\\rb\", \"\"], [\"p\", \"q\"]]"

## java-univocity

- version: univocity-parsers 2.9.1 CsvParser(new CsvParserSettings()).parseAll(Reader) (null->"")
- tested: {'csv': 2820}
- runtime: 2.6 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 242, `bare-cr` 20, `unterminated-quote` 6, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 191, `bare-cr,non-ascii` 24, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bare-cr,bom` 6, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak,ragged` 4, `blank-line,mixed-eol,ragged,trailing-linebreak` 2, `blank-line,mixed-eol,no-final-linebreak,ragged` 2, `blank-line,mixed-eol,trailing-blank-line,trailing-linebreak` 2, `blank-line,mixed-eol,trailing-linebreak` 1, `blank-line,mixed-eol,ragged,trailing-blank-line,trailing-linebreak` 1, `bom,empty-doc` 1
- **CSV_MISPARSE** by sub-reason: `no-final-linebreak` 53, `trailing-linebreak` 51, `mixed-eol,trailing-linebreak` 25, `mixed-eol,no-final-linebreak` 24, `mixed-eol,ragged,trailing-linebreak` 10, `mixed-eol,no-final-linebreak,ragged` 10, `ragged,trailing-linebreak` 8, `no-final-linebreak,ragged` 8, `non-ascii,trailing-linebreak` 8, `no-final-linebreak,non-ascii` 8, `mixed-eol,non-ascii,trailing-linebreak` 4, `mixed-eol,no-final-linebreak,non-ascii` 4, `bom,trailing-linebreak` 2, `bom,no-final-linebreak` 2, `bom,mixed-eol,trailing-linebreak` 1
- **CSV_REJECT_VALID** by sub-reason: `trailing-linebreak` 3, `non-ascii,trailing-linebreak` 1

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-00024 input="foo,bar,baz\n1, leading space,3" got="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"leading space\", \"3\"]]" expected="[[\"foo\", \"bar\", \"baz\"], [\"1\", \" leading space\", \"3\"]]"
  - `CSV_MISPARSE` [serious] csv-00034 input="foo,bar,baz\n1,trailing space ,3" got="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"trailing space\", \"3\"]]" expected="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"trailing space \", \"3\"]]"
  - `CSV_MISPARSE` [serious] csv-00120 input=",  ab  \r\n  ab  ,\r\np,q\r\n" got="[[\"\", \"ab\"], [\"ab\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"  ab  \"], [\"  ab  \", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00121 input=",  ab  \r\n  ab  ,\r\np,q" got="[[\"\", \"ab\"], [\"ab\", \"\"], [\"p\", \"q\"]]" expected="[[\"\", \"  ab  \"], [\"  ab  \", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02813 input="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx got="err:TextParsingException: Length of parsed input (4097) exceeds the maximum number of characters defined in your parser expected="[[\"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
  - `CSV_REJECT_VALID` [serious] csv-02814 input="\"qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq got="err:TextParsingException: Length of parsed input (4097) exceeds the maximum number of characters defined in your parser expected="[[\"qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq
  - `CSV_REJECT_VALID` [serious] csv-02815 input="\"é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂 got="err:TextParsingException: Length of parsed input (4097) exceeds the maximum number of characters defined in your parser expected="[[\"é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é
  - `CSV_REJECT_VALID` [serious] csv-02816 input="f0,f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13,f14,f15,f16,f17,f18,f19,f20,f21,f22,f23,f24,f25,f26,f27,f28,f29,f30,f31,f got="err:TextParsingException: java.lang.ArrayIndexOutOfBoundsException - Index 512 out of bounds for length 512 Parser Conf expected="[[\"f0\", \"f1\", \"f2\", \"f3\", \"f4\", \"f5\", \"f6\", \"f7\", \"f8\", \"f9\", \"f10\", \"f11\", \"f12\", \"f13\", \

## java-zoneddatetime-parse

- version: java.time ZonedDateTime.parse (Temurin 21.0.13.1+2-LTS)
- tested: {'dt': 10024}
- runtime: 0.5 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 6
- **DT_REJECT_RFC3339** by sub-reason: `space-sep` 1665, `frac>9` 1081, `core` 798, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `year-0000` 148, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-00037 input="2024-02-29T23:59:59.1234567890Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.1234567890Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199123456789", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00038 input="2024-02-29T23:59:59.9999999999Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.9999999999Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00039 input="2024-02-29T23:59:59.0000000000Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.0000000000Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00040 input="2024-02-29T23:59:59.5000000000Z" got="err:DateTimeParseException: Text '2024-02-29T23:59:59.5000000000Z' could not be parsed at index 29" expected={"epoch_ns": "1709251199500000000", "offset_s": 0}

## js-csv-parse

- version: js-csv-parse: csv-parse 7.0.3 sync parse(doc) defaults on node 22.23.4
- tested: {'csv': 2820}
- runtime: 3.1 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-cr` 6
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `mixed-eol,ragged,trailing-linebreak` 158, `mixed-eol,no-final-linebreak,ragged` 152, `ragged,trailing-linebreak` 139, `no-final-linebreak,ragged` 137, `bom,trailing-linebreak` 31, `bom,no-final-linebreak` 31, `mixed-eol,non-ascii,ragged,trailing-linebreak` 20, `mixed-eol,no-final-linebreak,non-ascii,ragged` 20, `non-ascii,ragged,trailing-linebreak` 16, `no-final-linebreak,non-ascii,ragged` 16, `bare-cr` 7, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5
- **CSV_MISPARSE** by sub-reason: `mixed-eol,trailing-linebreak` 19, `mixed-eol,no-final-linebreak` 3, `mixed-eol,non-ascii,trailing-linebreak` 2, `blank-line,mixed-eol,trailing-blank-line,trailing-linebreak` 2, `blank-line,mixed-eol,trailing-linebreak` 1, `bom,mixed-eol,trailing-linebreak` 1, `mixed-eol,ragged,trailing-linebreak` 1, `blank-line,mixed-eol,ragged,trailing-linebreak` 1, `mixed-eol,no-final-linebreak,ragged` 1, `blank-line,mixed-eol,no-final-linebreak,ragged` 1
- **CSV_REJECT_VALID** by sub-reason: `mixed-eol,trailing-linebreak` 164, `mixed-eol,no-final-linebreak` 162, `mixed-eol,non-ascii,trailing-linebreak` 54, `mixed-eol,no-final-linebreak,non-ascii` 54, `bom,mixed-eol,trailing-linebreak` 13, `bom,mixed-eol,no-final-linebreak` 13, `bom,mixed-eol,non-ascii,trailing-linebreak` 2, `bom,mixed-eol,no-final-linebreak,non-ascii` 2

Examples (serious/minor):

  - `CSV_REJECT_VALID` [serious] csv-00040 input=",\r\n,\np,q\r\n" got="err:Error: Invalid Record Length: expect 2, got 3 on line 3" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00041 input=",\r\n,\np,q" got="err:Error: Invalid Record Length: expect 2, got 3 on line 3" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00046 input=",\"\"\r\n\"\",\np,q\r\n" got="err:Error: Invalid Record Length: expect 2, got 3 on line 3" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00047 input=",\"\"\r\n\"\",\np,q" got="err:Error: Invalid Record Length: expect 2, got 3 on line 3" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-02441 input="\r\nx\n" got="[[\"\"], [\"x\\n\"]]" expected="[[\"\"], [\"x\"]]"
  - `CSV_MISPARSE` [serious] csv-02448 input="\"\"\r\nx\n" got="[[\"\"], [\"x\\n\"]]" expected="[[\"\"], [\"x\"]]"
  - `CSV_MISPARSE` [serious] csv-02455 input="abc\r\nx\n" got="[[\"abc\"], [\"x\\n\"]]" expected="[[\"abc\"], [\"x\"]]"
  - `CSV_MISPARSE` [serious] csv-02462 input="\"abc\"\r\nx\n" got="[[\"abc\"], [\"x\\n\"]]" expected="[[\"abc\"], [\"x\"]]"

## js-d3-dsv

- version: js-d3-dsv: d3-dsv 3.0.2 csvParseRows on node 22.23.4
- tested: {'csv': 2820}
- runtime: 1.4 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 236, `unterminated-quote` 6, `bare-cr` 6, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 205, `bom,trailing-linebreak` 31, `bom,no-final-linebreak` 31, `bare-cr,non-ascii` 24, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `bom` 6, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `bom,ragged,trailing-linebreak` 4, `bom,no-final-linebreak,ragged` 4, `bom,non-ascii,trailing-linebreak` 4, `bom,no-final-linebreak,non-ascii` 4, `bom,mixed-eol,non-ascii,trailing-linebreak` 2

## js-date-fns-parseISO

- version: js-date-fns-parseISO: date-fns 4.4.0 parseISO on node 22.23.4
- tested: {'dt': 10024}
- runtime: 0.4 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 104, `offset-range` 19, `mixed-basic-extended` 6, `impossible-date` 1
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 815, `rounds-into-other-second` 618
- **DT_REJECT_RFC3339** by sub-reason: `core` 1850, `frac>9` 600, `year-0000` 370, `space-sep` 185, `frac>9,year-0000` 120, `leap-second` 63, `frac>9,space-sep` 60, `space-sep,year-0000` 37, `frac>9,space-sep,year-0000` 12, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1
- **DT_WRONG_INSTANT** by sub-reason: `epoch` 309

Examples (serious/minor):

  - `DT_PRECISION_LOSS` [serious] dt-00026 input="2024-02-29T23:59:59.9999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 3}" expected={"epoch_ns": "1709251199999999900", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00030 input="2024-02-29T23:59:59.99999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 3}" expected={"epoch_ns": "1709251199999999990", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00034 input="2024-02-29T23:59:59.999999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 3}" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_PRECISION_LOSS` [serious] dt-00038 input="2024-02-29T23:59:59.9999999999Z" got="{\"epoch_ns\": \"1709251200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 3}" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-01532 input="1970-01-01T00:00:00.1234+05:30" got="{\"epoch_ns\": \"-19799876000000\", \"offset_s\": 19800, \"frac_digits_kept\": 3}" expected={"epoch_ns": "-19799876600000", "offset_s": 19800}
  - `DT_WRONG_INSTANT` [serious] dt-01536 input="1970-01-01T00:00:00.12345+05:30" got="{\"epoch_ns\": \"-19799876000000\", \"offset_s\": 19800, \"frac_digits_kept\": 3}" expected={"epoch_ns": "-19799876550000", "offset_s": 19800}
  - `DT_WRONG_INSTANT` [serious] dt-01540 input="1970-01-01T00:00:00.123456+05:30" got="{\"epoch_ns\": \"-19799876000000\", \"offset_s\": 19800, \"frac_digits_kept\": 3}" expected={"epoch_ns": "-19799876544000", "offset_s": 19800}
  - `DT_WRONG_INSTANT` [serious] dt-01544 input="1970-01-01T00:00:00.1234567+05:30" got="{\"epoch_ns\": \"-19799876000000\", \"offset_s\": 19800, \"frac_digits_kept\": 3}" expected={"epoch_ns": "-19799876543300", "offset_s": 19800}
  - `DT_ACCEPT_INVALID` [serious] dt-09159 input="2021-W53-1" got="{\"epoch_ns\": \"1641168000000000000\", \"offset_s\": null, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"

## js-date-parse

- version: js-date-parse: Date.parse (node 22.23.4, V8 12.4.254.21-node.57)
- tested: {'dt': 10024}
- runtime: 0.3 s

- **DT_ACCEPT_INVALID** by sub-reason: `impossible-date` 118, `syntax` 8, `mixed-basic-extended` 3
- **DT_OFFSET_POLICY** by sub-reason: `naive-reported-as-utc` 38
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 2767
- **DT_REJECT_RFC3339** by sub-reason: `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1
- **DT_WRONG_INSTANT** by sub-reason: `epoch` 441

Examples (serious/minor):

  - `DT_WRONG_INSTANT` [serious] dt-04851 input="0000-01-01 00:00:00Z" got="{\"epoch_ns\": \"946684800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04852 input="0000-01-01 00:00:00.1Z" got="{\"epoch_ns\": \"946684800100000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219199900000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04853 input="0000-01-01 00:00:00.9Z" got="{\"epoch_ns\": \"946684800900000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219199100000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04854 input="0000-01-01 00:00:00.0Z" got="{\"epoch_ns\": \"946684800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-08243 input="1900-02-29T00:00:00Z" got="{\"epoch_ns\": \"-2203891200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08251 input="1900-04-31T00:00:00Z" got="{\"epoch_ns\": \"-2198620800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08259 input="1900-06-31T00:00:00Z" got="{\"epoch_ns\": \"-2193350400000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08271 input="1900-09-31T00:00:00Z" got="{\"epoch_ns\": \"-2185401600000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_REJECT_RFC3339` [minor] dt-09025 input="2024-01-15T00:00:60Z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1705276860000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09029 input="2024-01-15T00:59:60Z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1705280400000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09037 input="2024-01-15T23:00:60Z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1705359660000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09041 input="2024-01-15T23:59:60Z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1705363200000000000", "offset_s": 0}

## js-dayjs

- version: js-dayjs: dayjs 1.11.23 dayjs(s) (utc plugin loaded) on node 22.23.4
- tested: {'dt': 10024}
- runtime: 0.3 s

- **DT_ACCEPT_INVALID** by sub-reason: `impossible-date` 121, `syntax` 12, `mixed-basic-extended` 3
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 2767
- **DT_REJECT_RFC3339** by sub-reason: `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1
- **DT_WRONG_INSTANT** by sub-reason: `epoch` 452

Examples (serious/minor):

  - `DT_WRONG_INSTANT` [serious] dt-04851 input="0000-01-01 00:00:00Z" got="{\"epoch_ns\": \"946684800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04852 input="0000-01-01 00:00:00.1Z" got="{\"epoch_ns\": \"946684800100000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219199900000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04853 input="0000-01-01 00:00:00.9Z" got="{\"epoch_ns\": \"946684800900000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219199100000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04854 input="0000-01-01 00:00:00.0Z" got="{\"epoch_ns\": \"946684800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-08243 input="1900-02-29T00:00:00Z" got="{\"epoch_ns\": \"-2203891200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08251 input="1900-04-31T00:00:00Z" got="{\"epoch_ns\": \"-2198620800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08259 input="1900-06-31T00:00:00Z" got="{\"epoch_ns\": \"-2193350400000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08271 input="1900-09-31T00:00:00Z" got="{\"epoch_ns\": \"-2185401600000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_REJECT_RFC3339` [minor] dt-09025 input="2024-01-15T00:00:60Z" got="err:RangeError: Invalid Date" expected={"epoch_ns": "1705276860000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09029 input="2024-01-15T00:59:60Z" got="err:RangeError: Invalid Date" expected={"epoch_ns": "1705280400000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09037 input="2024-01-15T23:00:60Z" got="err:RangeError: Invalid Date" expected={"epoch_ns": "1705359660000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09041 input="2024-01-15T23:59:60Z" got="err:RangeError: Invalid Date" expected={"epoch_ns": "1705363200000000000", "offset_s": 0}

## js-dayjs-utc

- version: js-dayjs-utc: dayjs 1.11.23 dayjs.utc(s) (utc plugin) on node 22.23.4
- tested: {'dt': 10024}
- runtime: 0.3 s

- **DT_ACCEPT_INVALID** by sub-reason: `impossible-date` 121, `syntax` 12, `mixed-basic-extended` 3
- **DT_OFFSET_POLICY** by sub-reason: `naive-reported-as-utc` 49
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 2767
- **DT_REJECT_RFC3339** by sub-reason: `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1
- **DT_WRONG_INSTANT** by sub-reason: `epoch` 452

Examples (serious/minor):

  - `DT_WRONG_INSTANT` [serious] dt-04851 input="0000-01-01 00:00:00Z" got="{\"epoch_ns\": \"946684800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04852 input="0000-01-01 00:00:00.1Z" got="{\"epoch_ns\": \"946684800100000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219199900000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04853 input="0000-01-01 00:00:00.9Z" got="{\"epoch_ns\": \"946684800900000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219199100000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04854 input="0000-01-01 00:00:00.0Z" got="{\"epoch_ns\": \"946684800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-08243 input="1900-02-29T00:00:00Z" got="{\"epoch_ns\": \"-2203891200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08251 input="1900-04-31T00:00:00Z" got="{\"epoch_ns\": \"-2198620800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08259 input="1900-06-31T00:00:00Z" got="{\"epoch_ns\": \"-2193350400000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08271 input="1900-09-31T00:00:00Z" got="{\"epoch_ns\": \"-2185401600000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_REJECT_RFC3339` [minor] dt-09025 input="2024-01-15T00:00:60Z" got="err:RangeError: Invalid Date" expected={"epoch_ns": "1705276860000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09029 input="2024-01-15T00:59:60Z" got="err:RangeError: Invalid Date" expected={"epoch_ns": "1705280400000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09037 input="2024-01-15T23:00:60Z" got="err:RangeError: Invalid Date" expected={"epoch_ns": "1705359660000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09041 input="2024-01-15T23:59:60Z" got="err:RangeError: Invalid Date" expected={"epoch_ns": "1705363200000000000", "offset_s": 0}

## js-fast-csv

- version: js-fast-csv: fast-csv 5.0.8 (@fast-csv/parse 5.0.8) parseString defaults on node 22.23.4
- tested: {'csv': 2820}
- runtime: 3.6 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 242, `bare-cr` 9, `chars-after-closing-quote` 1
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 202, `bare-cr,non-ascii` 24, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bare-cr,bom` 6, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak,ragged` 4, `blank-line,mixed-eol,ragged,trailing-linebreak` 2, `blank-line,mixed-eol,no-final-linebreak,ragged` 2, `blank-line,mixed-eol,trailing-blank-line,trailing-linebreak` 2, `blank-line,mixed-eol,trailing-linebreak` 1, `blank-line,mixed-eol,ragged,trailing-blank-line,trailing-linebreak` 1, `blank-line,bom,trailing-blank-line,trailing-linebreak` 1
- **CSV_MISPARSE** by sub-reason: `bom,no-final-linebreak` 1

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-02788 input="﻿﻿a" got="[[\"a\"]]" expected="[[\"﻿a\"]]"

## js-luxon-fromISO

- version: js-luxon-fromISO: luxon 3.7.2 DateTime.fromISO(s,{setZone:true}) on node 22.23.4
- tested: {'dt': 10024}
- runtime: 0.3 s

- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 72, `syntax` 12, `mixed-basic-extended` 6
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 1958
- **DT_REJECT_RFC3339** by sub-reason: `space-sep` 1665, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-00882 input="2024-02-29 23:59:59Z" got="err:RangeError: unparsable: the input \"2024-02-29 23:59:59Z\" can't be parsed as ISO 8601" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00883 input="2024-02-29 23:59:59.1Z" got="err:RangeError: unparsable: the input \"2024-02-29 23:59:59.1Z\" can't be parsed as ISO 8601" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00884 input="2024-02-29 23:59:59.9Z" got="err:RangeError: unparsable: the input \"2024-02-29 23:59:59.9Z\" can't be parsed as ISO 8601" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00885 input="2024-02-29 23:59:59.0Z" got="err:RangeError: unparsable: the input \"2024-02-29 23:59:59.0Z\" can't be parsed as ISO 8601" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}

## js-moment-parseZone

- version: js-moment-parseZone: moment 2.31.0 parseZone(s, ISO_8601) on node 22.23.4
- tested: {'dt': 10024}
- runtime: 0.5 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 6, `mixed-basic-extended` 4
- **DT_OFFSET_POLICY** by sub-reason: `naive-reported-as-utc` 56
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 1310
- **DT_REJECT_RFC3339** by sub-reason: `core` 2328, `frac>9` 720, `space-sep` 555, `year-0000` 444, `frac>9,space-sep` 180, `frac>9,year-0000` 144, `space-sep,year-0000` 111, `leap-second` 63, `frac>9,space-sep,year-0000` 36, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:RangeError: Invalid date (overflow=-2)" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:RangeError: Invalid date (overflow=-2)" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:RangeError: Invalid date (overflow=-2)" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:RangeError: Invalid date (overflow=-2)" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}

## js-new-date

- version: js-new-date: new Date(string) (node 22.23.4, V8 12.4.254.21-node.57)
- tested: {'dt': 10024}
- runtime: 0.2 s

- **DT_ACCEPT_INVALID** by sub-reason: `impossible-date` 118, `syntax` 8, `mixed-basic-extended` 3
- **DT_OFFSET_POLICY** by sub-reason: `naive-reported-as-utc` 38
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 2767
- **DT_REJECT_RFC3339** by sub-reason: `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1
- **DT_WRONG_INSTANT** by sub-reason: `epoch` 441

Examples (serious/minor):

  - `DT_WRONG_INSTANT` [serious] dt-04851 input="0000-01-01 00:00:00Z" got="{\"epoch_ns\": \"946684800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04852 input="0000-01-01 00:00:00.1Z" got="{\"epoch_ns\": \"946684800100000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219199900000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04853 input="0000-01-01 00:00:00.9Z" got="{\"epoch_ns\": \"946684800900000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219199100000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-04854 input="0000-01-01 00:00:00.0Z" got="{\"epoch_ns\": \"946684800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-08243 input="1900-02-29T00:00:00Z" got="{\"epoch_ns\": \"-2203891200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08251 input="1900-04-31T00:00:00Z" got="{\"epoch_ns\": \"-2198620800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08259 input="1900-06-31T00:00:00Z" got="{\"epoch_ns\": \"-2193350400000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08271 input="1900-09-31T00:00:00Z" got="{\"epoch_ns\": \"-2185401600000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_REJECT_RFC3339` [minor] dt-09025 input="2024-01-15T00:00:60Z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1705276860000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09029 input="2024-01-15T00:59:60Z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1705280400000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09037 input="2024-01-15T23:00:60Z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1705359660000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09041 input="2024-01-15T23:59:60Z" got="err:RangeError: Invalid Date (NaN)" expected={"epoch_ns": "1705363200000000000", "offset_s": 0}

## js-papaparse

- version: js-papaparse: papaparse 5.7.1 Papa.parse(header:false, defaults incl. delimiter auto-detect) on node 22.23.4
- tested: {'csv': 2820}
- runtime: 1.8 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 238, `bare-cr` 175, `chars-after-closing-quote` 1
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `trailing-linebreak` 402, `ragged,trailing-linebreak` 139, `non-ascii,trailing-linebreak` 117, `mixed-eol,ragged,trailing-linebreak` 44, `mixed-eol,no-final-linebreak,ragged` 42, `bom,trailing-linebreak` 31, `non-ascii,ragged,trailing-linebreak` 16, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bare-cr` 6, `blank-line,trailing-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5, `mixed-eol,non-ascii,ragged,trailing-linebreak` 4, `mixed-eol,no-final-linebreak,non-ascii,ragged` 4, `bom,ragged,trailing-linebreak` 4
- **CSV_MISPARSE** by sub-reason: `mixed-eol,ragged,trailing-linebreak` 115, `mixed-eol,no-final-linebreak,ragged` 102, `mixed-eol,trailing-linebreak` 60, `mixed-eol,no-final-linebreak` 44, `mixed-eol,non-ascii,trailing-linebreak` 23, `mixed-eol,no-final-linebreak,non-ascii` 21, `mixed-eol,non-ascii,ragged,trailing-linebreak` 16, `mixed-eol,no-final-linebreak,non-ascii,ragged` 15, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `bom,mixed-eol,non-ascii,trailing-linebreak` 2, `bom,mixed-eol,no-final-linebreak,non-ascii` 2, `blank-line,mixed-eol,ragged,trailing-linebreak` 2
- **CSV_REJECT_VALID** by sub-reason: `mixed-eol,trailing-linebreak` 123, `mixed-eol,no-final-linebreak` 121, `mixed-eol,non-ascii,trailing-linebreak` 33, `mixed-eol,no-final-linebreak,non-ascii` 33

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-00040 input=",\r\n,\np,q\r\n" got="[[\"\", \"\"], [\"\", \"\\np\", \"q\"], [\"\"]]" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00041 input=",\r\n,\np,q" got="[[\"\", \"\"], [\"\", \"\\np\", \"q\"]]" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00046 input=",\"\"\r\n\"\",\np,q\r\n" got="[[\"\", \"\"], [\"\", \"\\np\", \"q\"], [\"\"]]" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00047 input=",\"\"\r\n\"\",\np,q" got="[[\"\", \"\"], [\"\", \"\\np\", \"q\"]]" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00160 input="\"\",\r\n,\"\"\np,q\r\n" got="err:InvalidQuotes@row1: Trailing quote on quoted field is malformed; MissingQuotes@row1: Quoted field unterminated" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00161 input="\"\",\r\n,\"\"\np,q" got="err:InvalidQuotes@row1: Trailing quote on quoted field is malformed; MissingQuotes@row1: Quoted field unterminated" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00166 input="\"\",\"\"\r\n\"\",\"\"\np,q\r\n" got="err:InvalidQuotes@row1: Trailing quote on quoted field is malformed; MissingQuotes@row1: Quoted field unterminated" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00167 input="\"\",\"\"\r\n\"\",\"\"\np,q" got="err:InvalidQuotes@row1: Trailing quote on quoted field is malformed; MissingQuotes@row1: Quoted field unterminated" expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"

## js-temporal-instant

- version: js-temporal-instant: @js-temporal/polyfill 0.5.1 Temporal.Instant.from on node 22.23.4
- tested: {'dt': 10024}
- runtime: 0.6 s

- **DT_ACCEPT_INVALID** by sub-reason: `mixed-basic-extended` 6, `syntax` 3
- **DT_LEAP_POLICY** by sub-reason: `real` 38, `nonreal` 30
- **DT_REJECT_RFC3339** by sub-reason: `frac>9` 1081, `frac>9,space-sep` 540, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `frac>9,leap-second` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-00037 input="2024-02-29T23:59:59.1234567890Z" got="err:RangeError: invalid RFC 9557 string: 2024-02-29T23:59:59.1234567890Z" expected={"epoch_ns": "1709251199123456789", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00038 input="2024-02-29T23:59:59.9999999999Z" got="err:RangeError: invalid RFC 9557 string: 2024-02-29T23:59:59.9999999999Z" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00039 input="2024-02-29T23:59:59.0000000000Z" got="err:RangeError: invalid RFC 9557 string: 2024-02-29T23:59:59.0000000000Z" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00040 input="2024-02-29T23:59:59.5000000000Z" got="err:RangeError: invalid RFC 9557 string: 2024-02-29T23:59:59.5000000000Z" expected={"epoch_ns": "1709251199500000000", "offset_s": 0}

## numpy-datetime64

- version: numpy 2.5.5 datetime64(str) (no tz support: offset_s always null)
- tested: {'dt': 10024}
- runtime: 0.3 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 48, `mixed-basic-extended` 3
- **DT_OFFSET_POLICY** by sub-reason: `minus-zero-reported-as-null` 590
- **DT_REJECT_RFC3339** by sub-reason: `core` 1852, `frac>9` 600, `year-0000` 370, `space-sep` 185, `frac>9,year-0000` 120, `leap-second` 63, `frac>9,space-sep` 60, `space-sep,year-0000` 37, `frac>9,space-sep,year-0000` 12, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1
- **DT_WRONG_INSTANT** by sub-reason: `offset` 4808, `epoch` 1156

Examples (serious/minor):

  - `DT_WRONG_INSTANT` [serious] dt-00000 input="2024-02-29T23:59:59Z" got="{\"epoch_ns\": \"1709251199000000000\", \"offset_s\": null, \"frac_digits_kept\": 0}" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-00001 input="2024-02-29T23:59:59.1Z" got="{\"epoch_ns\": \"1709251199100000000\", \"offset_s\": null, \"frac_digits_kept\": 1}" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-00002 input="2024-02-29T23:59:59.9Z" got="{\"epoch_ns\": \"1709251199900000000\", \"offset_s\": null, \"frac_digits_kept\": 1}" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-00003 input="2024-02-29T23:59:59.0Z" got="{\"epoch_ns\": \"1709251199000000000\", \"offset_s\": null, \"frac_digits_kept\": 1}" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:ValueError: Error parsing datetime string \"2024-02-29T23:59:59z\" at position 19" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:ValueError: Error parsing datetime string \"2024-02-29T23:59:59.1z\" at position 21" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:ValueError: Error parsing datetime string \"2024-02-29T23:59:59.9z\" at position 21" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:ValueError: Error parsing datetime string \"2024-02-29T23:59:59.0z\" at position 21" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}

## pandas-c

- version: pandas 3.1.2 read_csv(engine='c', header=None, dtype=str, keep_default_na=False, na_filter=False)
- tested: {'csv': 2820}
- runtime: 5.1 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 230, `bare-cr` 97, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `mixed-eol,ragged,trailing-linebreak` 73, `mixed-eol,no-final-linebreak,ragged` 69, `ragged,trailing-linebreak` 44, `no-final-linebreak,ragged` 44, `bare-cr` 10, `mixed-eol,non-ascii,ragged,trailing-linebreak` 8, `mixed-eol,no-final-linebreak,non-ascii,ragged` 8, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `non-ascii,ragged,trailing-linebreak` 4, `no-final-linebreak,non-ascii,ragged` 4, `blank-line,no-final-linebreak,ragged` 4, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 3, `blank-line,mixed-eol,ragged,trailing-linebreak` 2
- **CSV_MISPARSE** by sub-reason: `ragged,trailing-linebreak` 95, `no-final-linebreak,ragged` 93, `mixed-eol,ragged,trailing-linebreak` 86, `mixed-eol,no-final-linebreak,ragged` 84, `non-ascii,ragged,trailing-linebreak` 12, `no-final-linebreak,non-ascii,ragged` 12, `mixed-eol,non-ascii,ragged,trailing-linebreak` 12, `mixed-eol,no-final-linebreak,non-ascii,ragged` 12, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `bom,ragged,trailing-linebreak` 4, `bom,no-final-linebreak,ragged` 4, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 2, `header-schema-only,no-final-linebreak,ragged` 1, `blank-line,mixed-eol,ragged,trailing-blank-line,trailing-linebreak` 1
- **CSV_REJECT_VALID** by sub-reason: `blank-line,trailing-blank-line,trailing-linebreak` 9, `blank-line,mixed-eol,trailing-blank-line,trailing-linebreak` 2, `empty-doc,header-schema-only` 1, `bom,empty-doc` 1, `blank-line,bom,trailing-blank-line,trailing-linebreak` 1

Examples (serious/minor):

  - `CSV_REJECT_VALID` [serious] csv-00012 input="\n\n" got="err:EmptyDataError: No columns to parse from file" expected="[[\"\"], [\"\"]]"
  - `CSV_MISPARSE` [serious] csv-00013 input="foo,bar,baz\n1,2" got="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"2\", \"\"]]" expected="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"2\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00015 input="" got="err:EmptyDataError: No columns to parse from file" expected="[]"
  - `CSV_MISPARSE` [serious] csv-00060 input=",a,b\r\na,b,\r\np,q\r\n" got="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\", \"\"]]" expected="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00061 input=",a,b\r\na,b,\r\np,q" got="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\", \"\"]]" expected="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00062 input=",a,b\na,b,\np,q\n" got="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\", \"\"]]" expected="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02437 input="\r\n" got="err:EmptyDataError: No columns to parse from file" expected="[[\"\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02578 input="\n" got="err:EmptyDataError: No columns to parse from file" expected="[[\"\"]]"

## pandas-python

- version: pandas 3.1.2 read_csv(engine='python', header=None, dtype=str, keep_default_na=False, na_filter=False)
- tested: {'csv': 2820}
- runtime: 6.4 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 230, `bare-cr` 97
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `mixed-eol,ragged,trailing-linebreak` 73, `mixed-eol,no-final-linebreak,ragged` 69, `ragged,trailing-linebreak` 44, `no-final-linebreak,ragged` 44, `bare-cr` 10, `mixed-eol,non-ascii,ragged,trailing-linebreak` 8, `mixed-eol,no-final-linebreak,non-ascii,ragged` 8, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `non-ascii,ragged,trailing-linebreak` 4, `no-final-linebreak,non-ascii,ragged` 4, `blank-line,no-final-linebreak,ragged` 4, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 3, `blank-line,mixed-eol,ragged,trailing-linebreak` 2
- **CSV_MISPARSE** by sub-reason: `ragged,trailing-linebreak` 95, `no-final-linebreak,ragged` 93, `mixed-eol,ragged,trailing-linebreak` 86, `mixed-eol,no-final-linebreak,ragged` 84, `no-final-linebreak` 32, `trailing-linebreak` 31, `mixed-eol,trailing-linebreak` 15, `mixed-eol,no-final-linebreak` 13, `non-ascii,ragged,trailing-linebreak` 12, `no-final-linebreak,non-ascii,ragged` 12, `mixed-eol,non-ascii,ragged,trailing-linebreak` 12, `mixed-eol,no-final-linebreak,non-ascii,ragged` 12, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `bom,ragged,trailing-linebreak` 4
- **CSV_REJECT_VALID** by sub-reason: `blank-line,trailing-blank-line,trailing-linebreak` 9, `trailing-linebreak` 6, `no-final-linebreak` 6, `blank-line,mixed-eol,trailing-blank-line,trailing-linebreak` 2, `empty-doc,header-schema-only` 1, `mixed-eol,trailing-linebreak` 1, `mixed-eol,no-final-linebreak` 1, `non-ascii,trailing-linebreak` 1

Examples (serious/minor):

  - `CSV_REJECT_VALID` [serious] csv-00012 input="\n\n" got="err:EmptyDataError: No columns to parse from file" expected="[[\"\"], [\"\"]]"
  - `CSV_MISPARSE` [serious] csv-00013 input="foo,bar,baz\n1,2" got="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"2\", \"\"]]" expected="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"2\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00015 input="" got="err:EmptyDataError: No columns to parse from file" expected="[]"
  - `CSV_MISPARSE` [serious] csv-00060 input=",a,b\r\na,b,\r\np,q\r\n" got="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\", \"\"]]" expected="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00061 input=",a,b\r\na,b,\r\np,q" got="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\", \"\"]]" expected="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00062 input=",a,b\na,b,\np,q\n" got="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\", \"\"]]" expected="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02437 input="\r\n" got="err:EmptyDataError: No columns to parse from file" expected="[[\"\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02443 input="\"\"\r\n" got="err:EmptyDataError: No columns to parse from file" expected="[[\"\"]]"

## pandas-timestamp

- version: pandas 3.1.2 Timestamp(str)
- tested: {'dt': 10024}
- runtime: 1.1 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 150, `offset-range` 48, `mixed-basic-extended` 6
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 662
- **DT_REJECT_RFC3339** by sub-reason: `year-0000` 466, `frac>9,year-0000` 216, `core` 159, `frac>9` 156, `space-sep,year-0000` 133, `frac>9,space-sep,year-0000` 108, `space-sep` 102, `frac>9,space-sep` 102, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-03994 input="0000-01-01T00:00:00.1234567Z" got="err:OutOfBoundsDatetime: Out of bounds nanosecond timestamp: 0-01-01 00:00:00" expected={"epoch_ns": "-62167219199876543300", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03995 input="0000-01-01T00:00:00.9999999Z" got="err:OutOfBoundsDatetime: Out of bounds nanosecond timestamp: 0-01-01 00:00:00" expected={"epoch_ns": "-62167219199000000100", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03996 input="0000-01-01T00:00:00.0000000Z" got="err:OutOfBoundsDatetime: Out of bounds nanosecond timestamp: 0-01-01 00:00:00" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-03997 input="0000-01-01T00:00:00.5000000Z" got="err:OutOfBoundsDatetime: Out of bounds nanosecond timestamp: 0-01-01 00:00:00" expected={"epoch_ns": "-62167219199500000000", "offset_s": 0}

## pendulum-parse

- version: pendulum 3.3.0 parse (defaults: strict=True, tz=UTC)
- tested: {'dt': 10024}
- runtime: 0.4 s

- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 48, `mixed-basic-extended` 4, `syntax` 2, `impossible-date` 1
- **DT_OFFSET_POLICY** by sub-reason: `naive-reported-as-utc` 53
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 966
- **DT_REJECT_RFC3339** by sub-reason: `core` 1850, `year-0000` 693, `frac>9` 600, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `space-sep` 185, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `frac>9,space-sep` 60, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:ParserError: Unable to parse string [2024-02-29T23:59:59z]" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:ParserError: Unable to parse string [2024-02-29T23:59:59.1z]" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:ParserError: Unable to parse string [2024-02-29T23:59:59.9z]" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:ParserError: Unable to parse string [2024-02-29T23:59:59.0z]" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-09164 input="2024-W00-1" got="{\"epoch_ns\": \"1703462400000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"

## php-date_create

- version: php-date_create (php 8.5.8, ext/date 8.5.8)
- tested: {'dt': 10024}
- runtime: 0.2 s

- **DT_ACCEPT_INVALID** by sub-reason: `impossible-date` 291, `syntax` 171, `offset-range` 12, `hour-range` 8, `mixed-basic-extended` 6
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 1951
- **DT_WRONG_INSTANT** by sub-reason: `epoch` 3

Examples (serious/minor):

  - `DT_ACCEPT_INVALID` [serious] dt-08240 input="1900-01-00T00:00:00Z" got="{\"epoch_ns\": \"-2209075200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08243 input="1900-02-29T00:00:00Z" got="{\"epoch_ns\": \"-2203891200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08244 input="1900-02-00T00:00:00Z" got="{\"epoch_ns\": \"-2206396800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08248 input="1900-03-00T00:00:00Z" got="{\"epoch_ns\": \"-2203977600000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_WRONG_INSTANT` [serious] dt-09179 input="2024" got="{\"epoch_ns\": \"1796675040000000000\", \"offset_s\": null, \"frac_digits_kept\": 0}" expected={"epoch_ns": "1704067200000000000", "offset_s": null}
  - `DT_WRONG_INSTANT` [serious] dt-09184 input="2024-02-29T23:59.5Z" got="{\"epoch_ns\": \"1709251145000000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "1709251170000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-09682 input="2016-12-31T23:59.60Z" got="{\"epoch_ns\": \"1483228800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 2}" expected={"epoch_ns": "1483228776000000000", "offset_s": 0}

## php-fgetcsv

- version: php-fgetcsv (php 8.5.8)
- tested: {'csv': 2820}
- runtime: 2.1 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 236, `bare-cr` 9, `unterminated-quote` 6, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 202, `bom,trailing-linebreak` 31, `bom,no-final-linebreak` 31, `bare-cr,non-ascii` 24, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bom` 6, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5

## php-fromformat-rfc3339

- version: php-fromformat-rfc3339 (php 8.5.8, ext/date 8.5.8)
- tested: {'dt': 10024}
- runtime: 0.2 s

- **DT_ACCEPT_INVALID** by sub-reason: `impossible-date` 378, `offset-range` 70, `syntax` 57, `hour-range` 41, `minute-range` 12, `second-range` 7, `mixed-basic-extended` 3
- **DT_REJECT_RFC3339** by sub-reason: `core` 3317, `space-sep` 1665, `frac>9` 1081, `year-0000` 657, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `leap-second` 4, `leap-second,space-sep` 1, `frac>9,leap-second` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00001 input="2024-02-29T23:59:59.1Z" got="err:false: 19: Trailing data" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00002 input="2024-02-29T23:59:59.9Z" got="err:false: 19: Trailing data" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00003 input="2024-02-29T23:59:59.0Z" got="err:false: 19: Trailing data" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00004 input="2024-02-29T23:59:59.5Z" got="err:false: 19: Trailing data" expected={"epoch_ns": "1709251199500000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-08239 input="1900-01-32T00:00:00Z" got="{\"epoch_ns\": \"-2206310400000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08240 input="1900-01-00T00:00:00Z" got="{\"epoch_ns\": \"-2209075200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08243 input="1900-02-29T00:00:00Z" got="{\"epoch_ns\": \"-2203891200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08244 input="1900-02-00T00:00:00Z" got="{\"epoch_ns\": \"-2206396800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"

## php-fromformat-rfc3339-ext

- version: php-fromformat-rfc3339-ext (php 8.5.8, ext/date 8.5.8)
- tested: {'dt': 10024}
- runtime: 0.2 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 27, `impossible-date` 8, `hour-range` 2, `offset-range` 2, `minute-range` 2, `second-range` 1
- **DT_REJECT_RFC3339** by sub-reason: `core` 3432, `space-sep` 1665, `frac>9` 1081, `year-0000` 585, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `leap-second` 62, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00000 input="2024-02-29T23:59:59Z" got="err:false: 19: A three digit millisecond could not be found; 20: Not enough data available to satisfy format" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00013 input="2024-02-29T23:59:59.1234Z" got="err:false: 23: The timezone could not be found in the database" expected={"epoch_ns": "1709251199123400000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00014 input="2024-02-29T23:59:59.9999Z" got="err:false: 23: The timezone could not be found in the database" expected={"epoch_ns": "1709251199999900000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00015 input="2024-02-29T23:59:59.0000Z" got="err:false: 23: The timezone could not be found in the database" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-09195 input="2024-02-29T24:00:00.5Z" got="{\"epoch_ns\": \"1709251200500000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected="invalid:hour-range"
  - `DT_ACCEPT_INVALID` [serious] dt-09334 input="2042-02-29T23:59:59.123+05:30" got="{\"epoch_ns\": \"2277311399123000000\", \"offset_s\": 19800, \"frac_digits_kept\": 3}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-09372 input="2024-20-29T23:59:59.123+05:30" got="{\"epoch_ns\": \"1756492199123000000\", \"offset_s\": 19800, \"frac_digits_kept\": 3}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-09423 input="2024-02-29T23:59:95.123+05:30" got="{\"epoch_ns\": \"1709231435123000000\", \"offset_s\": 19800, \"frac_digits_kept\": 3}" expected="invalid:second-range"

## php-str_getcsv

- version: php-str_getcsv (php 8.5.8)
- tested: {'csv': 2820}
- runtime: 1.3 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 242, `bare-cr` 235, `unterminated-quote` 6, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 6, `blank-line,trailing-blank-line,trailing-linebreak` 3, `bom,trailing-linebreak` 3, `bom,no-final-linebreak` 3, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 2, `empty-doc,header-schema-only` 1, `bom,empty-doc` 1, `blank-line,bom,trailing-blank-line,trailing-linebreak` 1, `blank-line,ragged,trailing-linebreak` 1
- **CSV_MISPARSE** by sub-reason: `no-final-linebreak` 374, `trailing-linebreak` 370, `mixed-eol,trailing-linebreak` 183, `mixed-eol,no-final-linebreak` 165, `mixed-eol,ragged,trailing-linebreak` 159, `mixed-eol,no-final-linebreak,ragged` 153, `ragged,trailing-linebreak` 139, `no-final-linebreak,ragged` 137, `no-final-linebreak,non-ascii` 114, `non-ascii,trailing-linebreak` 112, `mixed-eol,non-ascii,trailing-linebreak` 56, `mixed-eol,no-final-linebreak,non-ascii` 54, `bom,trailing-linebreak` 28, `bom,no-final-linebreak` 28, `mixed-eol,non-ascii,ragged,trailing-linebreak` 20

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-00000 input="first,last,address,city,zip\nJohn,Doe,120 any st.,\"Anytown, WW\",08123" got="[[\"first\", \"last\", \"address\", \"city\", \"zip\\nJohn\", \"Doe\", \"120 any st.\", \"Anytown, WW\", \"08123\"]]" expected="[[\"first\", \"last\", \"address\", \"city\", \"zip\"], [\"John\", \"Doe\", \"120 any st.\", \"Anytown, WW\", \"08123\"
  - `CSV_MISPARSE` [serious] csv-00001 input="a,b,c\n1,\"\",\"\"\n2,3,4" got="[[\"a\", \"b\", \"c\\n1\", \"\", \"\\n2\", \"3\", \"4\"]]" expected="[[\"a\", \"b\", \"c\"], [\"1\", \"\", \"\"], [\"2\", \"3\", \"4\"]]"
  - `CSV_MISPARSE` [serious] csv-00002 input="a,b,c\r\n1,\"\",\"\"\r\n2,3,4" got="[[\"a\", \"b\", \"c\\r\\n1\", \"\", \"\\r\\n2\", \"3\", \"4\"]]" expected="[[\"a\", \"b\", \"c\"], [\"1\", \"\", \"\"], [\"2\", \"3\", \"4\"]]"
  - `CSV_MISPARSE` [serious] csv-00003 input="a,b\n1,\"ha \"\"ha\"\" ha\"\n3,4\n" got="[[\"a\", \"b\\n1\", \"ha \\\"ha\\\" ha\\n3\", \"4\"]]" expected="[[\"a\", \"b\"], [\"1\", \"ha \\\"ha\\\" ha\"], [\"3\", \"4\"]]"

## polars

- version: polars 2.2.0 read_csv(has_header=False, infer_schema=False)
- tested: {'csv': 2820}
- runtime: 4.6 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-cr` 25, `bare-quote` 14, `unterminated-quote` 1, `chars-after-closing-quote` 1
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 167, `mixed-eol,ragged,trailing-linebreak` 73, `mixed-eol,no-final-linebreak,ragged` 69, `ragged,trailing-linebreak` 44, `no-final-linebreak,ragged` 44, `bare-cr,non-ascii` 24, `mixed-eol,non-ascii,ragged,trailing-linebreak` 8, `mixed-eol,no-final-linebreak,non-ascii,ragged` 8, `bare-cr,bom` 6, `non-ascii,ragged,trailing-linebreak` 4, `no-final-linebreak,non-ascii,ragged` 4, `blank-line,ragged,trailing-linebreak` 3, `blank-line,no-final-linebreak,ragged` 2, `header-schema-only,no-final-linebreak,ragged` 1, `blank-line,mixed-eol,ragged,trailing-linebreak` 1
- **CSV_MISPARSE** by sub-reason: `ragged,trailing-linebreak` 95, `no-final-linebreak,ragged` 93, `mixed-eol,ragged,trailing-linebreak` 86, `mixed-eol,no-final-linebreak,ragged` 84, `non-ascii,ragged,trailing-linebreak` 12, `no-final-linebreak,non-ascii,ragged` 12, `mixed-eol,non-ascii,ragged,trailing-linebreak` 12, `mixed-eol,no-final-linebreak,non-ascii,ragged` 12, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5, `bom,ragged,trailing-linebreak` 4, `bom,no-final-linebreak,ragged` 4, `blank-line,ragged,trailing-linebreak` 2, `blank-line,no-final-linebreak,ragged` 2
- **CSV_REJECT_VALID** by sub-reason: `empty-doc,header-schema-only` 1, `bom,empty-doc` 1

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-00013 input="foo,bar,baz\n1,2" got="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"2\", \"\"]]" expected="[[\"foo\", \"bar\", \"baz\"], [\"1\", \"2\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00015 input="" got="err:NoDataError: empty CSV" expected="[]"
  - `CSV_MISPARSE` [serious] csv-00060 input=",a,b\r\na,b,\r\np,q\r\n" got="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\", \"\"]]" expected="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00061 input=",a,b\r\na,b,\r\np,q" got="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\", \"\"]]" expected="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\"]]"
  - `CSV_MISPARSE` [serious] csv-00062 input=",a,b\na,b,\np,q\n" got="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\", \"\"]]" expected="[[\"\", \"a\", \"b\"], [\"a\", \"b\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02783 input="﻿" got="err:NoDataError: empty CSV" expected="[]"

## py-csv

- version: CPython 3.14.6 csv.reader (excel dialect defaults)
- tested: {'csv': 2820}
- runtime: 1.1 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 236, `bare-cr` 9, `unterminated-quote` 6, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 202, `bom,trailing-linebreak` 31, `bom,no-final-linebreak` 31, `bare-cr,non-ascii` 24, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bom` 6, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5
- **CSV_REJECT_VALID** by sub-reason: `trailing-linebreak` 2, `non-ascii,trailing-linebreak` 1

Examples (serious/minor):

  - `CSV_REJECT_VALID` [serious] csv-02813 input="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx got="err:Error: field larger than field limit (131072)" expected="[[\"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
  - `CSV_REJECT_VALID` [serious] csv-02814 input="\"qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq got="err:Error: field larger than field limit (131072)" expected="[[\"qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq
  - `CSV_REJECT_VALID` [serious] csv-02815 input="\"é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂 got="err:Error: field larger than field limit (131072)" expected="[[\"é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é

## py-fromisoformat

- version: CPython 3.14.6 datetime.fromisoformat
- tested: {'dt': 10024}
- runtime: 0.2 s

- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 48, `syntax` 28, `mixed-basic-extended` 6
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 1446
- **DT_REJECT_RFC3339** by sub-reason: `year-0000` 693, `core` 370, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `space-sep` 185, `frac>9` 120, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `frac>9,space-sep` 60, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:ValueError: Invalid isoformat string: '2024-02-29T23:59:59z'" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:ValueError: Invalid isoformat string: '2024-02-29T23:59:59.1z'" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:ValueError: Invalid isoformat string: '2024-02-29T23:59:59.9z'" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:ValueError: Invalid isoformat string: '2024-02-29T23:59:59.0z'" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}

## python-stdlib

- version: CPython 3.14.6 csv(excel dialect, defaults) + datetime.fromisoformat
- tested: {'csv': 2820, 'dt': 10024}
- runtime: 1.4 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 236, `bare-cr` 9, `unterminated-quote` 6, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 202, `bom,trailing-linebreak` 31, `bom,no-final-linebreak` 31, `bare-cr,non-ascii` 24, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bom` 6, `bare-cr,bom` 6, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5
- **CSV_REJECT_VALID** by sub-reason: `trailing-linebreak` 2, `non-ascii,trailing-linebreak` 1
- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 48, `syntax` 28, `mixed-basic-extended` 6
- **DT_PRECISION_LOSS** by sub-reason: `sub-second` 1446
- **DT_REJECT_RFC3339** by sub-reason: `year-0000` 693, `core` 370, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `space-sep` 185, `frac>9` 120, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `frac>9,space-sep` 60, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `CSV_REJECT_VALID` [serious] csv-02813 input="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx got="err:Error: field larger than field limit (131072)" expected="[[\"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
  - `CSV_REJECT_VALID` [serious] csv-02814 input="\"qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq got="err:Error: field larger than field limit (131072)" expected="[[\"qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq
  - `CSV_REJECT_VALID` [serious] csv-02815 input="\"é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂 got="err:Error: field larger than field limit (131072)" expected="[[\"é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é日🙂é
  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:ValueError: Invalid isoformat string: '2024-02-29T23:59:59z'" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:ValueError: Invalid isoformat string: '2024-02-29T23:59:59.1z'" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:ValueError: Invalid isoformat string: '2024-02-29T23:59:59.9z'" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:ValueError: Invalid isoformat string: '2024-02-29T23:59:59.0z'" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}

## ruby-csv

- version: ruby-csv (ruby 3.4.10p104, csv 3.3.5)
- tested: {'csv': 2820}
- runtime: 3.0 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-cr` 3
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `mixed-eol,ragged,trailing-linebreak` 159, `mixed-eol,no-final-linebreak,ragged` 153, `bom,trailing-linebreak` 27, `bom,no-final-linebreak` 27, `mixed-eol,non-ascii,ragged,trailing-linebreak` 20, `mixed-eol,no-final-linebreak,non-ascii,ragged` 20, `ragged,trailing-linebreak` 12, `no-final-linebreak,ragged` 12, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5, `blank-line,ragged,trailing-blank-line,trailing-linebreak` 5
- **CSV_REJECT_VALID** by sub-reason: `mixed-eol,trailing-linebreak` 183, `mixed-eol,no-final-linebreak` 165, `trailing-linebreak` 95, `no-final-linebreak` 92, `mixed-eol,non-ascii,trailing-linebreak` 56, `mixed-eol,no-final-linebreak,non-ascii` 54, `non-ascii,trailing-linebreak` 16, `no-final-linebreak,non-ascii` 16, `bom,mixed-eol,trailing-linebreak` 14, `bom,mixed-eol,no-final-linebreak` 13, `bom,trailing-linebreak` 4, `bom,no-final-linebreak` 4, `bom,mixed-eol,non-ascii,trailing-linebreak` 2, `bom,mixed-eol,no-final-linebreak,non-ascii` 2, `blank-line,mixed-eol,trailing-blank-line,trailing-linebreak` 2

Examples (serious/minor):

  - `CSV_REJECT_VALID` [serious] csv-00040 input=",\r\n,\np,q\r\n" got="err:CSV::MalformedCSVError: New line must be <\"\\r\\n\"> not <\"\\n\"> in line 2." expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00041 input=",\r\n,\np,q" got="err:CSV::MalformedCSVError: New line must be <\"\\r\\n\"> not <\"\\n\"> in line 2." expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00046 input=",\"\"\r\n\"\",\np,q\r\n" got="err:CSV::MalformedCSVError: New line must be <\"\\r\\n\"> not <\"\\n\"> in line 2." expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"
  - `CSV_REJECT_VALID` [serious] csv-00047 input=",\"\"\r\n\"\",\np,q" got="err:CSV::MalformedCSVError: New line must be <\"\\r\\n\"> not <\"\\n\"> in line 2." expected="[[\"\", \"\"], [\"\", \"\"], [\"p\", \"q\"]]"

## ruby-datetime-iso8601

- version: ruby-datetime-iso8601 (ruby 3.4.10p104, date 3.4.1)
- tested: {'dt': 10024}
- runtime: 0.3 s

- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 72, `syntax` 64, `mixed-basic-extended` 3, `hour-range` 1, `impossible-date` 1
- **DT_LEAP_POLICY** by sub-reason: `real` 38, `nonreal` 30
- **DT_OFFSET_POLICY** by sub-reason: `naive-reported-as-utc` 55
- **DT_REJECT_RFC3339** by sub-reason: `space-sep` 1665, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,space-sep,year-0000` 108, `leap-second,space-sep` 1, `core` 1
- **DT_WRONG_INSTANT** by sub-reason: `epoch` 974

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-00882 input="2024-02-29 23:59:59Z" got="err:Date::Error: invalid date" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00883 input="2024-02-29 23:59:59.1Z" got="err:Date::Error: invalid date" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00884 input="2024-02-29 23:59:59.9Z" got="err:Date::Error: invalid date" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00885 input="2024-02-29 23:59:59.0Z" got="err:Date::Error: invalid date" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-03969 input="0000-01-01T00:00:00Z" got="{\"epoch_ns\": \"-62167392000000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-03970 input="0000-01-01T00:00:00.1Z" got="{\"epoch_ns\": \"-62167391999900000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219199900000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-03971 input="0000-01-01T00:00:00.9Z" got="{\"epoch_ns\": \"-62167391999100000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219199100000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-03972 input="0000-01-01T00:00:00.0Z" got="{\"epoch_ns\": \"-62167392000000000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected={"epoch_ns": "-62167219200000000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-09195 input="2024-02-29T24:00:00.5Z" got="{\"epoch_ns\": \"1709251200500000000\", \"offset_s\": 0, \"frac_digits_kept\": 1}" expected="invalid:hour-range"
  - `DT_ACCEPT_INVALID` [serious] dt-09603 input="0200-02-29T12:00:00-08:00" got="{\"epoch_ns\": \"-55850702400000000000\", \"offset_s\": -28800, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"

## ruby-time-iso8601

- version: ruby-time-iso8601 (ruby 3.4.10p104, time 0.4.1)
- tested: {'dt': 10024}
- runtime: 0.4 s

- **DT_ACCEPT_INVALID** by sub-reason: `impossible-date` 99, `syntax` 61, `offset-range` 48, `hour-range` 3, `mixed-basic-extended` 3, `minute-range` 2
- **DT_REJECT_RFC3339** by sub-reason: `space-sep` 1665, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,space-sep,year-0000` 108, `leap-second,space-sep` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-00882 input="2024-02-29 23:59:59Z" got="err:ArgumentError: invalid xmlschema format: \"2024-02-29 23:59:59Z\"" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00883 input="2024-02-29 23:59:59.1Z" got="err:ArgumentError: invalid xmlschema format: \"2024-02-29 23:59:59.1Z\"" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00884 input="2024-02-29 23:59:59.9Z" got="err:ArgumentError: invalid xmlschema format: \"2024-02-29 23:59:59.9Z\"" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00885 input="2024-02-29 23:59:59.0Z" got="err:ArgumentError: invalid xmlschema format: \"2024-02-29 23:59:59.0Z\"" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-08243 input="1900-02-29T00:00:00Z" got="{\"epoch_ns\": \"-2203891200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08251 input="1900-04-31T00:00:00Z" got="{\"epoch_ns\": \"-2198620800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08259 input="1900-06-31T00:00:00Z" got="{\"epoch_ns\": \"-2193350400000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08271 input="1900-09-31T00:00:00Z" got="{\"epoch_ns\": \"-2185401600000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"

## ruby-time-new

- version: ruby-time-new (ruby 3.4.10p104, time 0.4.1)
- tested: {'dt': 10024}
- runtime: 0.2 s

- **DT_ACCEPT_INVALID** by sub-reason: `impossible-date` 99, `syntax` 48, `mixed-basic-extended` 3, `hour-range` 1
- **DT_REJECT_RFC3339** by sub-reason: `core` 1850, `frac>9` 600, `year-0000` 370, `space-sep` 185, `frac>9,year-0000` 120, `frac>9,space-sep` 60, `space-sep,year-0000` 37, `frac>9,space-sep,year-0000` 12, `leap-second` 3
- **DT_WRONG_INSTANT** by sub-reason: `epoch` 2

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:ArgumentError: \"+HH:MM\", \"-HH:MM\", \"UTC\" or \"A\"..\"I\",\"K\"..\"Z\" expected for utc_offset: z" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00050 input="2024-02-29T23:59:59.1z" got="err:ArgumentError: \"+HH:MM\", \"-HH:MM\", \"UTC\" or \"A\"..\"I\",\"K\"..\"Z\" expected for utc_offset: z" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00051 input="2024-02-29T23:59:59.9z" got="err:ArgumentError: \"+HH:MM\", \"-HH:MM\", \"UTC\" or \"A\"..\"I\",\"K\"..\"Z\" expected for utc_offset: z" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00052 input="2024-02-29T23:59:59.0z" got="err:ArgumentError: \"+HH:MM\", \"-HH:MM\", \"UTC\" or \"A\"..\"I\",\"K\"..\"Z\" expected for utc_offset: z" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_ACCEPT_INVALID` [serious] dt-08243 input="1900-02-29T00:00:00Z" got="{\"epoch_ns\": \"-2203891200000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08251 input="1900-04-31T00:00:00Z" got="{\"epoch_ns\": \"-2198620800000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08259 input="1900-06-31T00:00:00Z" got="{\"epoch_ns\": \"-2193350400000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_ACCEPT_INVALID` [serious] dt-08271 input="1900-09-31T00:00:00Z" got="{\"epoch_ns\": \"-2185401600000000000\", \"offset_s\": 0, \"frac_digits_kept\": 0}" expected="invalid:impossible-date"
  - `DT_WRONG_INSTANT` [serious] dt-09150 input="20240229" got="{\"epoch_ns\": \"638657767843200000000000\", \"offset_s\": null, \"frac_digits_kept\": 0}" expected={"epoch_ns": "1709164800000000000", "offset_s": null}
  - `DT_WRONG_INSTANT` [serious] dt-09152 input="2024060" got="{\"epoch_ns\": \"63810997084800000000000\", \"offset_s\": null, \"frac_digits_kept\": 0}" expected={"epoch_ns": "1709164800000000000", "offset_s": null}

## rust-chrono-iso

- version: Rust chrono 0.4.45 DateTime::parse_from_str("%+")
- tested: {'dt': 10024}
- runtime: 0.1 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 72, `mixed-basic-extended` 3

## rust-chrono-rfc3339

- version: Rust chrono 0.4.45 DateTime::parse_from_rfc3339
- tested: {'dt': 10024}
- runtime: 0.1 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 1

## rust-csv

- version: Rust csv 1.4.0 (csv-core 0.1.13) ReaderBuilder default + has_headers(false)
- tested: {'csv': 2820}
- runtime: 1.2 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 200, `unterminated-quote` 5, `chars-after-closing-quote` 4, `bare-cr` 3
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `mixed-eol,ragged,trailing-linebreak` 159, `mixed-eol,no-final-linebreak,ragged` 153, `ragged,trailing-linebreak` 139, `no-final-linebreak,ragged` 137, `mixed-eol,non-ascii,ragged,trailing-linebreak` 20, `mixed-eol,no-final-linebreak,non-ascii,ragged` 20, `non-ascii,ragged,trailing-linebreak` 16, `no-final-linebreak,non-ascii,ragged` 16, `blank-line,trailing-blank-line,trailing-linebreak` 10, `bare-cr` 10, `bom,mixed-eol,ragged,trailing-linebreak` 5, `bom,mixed-eol,no-final-linebreak,ragged` 5, `blank-line,trailing-linebreak` 5, `blank-line,no-final-linebreak` 5, `blank-line,ragged,trailing-linebreak` 5

## rust-jiff-timestamp

- version: Rust jiff 1.1.0 Timestamp::from_str
- tested: {'dt': 10024}
- runtime: 0.1 s

- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 12, `mixed-basic-extended` 6, `syntax` 3
- **DT_LEAP_POLICY** by sub-reason: `real` 38, `nonreal` 29
- **DT_REJECT_RFC3339** by sub-reason: `frac>9` 1081, `core` 667, `frac>9,space-sep` 540, `space-sep` 333, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `frac>9,leap-second` 1, `leap-second` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-00037 input="2024-02-29T23:59:59.1234567890Z" got="err:parsed value '2024-02-29T23:59:59.123456789', but unparsed input \"0Z\" remains (expected no unparsed input)" expected={"epoch_ns": "1709251199123456789", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00038 input="2024-02-29T23:59:59.9999999999Z" got="err:parsed value '2024-02-29T23:59:59.999999999', but unparsed input \"9Z\" remains (expected no unparsed input)" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00039 input="2024-02-29T23:59:59.0000000000Z" got="err:parsed value '2024-02-29T23:59:59', but unparsed input \"0Z\" remains (expected no unparsed input)" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00040 input="2024-02-29T23:59:59.5000000000Z" got="err:parsed value '2024-02-29T23:59:59.5', but unparsed input \"0Z\" remains (expected no unparsed input)" expected={"epoch_ns": "1709251199500000000", "offset_s": 0}

## rust-jiff-zoned

- version: Rust jiff 1.1.0 ZonedDateTime::from_str
- tested: {'dt': 10024}
- runtime: 0.1 s

- **DT_REJECT_RFC3339** by sub-reason: `core` 3992, `space-sep` 1665, `frac>9` 1081, `year-0000` 693, `frac>9,space-sep` 540, `space-sep,year-0000` 333, `frac>9,year-0000` 216, `frac>9,space-sep,year-0000` 108, `leap-second` 63, `leap-second,space-sep` 1, `frac>9,leap-second` 1, `leap-second,year-0000` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [serious] dt-00000 input="2024-02-29T23:59:59Z" got="err:failed to find time zone annotation in square brackets, which is required for parsing a zoned datetime" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00001 input="2024-02-29T23:59:59.1Z" got="err:failed to find time zone annotation in square brackets, which is required for parsing a zoned datetime" expected={"epoch_ns": "1709251199100000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00002 input="2024-02-29T23:59:59.9Z" got="err:failed to find time zone annotation in square brackets, which is required for parsing a zoned datetime" expected={"epoch_ns": "1709251199900000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00003 input="2024-02-29T23:59:59.0Z" got="err:failed to find time zone annotation in square brackets, which is required for parsing a zoned datetime" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}

## rust-time-iso8601

- version: Rust time 0.3.55 OffsetDateTime::parse(Iso8601::DEFAULT)
- tested: {'dt': 10024}
- runtime: 0.1 s

- **DT_ACCEPT_INVALID** by sub-reason: `offset-range` 12, `syntax` 4, `mixed-basic-extended` 3
- **DT_LEAP_POLICY** by sub-reason: `real` 35, `nonreal` 18
- **DT_REJECT_RFC3339** by sub-reason: `core` 1850, `space-sep` 1665, `frac>9` 720, `frac>9,space-sep` 540, `year-0000` 370, `space-sep,year-0000` 333, `frac>9,year-0000` 144, `frac>9,space-sep,year-0000` 108, `leap-second` 15, `leap-second,space-sep` 1
- **DT_WRONG_INSTANT** by sub-reason: `epoch` 1

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-00038 input="2024-02-29T23:59:59.9999999999Z" got="err:unexpected trailing characters; the end of input was expected" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00042 input="2024-02-29T23:59:59.99999999999Z" got="err:unexpected trailing characters; the end of input was expected" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-00046 input="2024-02-29T23:59:59.999999999999Z" got="err:unexpected trailing characters; the end of input was expected" expected={"epoch_ns": "1709251199999999999", "offset_s": 0}
  - `DT_REJECT_RFC3339` [serious] dt-00049 input="2024-02-29T23:59:59z" got="err:unexpected trailing characters; the end of input was expected" expected={"epoch_ns": "1709251199000000000", "offset_s": 0}
  - `DT_WRONG_INSTANT` [serious] dt-09186 input="2024-02-29T23:59,333Z" got="{\"epoch_ns\": \"1709251159979999999\", \"frac_digits_kept\": 3, \"offset_s\": 0}" expected={"epoch_ns": "1709251159980000000", "offset_s": 0}

## rust-time-rfc3339

- version: Rust time 0.3.55 OffsetDateTime::parse(Rfc3339)
- tested: {'dt': 10024}
- runtime: 0.1 s

- **DT_ACCEPT_INVALID** by sub-reason: `syntax` 13
- **DT_LEAP_POLICY** by sub-reason: `real` 37, `nonreal` 17
- **DT_REJECT_RFC3339** by sub-reason: `leap-second` 12

Examples (serious/minor):

  - `DT_REJECT_RFC3339` [minor] dt-09025 input="2024-01-15T00:00:60Z" got="err:second was not in range" expected={"epoch_ns": "1705276860000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09029 input="2024-01-15T00:59:60Z" got="err:second was not in range" expected={"epoch_ns": "1705280400000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09037 input="2024-01-15T23:00:60Z" got="err:second was not in range" expected={"epoch_ns": "1705359660000000000", "offset_s": 0}
  - `DT_REJECT_RFC3339` [minor] dt-09041 input="2024-01-15T23:59:60Z" got="err:second was not in range" expected={"epoch_ns": "1705363200000000000", "offset_s": 0}

## sqlite3-import

- version: sqlite3-import (sqlite3 CLI 3.53.4)
- tested: {'csv': 2820}
- runtime: 10.5 s

- **CSV_ACCEPT_INVALID** by sub-reason: `bare-quote` 242, `bare-cr` 8, `unterminated-quote` 6, `chars-after-closing-quote` 4
- **CSV_AMBIGUOUS_DIFF** by sub-reason: `bare-cr` 203, `bare-cr,non-ascii` 24, `bare-cr,bom` 6
- **CSV_MISPARSE** by sub-reason: `control-char,no-final-linebreak` 2
- **CSV_REJECT_VALID** by sub-reason: `trailing-linebreak` 1

Examples (serious/minor):

  - `CSV_MISPARSE` [serious] csv-02790 input="a\u0000b,c" got="[[\"a\", \"c\"]]" expected="[[\"a\\u0000b\", \"c\"]]"
  - `CSV_MISPARSE` [serious] csv-02792 input="\"a\u0000b\"" got="[[\"a\"]]" expected="[[\"a\\u0000b\"]]"
  - `CSV_REJECT_VALID` [serious] csv-02816 input="f0,f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13,f14,f15,f16,f17,f18,f19,f20,f21,f22,f23,f24,f25,f26,f27,f28,f29,f30,f31,f got="err:more than 2000 fields in a record (SQLITE_MAX_COLUMN); sqlite: FILE:1: expected 2000 columns but found 20000 - extr expected="[[\"f0\", \"f1\", \"f2\", \"f3\", \"f4\", \"f5\", \"f6\", \"f7\", \"f8\", \"f9\", \"f10\", \"f11\", \"f12\", \"f13\", \

