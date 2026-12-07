# Sylvan.Data.Csv: phantom empty record after a quoted bare CR (NEW)

- **Library:** Sylvan.Data.Csv 1.4.4 (the latest on NuGet as of 2026-12-07), .NET 10.0.9. `main` was not built.
- **Harness impls:** `dotnet-sylvan` and `dotnet-sylvan-autodetect`. Each has 4 CSV_MISPARSE from this bug. Each also has 4 CSV_REJECT_VALID, which are a separate, documented `MaxBufferSize` limit on 1 MB fields.
- **Severity:** serious. A valid RFC 4180 document gets an extra record `[""]` and no error is raised.

## Reproducer (public API only)
`findings/repro/dotnet/` (`Repro.csproj` + `Program.cs`; `dotnet run -c Release`).
```csharp
var doc = "\"\r\"," + new string('o', 31) + "\r\n";   // 37 UTF-16 chars; record CR at index 35
using var r = CsvDataReader.Create(new StringReader(doc), new CsvDataReaderOptions { HasHeaders = false, Delimiter = ',' });
while (r.Read()) { /* print r.GetString(i) for i < r.RowFieldCount */ }
```
Observed output:
```
"\r",ooooooooooooooooooooooooooooooo\r\n        -> ["\r","ooo…o"] [""]          <- extra record
"\r",ooooooooooooooooooooooooooooooo\r\nlast\r\n -> ["\r","ooo…o"] [""] ["last"]
"\r",oooooooooooooooooooooooooooooo\r\n         -> ["\r","ooo…o"]               (30 o: correct)
"\r",oooooooooooooooooooooooooooooooo\r\n       -> ["\r","ooo…o"]               (32 o: correct)
"\r",ooooooooooooooooooooooooooooooo\n          -> correct (LF ending)
"x",ooooooooooooooooooooooooooooooo\r\n         -> correct (no CR in the quoted field)
```
- **Trigger:** a bare CR inside a quoted field earlier in the document, followed by a record-ending CRLF whose CR falls at UTF-16 index 35, 67, 99, … (the period is 32 chars).
- **Likely cause:** CR/LF pairing state is lost at a 32-char block boundary once a quoted CR has been seen.
- **Delimiter setting:** irrelevant. The pinned-comma reader and the auto-detect reader both misparse.

## Verification
- Oracle (`oracle/csv_ref.py`): `[["\r","ooo…o"]]`, valid and not ambiguous.
- Independent implementations: CPython `csv` and Rust `csv` 1.4.0 both return one record.
- The corpus cases that found it are csv pairs `"a\rb",héllo 日本 🙂\r\n…`. The non-ASCII content was coincidental: length is what matters.

## Tracker
- Searched MarkPflug/Sylvan for "carriage return", "CR", "empty row" and "extra row". Nothing matches: #198 is about CR-delimited files, #98 about trailing empty rows. **NEW.**
- No CONTRIBUTING.md or AI policy was found in the repo.
