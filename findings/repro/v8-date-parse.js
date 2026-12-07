// Run: node findings/repro/v8-date-parse.js   (any Node / Chrome; also in d8)
// ECMA-262 §21.4.3.2 / §21.4.1.32: a Date Time String Format string with "illegal element values"
// must make Date.parse return NaN.  V8 checks day <= 31 only, then lets MakeDay roll over.
for (const s of ['2024-02-30T00:00:00Z', '2023-02-29T00:00:00Z', '1900-02-29T00:00:00Z',
                 '2024-04-31T00:00:00Z', '2024-02-31', '2024-02-32T00:00:00Z', '2024-13-01T00:00:00Z']) {
  const t = Date.parse(s);
  console.log(s.padEnd(24), Number.isNaN(t) ? 'NaN' : new Date(t).toISOString());
}
console.log(process.versions.node, process.versions.v8);
