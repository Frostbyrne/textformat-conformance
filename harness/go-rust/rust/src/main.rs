//! Rust harness: one binary, mode chosen by argv[1].
//!   csv                csv::ReaderBuilder::new().has_headers(false) (all else default), StringRecord
//!                      (has_headers(false) neutralises the crate's default header-row consumption)
//!   chrono-rfc3339     chrono::DateTime::parse_from_rfc3339
//!   chrono-iso         chrono::DateTime::parse_from_str(s, "%+")   ("%+" = chrono's ISO 8601 spec)
//!   time-rfc3339       time::OffsetDateTime::parse(s, &Rfc3339)
//!   time-iso8601       time::OffsetDateTime::parse(s, &Iso8601::DEFAULT)
//!   jiff-timestamp     s.parse::<jiff::Timestamp>()  (offset_s taken from jiff::fmt::temporal::Pieces
//!                      of the same string, because Timestamp itself does not keep the offset)
//!   jiff-zoned         s.parse::<jiff::ZonedDateTime>()      (requires an RFC 9557 [time-zone] annotation)
use serde_json::{json, Value};
use std::io::{BufRead, Write};

fn frac_digits(s: &str) -> i64 {
    // digits of the last [.,]<digits> run, capped at the library precision (9 for all here)
    let b = s.as_bytes();
    let mut last = 0usize;
    let mut i = 0;
    while i < b.len() {
        if (b[i] == b'.' || b[i] == b',') && i + 1 < b.len() && b[i + 1].is_ascii_digit() {
            let mut j = i + 1;
            while j < b.len() && b[j].is_ascii_digit() { j += 1; }
            last = j - i - 1;
            i = j;
        } else { i += 1; }
    }
    last.min(9) as i64
}

fn ok(ns: i128, off: Option<i64>, s: &str) -> Value {
    json!({"epoch_ns": ns.to_string(), "offset_s": off, "frac_digits_kept": frac_digits(s)})
}

fn do_csv(doc: &str) -> Value {
    let mut rdr = csv::ReaderBuilder::new().has_headers(false).from_reader(doc.as_bytes());
    let mut recs: Vec<Value> = Vec::new();
    for r in rdr.records() {
        match r {
            Ok(rec) => recs.push(Value::Array(rec.iter().map(|f| Value::String(f.to_string())).collect())),
            Err(e) => return Value::String(format!("err:{}", e)),
        }
    }
    Value::Array(recs)
}

fn do_dt(mode: &str, s: &str) -> Value {
    match mode {
        "chrono-rfc3339" | "chrono-iso" => {
            let r = if mode == "chrono-rfc3339" {
                chrono::DateTime::parse_from_rfc3339(s)
            } else {
                chrono::DateTime::parse_from_str(s, "%+")
            };
            match r {
                // timestamp_subsec_nanos() is >= 1e9 for chrono's leap-second representation;
                // adding it as-is reports what chrono's own value denotes.
                Ok(dt) => ok(dt.timestamp() as i128 * 1_000_000_000 + dt.timestamp_subsec_nanos() as i128,
                             Some(dt.offset().local_minus_utc() as i64), s),
                Err(e) => Value::String(format!("err:{}", e)),
            }
        }
        "time-rfc3339" | "time-iso8601" => {
            let r = if mode == "time-rfc3339" {
                time::OffsetDateTime::parse(s, &time::format_description::well_known::Rfc3339)
            } else {
                time::OffsetDateTime::parse(s, &time::format_description::well_known::Iso8601::DEFAULT)
            };
            match r {
                Ok(dt) => ok(dt.unix_timestamp_nanos(), Some(dt.offset().whole_seconds() as i64), s),
                Err(e) => Value::String(format!("err:{}", e)),
            }
        }
        "jiff-timestamp" => match s.parse::<jiff::Timestamp>() {
            Ok(ts) => {
                use jiff::fmt::temporal::{Pieces, PiecesOffset};
                let off = match Pieces::parse(s).ok().and_then(|p| p.offset()) {
                    Some(PiecesOffset::Zulu) => Some(0),
                    Some(PiecesOffset::Numeric(n)) => Some(n.offset().seconds() as i64),
                    _ => None,
                };
                ok(ts.as_nanosecond(), off, s)
            }
            Err(e) => Value::String(format!("err:{}", e)),
        },
        "jiff-zoned" => match s.parse::<jiff::ZonedDateTime>() {
            Ok(z) => ok(z.timestamp().as_nanosecond(), Some(z.offset().seconds() as i64), s),
            Err(e) => Value::String(format!("err:{}", e)),
        },
        _ => unreachable!(),
    }
}

fn main() {
    let mode = std::env::args().nth(1).unwrap_or_default();
    let (name, op) = match mode.as_str() {
        "csv" => ("Rust csv 1.4.0 (csv-core 0.1.13) ReaderBuilder default + has_headers(false)", "csv"),
        "chrono-rfc3339" => ("Rust chrono 0.4.45 DateTime::parse_from_rfc3339", "dt"),
        "chrono-iso" => ("Rust chrono 0.4.45 DateTime::parse_from_str(\"%+\")", "dt"),
        "time-rfc3339" => ("Rust time 0.3.55 OffsetDateTime::parse(Rfc3339)", "dt"),
        "time-iso8601" => ("Rust time 0.3.55 OffsetDateTime::parse(Iso8601::DEFAULT)", "dt"),
        "jiff-timestamp" => ("Rust jiff 1.1.0 Timestamp::from_str", "dt"),
        "jiff-zoned" => ("Rust jiff 1.1.0 ZonedDateTime::from_str", "dt"),
        _ => { eprintln!("usage: rsharness csv|chrono-rfc3339|chrono-iso|time-rfc3339|time-iso8601|jiff-timestamp|jiff-zoned"); std::process::exit(2) }
    };
    let stdin = std::io::stdin();
    let mut out = std::io::stdout().lock();
    for line in stdin.lock().lines() {
        let line = match line { Ok(l) => l, Err(_) => break };
        if line.trim().is_empty() { continue; }
        let resp = match serde_json::from_str::<Value>(&line) {
            Err(e) => json!({"error": format!("bad json: {}", e)}),
            Ok(req) => match req["op"].as_str() {
                Some("info") => json!({"impl": name, "ops": [op]}),
                Some("csv") if op == "csv" => json!({"r": req["docs"].as_array().map(|a| a.iter()
                    .map(|d| do_csv(d.as_str().unwrap_or(""))).collect::<Vec<_>>()).unwrap_or_default()}),
                Some("dt") if op == "dt" => json!({"r": req["s"].as_array().map(|a| a.iter()
                    .map(|d| do_dt(&mode, d.as_str().unwrap_or(""))).collect::<Vec<_>>()).unwrap_or_default()}),
                o => json!({"error": format!("unsupported op {:?}", o)}),
            },
        };
        writeln!(out, "{}", resp).unwrap();
        out.flush().unwrap();
    }
}
