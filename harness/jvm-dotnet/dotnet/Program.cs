// .NET CSV / date-time harness.  ONE implementation per process, selected by args[0] (see ../impls.json).
// Protocol: JSON lines on stdin/stdout (see ../../../README.md).  Built by ../build.sh; run via ../run-dotnet
// which sets TZ=UTC and DOTNET_* single-thread knobs.
//
// Input handling / neutralisations (documented per the protocol)
//   * Every CSV library is given the document as a System.IO.StringReader -- the character stream a
//     TextReader over a UTF-8 file yields AFTER decoding, except that StreamReader would strip a leading BOM
//     and a StringReader does not: a BOM arrives as U+FEFF and what happens to it is the library's behaviour.
//   * CsvHelper 34 (the 2026 rewrite: SIMD UTF-8 CsvReader; the old CsvParser/CsvConfiguration API is gone):
//     CsvReader.FromText(doc, CsvReaderOptions.Default with {...}).  Default HasHeader=true is neutralised
//     with HasHeader=false.  Default Separator=null means auto-detection among , ; \t | from the first lines:
//     'csvhelper' pins Separator=',' (standard comma CSV), 'csvhelper-autodetect' keeps detection on.
//     Other defaults kept (SkipEmptyLines=true, MalformedData=Recover, AllowLineBreaksInQuotes=true).
//     Each row = GetString(i) for i < FieldCount.
//   * TextFieldParser: has NO default delimiter (ReadFields throws without one), so SetDelimiters(",") is
//     the minimum configuration; everything else default (HasFieldsEnclosedInQuotes=true,
//     TrimWhiteSpace=true).  Rows are ReadFields() until EndOfData.
//   * Sylvan.Data.Csv: default HasHeaders=true is neutralised with HasHeaders=false.  'sylvan' also pins
//     Delimiter=',' (standard comma CSV); 'sylvan-autodetect' leaves the default delimiter auto-detection
//     on (picks among , \t ; | from the first line).  Each row = GetString(i) for i < RowFieldCount.
//
// Date-time
//   epoch_ns = (UtcTicks - UnixEpoch.Ticks) * 100 exactly.  offset_s = DateTimeOffset.Offset in seconds.
//   Offset-less input: these APIs return a DateTimeOffset at the LOCAL offset; the run script fixes TZ=UTC so
//   epoch_ns equals "as if UTC", and offset_s is reported null when the same API family parsing to DateTime
//   (same string, same format/culture, RoundtripKind) yields DateTimeKind.Unspecified, i.e. the text
//   carried no offset.  (Parse -> DateTime.Parse; ParseExact -> DateTime.ParseExact; XmlConvert ->
//   XmlConvert.ToDateTime(RoundtripKind); System.Text.Json -> Deserialize<DateTime>.)
//   frac_digits_kept = min(digits in the input fraction, 7) (DateTimeOffset tick resolution).
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Numerics;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using System.Xml;

static class Program
{
    static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
    static readonly string Rt = "(.NET " + Environment.Version + ")";

    // ------------------------------------------------------------------ CSV
    static List<List<string>> CsvHelperParse(string doc, bool pinComma)
    {
        var rows = new List<List<string>>();
        var opts = CsvHelper.CsvReaderOptions.Default with { HasHeader = false };
        if (pinComma) opts = opts with { Separator = ',' };
        using var r = CsvHelper.CsvReader.FromText(doc, opts);
        while (r.Read())
        {
            var row = new List<string>(r.FieldCount);
            for (int i = 0; i < r.FieldCount; i++) row.Add(r.GetString(i));
            rows.Add(row);
        }
        return rows;
    }

    static List<List<string>> TextFieldParse(string doc)
    {
        var rows = new List<List<string>>();
        using var p = new Microsoft.VisualBasic.FileIO.TextFieldParser(new StringReader(doc));
        p.SetDelimiters(",");
        while (!p.EndOfData)
        {
            var f = p.ReadFields();
            if (f != null) rows.Add(new List<string>(f));
        }
        return rows;
    }

    static List<List<string>> SylvanParse(string doc, bool pinComma)
    {
        var rows = new List<List<string>>();
        var opts = new Sylvan.Data.Csv.CsvDataReaderOptions { HasHeaders = false };
        if (pinComma) opts.Delimiter = ',';
        using var r = Sylvan.Data.Csv.CsvDataReader.Create(new StringReader(doc), opts);
        while (r.Read())
        {
            var row = new List<string>(r.RowFieldCount);
            for (int i = 0; i < r.RowFieldCount; i++) row.Add(r.GetString(i));
            rows.Add(row);
        }
        return rows;
    }

    // ------------------------------------------------------------------ DT
    static readonly Regex Frac = new Regex("[.,]([0-9]+)", RegexOptions.CultureInvariant);
    static int FracIn(string s)
    {
        int n = 0;
        foreach (Match m in Frac.Matches(s)) n = m.Groups[1].Value.Length;
        return n;
    }

    static readonly string[] IsoFormats = {
        "yyyy'-'MM'-'dd'T'HH':'mm':'ss.FFFFFFFK",
        "yyyy'-'MM'-'dd'T'HH':'mm':'ss.FFFFFFFzzz",
    };

