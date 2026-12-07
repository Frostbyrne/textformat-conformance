# V8 Date.parse / new Date: day-of-month overflow accepted (KNOWN cross-engine non-conformance)

- **Engine:** Node 22.23.4 (V8 12.4.254.21).
- **Harness impls and counts:**
  - `js-date-parse` and `js-new-date`: 118 serious DT_ACCEPT_INVALID each.
  - `js-dayjs` and `js-dayjs-utc` delegate to Date: 121 each.
- **Reproducer:** `node findings/repro/v8-date-parse.js`.
```
2024-02-30T00:00:00Z -> 2024-03-01   2023-02-29T00:00:00Z -> 2023-03-01   2024-04-31T00:00:00Z -> 2024-05-01
2024-02-32T00:00:00Z -> NaN          2024-13-01T00:00:00Z -> NaN
```
- **Spec:** ECMA-262 Date Time String Format says illegal element values give NaN. Temporal rejects these inputs.
- **Status: KNOWN.**
  - TC39 "proposal-uniform-interchange-date-parsing" lists `2019-02-30` as an out-of-bounds case with no uniform behaviour.
  - Mozilla bug 1872333 notes that Chrome accepts the overflowed day.
  - V8's tracker is issues.chromium.org, not GitHub; no specific V8 issue was found there.
- **Also observed:** `Date.parse("0000-01-01 00:00:00Z")` returns year **2000**, giving 441 DT_WRONG_INSTANT, all in the space-separated `0000` form.
  - The space separator is outside the ECMAScript format, so V8's implementation-defined legacy parser handles it.
  - Classified as implementation-defined: worth noting, not reported.
