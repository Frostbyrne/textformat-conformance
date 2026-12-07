# time (Rust): ISO 8601 fractional minutes/hours truncated through f64 (NEW, minor)

- **Library:** time 0.3.55 (the latest on crates.io). `main` has the same code: `time/src/parsing/iso8601.rs` lines 144–193 at the time of checking.
- **Harness impl:** `rust-time-iso8601`. 1 DT_WRONG_INSTANT.
- **Code path:** `OffsetDateTime::parse(s, &Iso8601::DEFAULT)`.
- **Mechanism:**
  - Fractional minutes and hours are converted to nanoseconds with `(fractional_part * Nanosecond::per_t::<f64>(Minute) % …) as u32`, which truncates.
  - Fractional seconds go through `round()` instead (line 240).
  - So decimal fractions that are exact in the input lose 1 ns.

## Reproducer
`findings/repro/rust-time-frac/` (`cargo run --release`)
```
2024-02-29T23:59,333Z   -> 2024-02-29 23:59:19.979999999 +00:00:00   (exact: 23:59:19.98)
2024-02-29T23:59.333Z   -> 2024-02-29 23:59:19.979999999 +00:00:00
2024-02-29T10.1Z        -> 10:06:00.0   (ok)
2024-02-29T12:00:19.98Z -> 12:00:19.98  (seconds path rounds: ok)
```

## Verification
- Oracle (exact Fraction arithmetic): 1709251159980000000.
- Independent implementations:
  - Temporal does not support fractional minutes.
  - Python `aniso8601`-style exact reasoning gives 0.333 × 60 = 19.98 s exactly.
  - The `round()` used on the seconds path in the same file shows what was intended.

## Tracker
- Searched time-rs/time for "fractional", "iso8601 minute" and "precision nanosecond parse".
  - #789 (closed) is about float rounding in the `time!` macros, not the ISO 8601 parser.
  - **NEW.**
- **AI policy (AI_POLICY.md):**
  - LLM use must be disclosed.
  - All communication must be written by a human.
  - Every contribution must be reviewed in full by a human.
  - No LLM co-authors.
  - An LLM-generated reproduction is acceptable only alongside a human-written description.
