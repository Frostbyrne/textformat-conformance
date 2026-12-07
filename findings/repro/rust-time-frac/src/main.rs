use time::format_description::well_known::Iso8601;
use time::OffsetDateTime;

fn main() {
    // 0.333 min = 19.98 s exactly; 0.1 h = 6 min exactly; 0.7 min = 42 s exactly.
    for s in ["2024-02-29T23:59,333Z", "2024-02-29T23:59.333Z", "2024-02-29T10.1Z", "2024-02-29T12:00.7Z", "2024-02-29T12:00:19.98Z"] {
        match OffsetDateTime::parse(s, &Iso8601::DEFAULT) {
            Ok(t) => println!("{s:28} -> {t}  (unix_timestamp_nanos {})", t.unix_timestamp_nanos()),
            Err(e) => println!("{s:28} -> error: {e}"),
        }
    }
}
