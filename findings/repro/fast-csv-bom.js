// Run: cd harness/js && NODE_PATH=$PWD/node_modules node ../../findings/repro/fast-csv-bom.js   (@fast-csv/parse 5.0.8)
// Parser.parse() calls removeBOM() on every buffer it is handed, including the unconsumed
// remainder flushed at end of input, so U+FEFF at the start of the LAST record is dropped
// when the document has no final newline (and a second leading BOM is dropped too).
const { parseString } = require('@fast-csv/parse');
for (const doc of ['a\n﻿b', 'a\n﻿b\n', '﻿﻿a', '﻿﻿a\n']) {
  const rows = [];
  parseString(doc).on('data', (r) => rows.push(r)).on('end', () =>
    console.log(JSON.stringify(doc).padEnd(18), '->', JSON.stringify(rows)));
}
