#!/bin/sh
# Pinned: Go 1.26.x stdlib (encoding/csv, time); Rust crates via rust/Cargo.lock:
#   csv =1.4.0 (csv-core 0.1.13), chrono =0.4.45, time =0.3.55, jiff =1.1.0, serde_json =1.0.157.
# Builds at nice 19 on one core; removes the cargo target/ afterwards (binaries copied to bin/).
set -eu
cd "$(dirname "$0")"
mkdir -p bin
GV=$(go env GOVERSION)
case "$GV" in go1.26.*) ;; *) echo "need Go 1.26.x, found $GV" >&2; exit 1;; esac
(cd go && GOFLAGS=-mod=mod nice -n 19 go build -p 1 -trimpath -o ../bin/goharness .)
(cd rust && nice -n 19 cargo build --release -j1 --locked)
cp rust/target/release/rsharness bin/rsharness
rm -rf rust/target
echo "go-rust: built with $GV and $(rustc --version)"
