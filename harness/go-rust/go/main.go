// Go harness: encoding/csv and time.Parse. One binary, mode chosen by argv[1].
//   csv           encoding/csv NewReader defaults (Comma ',', FieldsPerRecord 0, LazyQuotes false, ...)
//   csv-lazy      same with LazyQuotes = true
//   rfc3339nano   time.Parse(time.RFC3339Nano, s)
//   rfc3339       time.Parse(time.RFC3339, s)
// encoding/csv has no header concept: every record is returned.
package main

import (
	"bufio"
	"encoding/csv"
	"encoding/json"
	"fmt"
	"io"
	"math/big"
	"os"
	"regexp"
	"runtime"
	"strings"
	"time"
)

var mode string

func doCSV(doc string, lazy bool) any {
	r := csv.NewReader(strings.NewReader(doc))
	r.LazyQuotes = lazy
	recs := [][]string{}
	for {
		rec, err := r.Read()
		if err == io.EOF {
			break
		}
		if err != nil {
			return "err:" + err.Error()
		}
		recs = append(recs, rec)
	}
	return recs
}

var fracRe = regexp.MustCompile(`[.,]([0-9]+)`)

func doDT(s string, layout string) any {
	t, err := time.Parse(layout, s)
	if err != nil {
		return "err:" + err.Error()
	}
	ns := new(big.Int).Mul(big.NewInt(t.Unix()), big.NewInt(1e9))
	ns.Add(ns, big.NewInt(int64(t.Nanosecond())))
	_, off := t.Zone()
	fd := 0
	if m := fracRe.FindAllStringSubmatch(s, -1); m != nil {
		fd = len(m[len(m)-1][1])
		if fd > 9 {
			fd = 9
		}
	}
	return map[string]any{"epoch_ns": ns.String(), "offset_s": off, "frac_digits_kept": fd}
}

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintln(os.Stderr, "usage: goharness csv|csv-lazy|rfc3339nano|rfc3339")
		os.Exit(2)
	}
	mode = os.Args[1]
	var name, op, layout string
	switch mode {
	case "csv":
		name, op = "Go "+runtime.Version()+" encoding/csv Reader (defaults)", "csv"
	case "csv-lazy":
		name, op = "Go "+runtime.Version()+" encoding/csv Reader (LazyQuotes=true)", "csv"
	case "rfc3339nano":
		name, op, layout = "Go "+runtime.Version()+" time.Parse(time.RFC3339Nano)", "dt", time.RFC3339Nano
	case "rfc3339":
		name, op, layout = "Go "+runtime.Version()+" time.Parse(time.RFC3339)", "dt", time.RFC3339
	default:
		fmt.Fprintln(os.Stderr, "unknown mode", mode)
		os.Exit(2)
	}
	in := bufio.NewReaderSize(os.Stdin, 1<<20)
	out := bufio.NewWriter(os.Stdout)
	enc := json.NewEncoder(out)
	enc.SetEscapeHTML(false)
	for {
		line, err := in.ReadString('\n')
		if strings.TrimSpace(line) != "" {
			var req struct {
				Op   string   `json:"op"`
				Docs []string `json:"docs"`
				S    []string `json:"s"`
			}
			var resp any
			if e := json.Unmarshal([]byte(line), &req); e != nil {
				resp = map[string]any{"error": "bad json: " + e.Error()}
			} else if req.Op == "info" {
				resp = map[string]any{"impl": name, "ops": []string{op}}
			} else if req.Op == "csv" && op == "csv" {
				r := make([]any, len(req.Docs))
				for i, d := range req.Docs {
					r[i] = doCSV(d, mode == "csv-lazy")
				}
				resp = map[string]any{"r": r}
			} else if req.Op == "dt" && op == "dt" {
				r := make([]any, len(req.S))
				for i, s := range req.S {
					r[i] = doDT(s, layout)
				}
				resp = map[string]any{"r": r}
			} else {
				resp = map[string]any{"error": "unsupported op " + req.Op}
			}
			enc.Encode(resp)
			out.Flush()
		}
		if err != nil {
			return
		}
	}
}
