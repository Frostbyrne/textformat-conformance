#!/usr/bin/env python3
"""Strict RFC 4180 reference CSV parser + document classifier.

Grammar followed (RFC 4180 section 2 ABNF, with RFC 4180-bis clarifications):

  file    = record *(linebreak record) [linebreak]
  record  = field *(COMMA field)
  field   = escaped / non-escaped
  escaped = DQUOTE *(TEXTDATA / COMMA / CR / LF / 2DQUOTE) DQUOTE
  non-escaped = *TEXTDATA
  linebreak   = CRLF / LF            <- 4180-bis: LF accepted as a line break

Deliberate decisions (each is a documented deviation / clarification):
  D1  LF alone is a line break (4180-bis).  CRLF and LF may be mixed in one document.
  D2  TEXTDATA is "any character except COMMA, DQUOTE, CR, LF" (4180-bis / RFC 7111 practice),
      not RFC 4180's ASCII-only %x20-21/%x23-2B/%x2D-7E.  Non-ASCII, TAB and other controls are
      therefore valid field data (tagged 'non-ascii' / 'control-char' for slicing only).
  D3  A leading UTF-8 BOM (U+FEFF as first character) is stripped and noted (tag 'bom').
      A U+FEFF anywhere else is ordinary data.
  D4  A trailing linebreak terminates the last record; it does not start a new empty record.
  D5  An empty line (linebreak immediately after a linebreak or at document start) is a record
      with ONE empty field [""], exactly as the grammar derives (record = field, field = empty).
  D6  The empty document "" has zero records.
  D7  Spaces are data (RFC 4180: "Spaces are considered part of a field and should not be ignored").
      Consequently ' "a"' is a non-escaped field containing DQUOTE -> invalid.
  D8  Records with differing field counts are VALID (RFC 4180 says "should contain the same number
      of fields") but tagged 'ragged'; rejecting them is an informational ambiguity.
  D9  Bare CR (CR not followed by LF) outside quotes is INVALID (not TEXTDATA, not a linebreak),
      tagged 'bare-cr'.  Inside quotes CR is ordinary data (escaped allows CR).
  Invalid reasons: 'bare-quote' (DQUOTE inside non-escaped field), 'unterminated-quote',
      'chars-after-closing-quote', 'bare-cr'.

Ambiguity handling: every tag that has a widely implemented alternative reading gets
alternative parse results computed by re-parsing with the alternative option, so the driver can
separate "different but defensible" (CSV_AMBIGUOUS_DIFF) from genuine misparses:

  tag                 strict reading (expected)           alternatives
  bom                 BOM stripped                        BOM kept as data (strict quotes -> may be 'err';
                                                          lenient quotes -> literal)
  blank-line          [""] record                         line skipped; [] (record with zero fields)
  trailing-blank-line (blank-line that is last record)    same as blank-line
  trailing-linebreak  terminator, no extra record         separator: extra final [""] record
  empty-doc           []                                  [[""]]
  bare-cr             invalid                             CR as linebreak; CR as data
  ragged              accepted                            'err' (field-count check)
  no-final-linebreak  last record kept                    (none: RFC is explicit; tag for slicing only)
"""
import json
import re
import sys
from itertools import product

BOM = "﻿"
_UNQ = re.compile(r'[^,\r\n"]*')


class Invalid(Exception):
    def __init__(self, reason, pos):
        super().__init__(f"{reason} at {pos}")
        self.reason = reason
        self.pos = pos


DEFAULT = dict(bom="strip", blank="field", trailing="terminator", empty_doc="none",
               bare_cr="invalid", lenient_quotes=False)


