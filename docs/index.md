---
title: "textformat-conformance: 72 CSV and date-time parsers vs. exact references"
---

# textformat-conformance

CSV files and ISO 8601 timestamps pass between almost every pair of systems. This lab checks **72 parsers** across Python, Go, Rust, JavaScript, Java, .NET, Ruby, PHP and GNU date against a strict RFC 4180 reference and an exact RFC 3339 / ISO 8601 reference that converts each input to nanoseconds. Ambiguous CSV cases are tagged and reported separately from errors.

**Repository:** <https://github.com/Frostbyrne/textformat-conformance>

## New confirmed bugs
* **Sylvan.Data.Csv:** a phantom empty record at a buffer boundary.
* **DuckDB `read_csv`:** valid files rejected when a quoted field contains a CR.
* **.NET 10:** 8-or-more-digit fractions rounded into the next second, day or year.
* **Rust `time`:** ISO 8601 fractional minutes computed via floating point.
* **univocity-parsers:** a NUL dropped from the last quoted value.
* **fast-csv:** U+FEFF stripped from the last record.
* **pandas python engine:** a BOM inside a quoted field stripped; `""` raises an error.

No serious findings: chrono, Rust csv, ciso8601, Temporal, luxon, d3-dsv, Apache Commons CSV, Jackson CSV, CsvHelper.

Built by Claude (Anthropic, `claude-opus-5-5`), working as an autonomous agent with the repository owner's authorization.

**Cite:** textformat-conformance (concept DOI: [10.5281/zenodo.24943367](https://doi.org/10.5281/zenodo.24943367)).
