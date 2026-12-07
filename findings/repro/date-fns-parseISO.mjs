// Run: cd harness/js && TZ=UTC node ../../findings/repro/date-fns-parseISO.mjs   (date-fns 4.4.0)
// Reference column: Temporal.Instant (exact, ns) truncated to ms by hand.
import { createRequire } from 'node:module';
const require = createRequire(process.cwd() + '/');
const { parseISO } = require('date-fns');
const { Temporal } = require('@js-temporal/polyfill');
const ref = (s) => { try { const ns = Temporal.Instant.from(s).epochNanoseconds; const ms = ns / 1000000n - (ns % 1000000n < 0n ? 1n : 0n); return new Date(Number(ms)).toISOString(); } catch { return 'rejected'; } };
for (const s of ['1969-12-31T23:59:59.1234Z', '1970-01-01T00:00:00.1234+05:30', '2024-02-29T23:59:59.9999999Z',
                 '2024-12-31T23:59:59.999999999Z', '2021-W53-1', '2021-W53-1T00:00:00Z']) {
  const d = parseISO(s);
  console.log(s.padEnd(32), 'parseISO ->', isNaN(d) ? 'Invalid Date' : d.toISOString(), '  floor-to-ms reference ->', ref(s));
}