def parse(doc, opts=None, events=None):
    """Parse doc under opts; return list of records (list[list[str]]); raise Invalid.
    events (set) collects structural observations used for tagging."""
    o = dict(DEFAULT)
    if opts:
        o.update(opts)
    ev = events if events is not None else set()
    if doc.startswith(BOM):
        ev.add("bom")
        if o["bom"] == "strip":
            doc = doc[1:]
    n = len(doc)
    if n == 0:
        ev.add("empty-doc")
        return [] if o["empty_doc"] == "none" else [[""]]
    records, rec = [], []
    i = 0
    line_start = True  # current field starts at the beginning of a line
    while True:
        raw_empty = False
        if i < n and doc[i] == '"':
            i += 1
            buf = []
            while True:
                j = doc.find('"', i)
                if j < 0:
                    raise Invalid("unterminated-quote", i)
                buf.append(doc[i:j])
                if j + 1 < n and doc[j + 1] == '"':
                    buf.append('"')
                    i = j + 2
                    continue
                i = j + 1
                break
            field = "".join(buf)
            if i < n and doc[i] not in ",\r\n":
                if o["lenient_quotes"]:
                    # lenient (Python/Go LazyQuotes-like): continue as literal data
                    m = _UNQ.match(doc, i)
                    field += doc[i:m.end()]
                    i = m.end()
                    ev.add("lenient-used")
                else:
                    raise Invalid("chars-after-closing-quote", i)
        else:
            start = i
            parts = []
            while True:
                m = _UNQ.match(doc, i)
                parts.append(doc[i:m.end()])
                i = m.end()
                if i < n and doc[i] == '"':
                    if o["lenient_quotes"]:
                        parts.append('"')
                        i += 1
                        ev.add("lenient-used")
                        continue
                    raise Invalid("bare-quote", i)
                if i < n and doc[i] == "\r" and not (i + 1 < n and doc[i + 1] == "\n"):
                    ev.add("bare-cr")
                    if o["bare_cr"] == "data":
                        parts.append("\r")
                        i += 1
                        continue
                    if o["bare_cr"] == "invalid":
                        raise Invalid("bare-cr", i)
                break
            field = "".join(parts)
            raw_empty = (i == start)
        rec.append(field)
        if i >= n:
            records.append(rec)
            ev.add("no-final-linebreak")
            break
        c = doc[i]
        if c == ",":
            i += 1
            line_start = False
            continue
        # line break
        if c == "\r":
            if i + 1 < n and doc[i + 1] == "\n":
                i += 2
                ev.add("crlf")
            else:
                ev.add("bare-cr")
                if o["bare_cr"] != "linebreak":
                    raise Invalid("bare-cr", i)  # after a quoted field: CR is never data
                i += 1
        else:
            i += 1
            ev.add("lf")
        is_blank = line_start and raw_empty and len(rec) == 1
        if is_blank:
            ev.add("blank-line")
            if i >= n:
                ev.add("trailing-blank-line")
            if o["blank"] == "field":
                records.append(rec)
            elif o["blank"] == "zero":
                records.append([])
        else:
            records.append(rec)
        rec = []
        line_start = True
        if i >= n:
            ev.add("trailing-linebreak")
            if o["trailing"] == "separator":
                records.append([""])
            break
    return records


def _canon(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def classify(doc):
    """Return dict(cls, expected, reason, tags, alternatives).
    expected: records for valid docs, None for invalid.
    alternatives: list of record-lists and/or the string 'err' that differ from expected."""
    ev = set()
    try:
        expected = parse(doc, None, ev)
        cls, reason = "valid", None
    except Invalid as e:
        expected, cls, reason = None, "invalid", e.reason
    tags = set()
    for t in ("bom", "blank-line", "trailing-blank-line", "trailing-linebreak", "empty-doc",
              "bare-cr", "no-final-linebreak"):
        if t in ev:
            tags.add(t)
    if "crlf" in ev and "lf" in ev:
        tags.add("mixed-eol")
    if expected is not None and len({len(r) for r in expected}) > 1:
        tags.add("ragged")
    if re.search(r"[^\x00-\x7f\ufeff]", doc):
        tags.add("non-ascii")
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]|\t", doc):
        tags.add("control-char")
    # Alternatives: vary only option dimensions that are relevant to observed events.
    dims = {}
    if "bom" in tags:
        dims["bom"] = [("strip", False), ("keep", False), ("keep", True)]
    if "blank-line" in tags:
        dims["blank"] = ["field", "skip", "zero"]
    if "trailing-linebreak" in tags:
        dims["trailing"] = ["terminator", "separator"]
    if "empty-doc" in tags or (doc == BOM):
        dims["empty_doc"] = ["none", "one"]
    if "bare-cr" in tags:
        dims["bare_cr"] = ["invalid", "linebreak", "data"]
    alts = set()
    keys = list(dims)
    for combo in product(*(dims[k] for k in keys)):
        o = {}
        for k, v in zip(keys, combo):
            if k == "bom":
                o["bom"], o["lenient_quotes"] = v
            else:
                o[k] = v
        if not o:
            continue
        try:
            r = parse(doc, o)
            alts.add(_canon(r))
            # a strict field-count parser would reject this reading
        except Invalid:
            alts.add('"err"')
    if "ragged" in tags:
        alts.add('"err"')
    exp_c = _canon(expected) if expected is not None else '"err"'
    alts.discard(exp_c)
    alternatives = sorted(alts)
    alternatives = [json.loads(a) for a in alternatives]
    return {"cls": cls, "expected": expected, "reason": reason, "tags": sorted(tags),
            "alternatives": alternatives}


if __name__ == "__main__":
    # usage: csv_ref.py FILE  (or stdin) -> classification JSON
    data = open(sys.argv[1], encoding="utf-8", newline="").read() if len(sys.argv) > 1 else sys.stdin.read()
    print(json.dumps(classify(data), ensure_ascii=False, indent=1))
