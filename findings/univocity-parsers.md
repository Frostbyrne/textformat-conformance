# univocity-parsers: NUL dropped from the last quoted value at end of input (NEW, unmaintained)

- **Library:** univocity-parsers 2.9.1, the latest on Maven Central, released 2021. Repo last pushed 2024-08; not archived.
- **Harness impl:** `java-univocity`. 1 of its 220 CSV_MISPARSE. The other 219 are documented defaults (whitespace trimming, below).
- **Cause:** the parser uses `'\0'` internally as its end-of-input sentinel.
- **Effect:** a NUL that is the last data character before the closing quote at EOF is swallowed. A NUL anywhere else survives.

## Reproducer
`J=harness/jvm-dotnet/vendor; $J/jdk-21.0.13.1+2/bin/java -cp $J/m2/univocity-parsers-2.9.1.jar findings/repro/java/UnivocityNul.java`
```
"a\0b"\n     -> ["a\0b"] (len 3)   ok
"a\0b"       -> ["ab"]   (len 2)   NUL lost (no final newline)
a\0b         -> ["a\0b"]           ok (unquoted)
x\n"a\0b"    -> ["x"] ["ab"]       NUL lost
"a\0b",c     -> ["a\0b","c"]       ok
```
- **Settings:** `new CsvParser(new CsvParserSettings())`, all defaults.

## Verification
- Oracle: `[["a\u0000b"]]`.
- Commons CSV, Jackson CSV and CPython `csv` all keep the NUL.

## Tracker
- Searched for "null character" and "\0". #82 and #110 are different problems: the 4096-char limit, and the `\^@` escape. **NEW.**
- The project appears unmaintained, so filing is optional.
- No CONTRIBUTING.md or AI policy was found.

## Documented defaults behind the rest of the univocity serious count (class a)
These are documented `CsvParserSettings` defaults, not bugs:
- `ignoreLeadingWhitespaces` and `ignoreTrailingWhitespaces` are true: ` leading space` becomes `leading space`.
- `maxCharsPerColumn` is 4096. This causes the 4 CSV_REJECT_VALID on 1 MB fields.
- The comment character is `#`.
