# fast-csv (@fast-csv/parse): U+FEFF stripped from the last record (NEW, minor)

- **Library:** @fast-csv/parse 5.0.8 (the latest on npm), Node 22.23.4.
- **Harness impl:** `js-fast-csv`. One CSV_MISPARSE, `"﻿﻿a"`.
- **Cause:** `Parser.parse()` calls `Parser.removeBOM(line)` on every buffer it receives. That includes the unconsumed remainder that is re-parsed at end of input.
- **Effect:** a U+FEFF that begins the last record is deleted when the document has no final newline. A doubled leading BOM is likewise reduced to nothing.

## Reproducer
`cd harness/js && NODE_PATH=$PWD/node_modules node ../../findings/repro/fast-csv-bom.js`
```
"a\n﻿b\n" -> [["a"],["﻿b"]]     (kept)
"a\n﻿b"   -> [["a"],["b"]]           (dropped: depends only on the final newline)
"﻿﻿a\n" -> [["﻿a"]]
"﻿﻿a"   -> [["a"]]
```
- Source: `build/src/parser/Parser.js`, in `parse()`, which calls `removeBOM` unconditionally.

## Verification
- Oracle: `[["a"],["﻿b"]]`. Only a leading BOM is stripped (D3).
- CPython `csv` and csv-parse both keep the character.

## Tracker
- Searched C2FO/fast-csv for "BOM". The hits (#131, #180, #1148, #1242) concern leading-BOM handling and writing. **NEW.** It is low impact.
- No CONTRIBUTING.md or AI policy was found.