    static JsonObject Res(DateTimeOffset d, Func<DateTimeKind> kindProbe, string s)
    {
        bool naive;
        try { naive = kindProbe() == DateTimeKind.Unspecified; } catch { naive = false; }
        var ns = (new BigInteger(d.UtcTicks) - new BigInteger(DateTime.UnixEpoch.Ticks)) * 100;
        var o = new JsonObject { ["epoch_ns"] = ns.ToString(Inv) };
        o["offset_s"] = naive ? null : JsonValue.Create((int)(d.Offset.Ticks / TimeSpan.TicksPerSecond));
        o["frac_digits_kept"] = Math.Min(FracIn(s), 7);
        return o;
    }

    static string JsonLit(string s) => JsonSerializer.Serialize(s);

    // ------------------------------------------------------------------ registry
    static (string, Func<string, List<List<string>>>, Func<string, JsonObject>) Select(string name)
    {
        string ch = "CsvHelper 34.1.0", sy = "Sylvan.Data.Csv 1.4.4";
        switch (name)
        {
            case "csvhelper": return (ch + " CsvReader.FromText(HasHeader=false, Separator=',') " + Rt, d => CsvHelperParse(d, true), null);
            case "csvhelper-autodetect": return (ch + " CsvReader.FromText(HasHeader=false, separator auto-detect) " + Rt, d => CsvHelperParse(d, false), null);
            case "textfieldparser": return ("Microsoft.VisualBasic.FileIO.TextFieldParser SetDelimiters(\",\") " + Rt, TextFieldParse, null);
            case "sylvan": return (sy + " CsvDataReader(HasHeaders=false, Delimiter=',') " + Rt, d => SylvanParse(d, true), null);
            case "sylvan-autodetect": return (sy + " CsvDataReader(HasHeaders=false, delimiter auto-detect) " + Rt, d => SylvanParse(d, false), null);
            case "dotnet-dto-parse":
                return ("DateTimeOffset.Parse(s, InvariantCulture, RoundtripKind) " + Rt, null, s =>
                    Res(DateTimeOffset.Parse(s, Inv, DateTimeStyles.RoundtripKind),
                        () => DateTime.Parse(s, Inv, DateTimeStyles.RoundtripKind).Kind, s));
            case "dotnet-dto-parseexact-o":
                return ("DateTimeOffset.ParseExact(s, \"o\", InvariantCulture, None) " + Rt, null, s =>
                    Res(DateTimeOffset.ParseExact(s, "o", Inv, DateTimeStyles.None),
                        () => DateTime.ParseExact(s, "o", Inv, DateTimeStyles.RoundtripKind).Kind, s));
            case "dotnet-dto-parseexact-iso":
                return ("DateTimeOffset.ParseExact(s, [\"" + string.Join("\", \"", IsoFormats) + "\"], InvariantCulture, None) " + Rt, null, s =>
                    Res(DateTimeOffset.ParseExact(s, IsoFormats, Inv, DateTimeStyles.None),
                        () => DateTime.ParseExact(s, IsoFormats, Inv, DateTimeStyles.RoundtripKind).Kind, s));
            case "dotnet-xmlconvert":
                return ("System.Xml.XmlConvert.ToDateTimeOffset(s) " + Rt, null, s =>
                    Res(XmlConvert.ToDateTimeOffset(s),
                        () => XmlConvert.ToDateTime(s, XmlDateTimeSerializationMode.RoundtripKind).Kind, s));
            case "dotnet-stj":
                return ("System.Text.Json JsonSerializer.Deserialize<DateTimeOffset> " + Rt, null, s =>
                    Res(JsonSerializer.Deserialize<DateTimeOffset>(JsonLit(s)),
                        () => JsonSerializer.Deserialize<DateTime>(JsonLit(s)).Kind, s));
            default: return (null, null, null);
        }
    }

    static string EName(Exception e)
    {
        var m = ("err:" + e.GetType().Name + ": " + e.Message).Replace('\n', ' ').Replace('\r', ' ');
        return m.Length > 300 ? m.Substring(0, 300) : m;
    }

    static int Main(string[] args)
    {
        var (desc, csv, dt) = args.Length == 1 ? Select(args[0]) : (null, null, null);
        if (desc == null) { Console.Error.WriteLine("usage: Harness IMPL"); return 2; }
        string op = csv != null ? "csv" : "dt";
        var stdin = new StreamReader(Console.OpenStandardInput(), new UTF8Encoding(false));
        var stdout = Console.OpenStandardOutput();
        var wopts = new JsonWriterOptions { Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping };
        string line;
        while ((line = stdin.ReadLine()) != null)
        {
            if (string.IsNullOrWhiteSpace(line)) continue;
            var req = JsonNode.Parse(line);
            var resp = new JsonObject();
            string rop = (string)req["op"];
            if (rop == "info") { resp["impl"] = desc; resp["ops"] = new JsonArray(op); }
            else if (rop == op)
            {
                var r = new JsonArray();
                foreach (var item in (JsonArray)req[op == "csv" ? "docs" : "s"])
                {
                    string x = (string)item;
                    try
                    {
                        if (csv != null)
                        {
                            var rows = new JsonArray();
                            foreach (var row in csv(x))
                            {
                                var a = new JsonArray();
                                foreach (var f in row) a.Add(f);
                                rows.Add(a);
                            }
                            r.Add(rows);
                        }
                        else r.Add(dt(x));
                    }
                    catch (Exception e) { r.Add(EName(e)); }
                }
                resp["r"] = r;
            }
            else resp["error"] = "unsupported op " + rop;
            using (var w = new Utf8JsonWriter(stdout, wopts)) resp.WriteTo(w);
            stdout.WriteByte((byte)'\n');
            stdout.Flush();
        }
        return 0;
    }
}
