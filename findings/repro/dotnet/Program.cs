using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using Sylvan.Data.Csv;

static class Repro
{
    static string Esc(string s) => s.Replace("\r", "\\r").Replace("\n", "\\n");
    static string Sylvan(string doc)
    {
        var rows = new List<string>();
        using var r = CsvDataReader.Create(new StringReader(doc), new CsvDataReaderOptions { HasHeaders = false, Delimiter = ',' });
        while (r.Read())
            rows.Add("[" + string.Join(",", Enumerable.Range(0, r.RowFieldCount).Select(i => "\"" + Esc(r.GetString(i)) + "\"")) + "]");
        return string.Join(" ", rows);
    }
    static void Main(string[] args)
    {
        Console.WriteLine($".NET {Environment.Version}, Sylvan.Data.Csv {typeof(CsvDataReader).Assembly.GetName().Version}");
        var docs = args.Length > 0 ? args.Select(a => a.Replace("\\r", "\r").Replace("\\n", "\n")).ToArray() : new[] {
            // BUG: bare CR inside a quoted field + record-ending CRLF whose CR is UTF-16 index 35 (or 67, 99, ...)
            "\"\r\"," + new string('o', 31) + "\r\n",                 // -> phantom empty record [""]
            "\"\r\"," + new string('o', 31) + "\r\nlast\r\n",         // -> [..] [""] ["last"]
            // controls: one char shorter/longer, LF ending, quoted field without CR
            "\"\r\"," + new string('o', 30) + "\r\n",
            "\"\r\"," + new string('o', 32) + "\r\n",
            "\"\r\"," + new string('o', 31) + "\n",
            "\"x\"," + new string('o', 31) + "\r\n",
        };
        foreach (var d in docs)
        {
            string res;
            try { res = Sylvan(d); } catch (Exception e) { res = "EXC " + e.GetType().Name + ": " + e.Message; }
            Console.WriteLine($"{Esc(d),-28} -> {res}");
        }
        // DateTimeOffset.Parse / XmlConvert: >7 fractional digits are rounded half-up, carrying into the next second/day
        foreach (var s in new[] { "2024-02-29T23:59:59.99999995Z", "2024-02-29T23:59:59.99999999Z", "2024-12-31T23:59:59.999999999Z", "9999-12-31T23:59:59.99999999Z" })
        {
            string a, b;
            try { a = DateTimeOffset.Parse(s, CultureInfo.InvariantCulture, DateTimeStyles.RoundtripKind).ToString("o"); } catch (Exception e) { a = e.GetType().Name; }
            try { b = System.Xml.XmlConvert.ToDateTimeOffset(s).ToString("o"); } catch (Exception e) { b = e.GetType().Name; }
            Console.WriteLine($"{s,-32} DateTimeOffset.Parse -> {a}   XmlConvert -> {b}");
        }
    }
}
