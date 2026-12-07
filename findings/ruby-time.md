# Ruby Time.iso8601 / Time.new(String) (KNOWN or fixed upstream)

- **Versions:** ruby 3.4.10, time gem 0.4.1 (bundled). The latest gem is time 0.5.0.
- **Harness impls:** `ruby-time-iso8601` and `ruby-time-new`.
- **Reproducer:** `ruby findings/repro/ruby_time.rb`.

| behaviour | status |
|---|---|
| Feb 30, Apr 31, 1900-02-29 accepted and rolled over (≈100 serious DT_ACCEPT_INVALID per impl) | Documented and intentional. Bug #5988 was rejected. Feature #21307 (accepted at a dev meeting) adds a `strict:` keyword. Class a. |
| `Time.new("2026-02-30T00:00:00Z")` reports `day == 30` while `to_i` is Mar 2 | KNOWN: Bug #22375 (closed 2026-09) |
| `Time.iso8601("2024-02-29T23:95:59+05:30")` accepted as 19:05:59Z; `+00:60`, `+05:99` offsets accepted | Fixed upstream. time 0.5.0 `_xmlschema` delegates to `Time.new(string)`, which raises "min out of range" and rejects these offsets (checked on Ruby 3.4.10). Upgrade note only. |
| `DateTime.iso8601` uses the Julian calendar before 1582-10-15 (974 DT_WRONG_INSTANT, e.g. 0000-01-01 two days off); drops invalid offsets (`+00:60` → +00:00) | Documented (`Date::ITALY` default). Class a. |
| `Time.new("20240229")` gives year 20240229 | Documented: a string of digits is a year. Class a. |
| ruby-csv: 719 CSV_REJECT_VALID on mixed CRLF/LF | Documented `row_sep: :auto`, which detects from the first line. Class a. |
