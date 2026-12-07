# .NET (dotnet/runtime): DateTimeOffset.Parse and XmlConvert round 8+ fractional digits into the next second (NEW, verify by-design)

- **Runtime:** .NET 10.0.9 (SDK 10.0.301). `main` was not built.
- **Harness impls and counts:**
  - `dotnet-dto-parse`: 420 serious DT_PRECISION_LOSS.
  - `dotnet-xmlconvert`: 140 serious DT_PRECISION_LOSS.
  - Both reject `9999-12-31T23:59:59.99999999Z`.
- **APIs:** `DateTimeOffset.Parse(s, InvariantCulture, RoundtripKind)` and `System.Xml.XmlConvert.ToDateTimeOffset(s)`.
- **What happens:** fraction digits beyond the 7th (100 ns ticks) are rounded half-up. The carry moves the instant into the next second, the next day or the next year.
- **Inconsistency inside the runtime:** System.Text.Json (`JsonSerializer.Deserialize<DateTimeOffset>`) truncates the same strings.

## Reproducer
`findings/repro/dotnet/` (`dotnet run -c Release`), second block:
```
2024-02-29T23:59:59.99999995Z   DateTimeOffset.Parse -> 2024-03-01T00:00:00.0000000+00:00   XmlConvert -> 2024-03-01T00:00:00.0000000+00:00
2024-12-31T23:59:59.999999999Z  DateTimeOffset.Parse -> 2025-01-01T00:00:00.0000000+00:00   (year changes)
9999-12-31T23:59:59.99999999Z   DateTimeOffset.Parse -> FormatException; XmlConvert -> ArgumentOutOfRangeException
                                 (valid, and representable as …59.9999999 if truncated)
```

## Verification
- Oracle: the instant is in second 23:59:59 of the stated day.
- Independent implementations:
  - System.Text.Json gives `…59.9999999`.
  - java.time and Temporal keep all 9 digits.
  - Python `datetime.fromisoformat` gives `…59.999999`.

## Tracker
- Searched dotnet/runtime (GitHub and the web) for DateTime and DateTimeOffset parse rounding beyond 7 fractional digits.
  - Related but different: #27947 (TimeSpan with 8 digits, fixed) and #98305 (tick regression).
  - No duplicate found: **NEW**. Maintainers may call it by design.
- No AI-policy text was found in CONTRIBUTING.md.

## Documented limits (class a, not bugs)
- **Offset range:** DateTimeOffset allows ±14 h. All .NET APIs reject `+15:00` through `+23:59`, which RFC 3339 allows.
- **STJ:** rejects lowercase `t`/`z`. It is documented to the ISO 8601-1:2019 extended profile.
- **`ParseExact("o")`:** requires exactly 7 fraction digits.
- **Representable range:** values beyond `DateTimeOffset.MaxValue` in UTC are rejected.
