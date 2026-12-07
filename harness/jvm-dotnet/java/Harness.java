// JVM CSV / date-time harness.  ONE implementation per process, selected by argv[0] (see ../impls.json).
// Protocol: JSON lines on stdin/stdout (see ../../../README.md).  Built and run by ../build.sh on the
// pinned Temurin 21 JDK in ../vendor; JSON framing uses the pinned jackson-databind already on the
// classpath for Jackson CSV.
//
// Input handling / neutralisations (documented per the protocol)
//   * Every CSV library is given the document as a java.io.StringReader (or the String overload) -- the
//     character stream a Reader over a UTF-8 file yields.  A BOM therefore arrives as U+FEFF in the text;
//     what happens to it is the library's behaviour (none of these strip it from a char stream by default).
//   * No library here interprets a header by default (Commons CSV DEFAULT/RFC4180 have no header,
//     OpenCSV CSVReader.readNext, FastCSV ofCsvRecord, univocity headerExtractionEnabled=false, Jackson
//     CsvSchema.emptySchema()), so nothing needed neutralising.
//   * Jackson CSV: CsvMapper + readerForListOf(String) + CsvParser.Feature.WRAP_AS_ARRAY is Jackson's
//     documented way to read untyped rows as lists; all other CsvMapper/CsvSchema settings are defaults.
//   * univocity: default CsvParserSettings map an empty field (quoted or not) to Java null; null is reported
//     as "" (the protocol requires strings; same convention as harness/python).  Its other defaults
//     (ignoreLeading/TrailingWhitespaces=true, skipEmptyLines=true, maxCharsPerColumn=4096, ...) apply.
//   * OpenCSV 'opencsv' = new CSVReader(reader) -> default CSVParser (backslash is the escape character);
//     'opencsv-rfc4180' = CSVReaderBuilder.withCSVParser(new RFC4180Parser()), otherwise defaults.
//
// Date-time
//   epoch_ns = epochSecond*1e9 + nano (BigInteger, exact).  offset_s = the parsed offset in seconds.
//   java-instant-parse: Instant keeps no offset (and ISO_INSTANT's parsed fields do not retain
//     OFFSET_SECONDS either), so offset_s is recovered from the accepted text's trailing offset
//     (Z/z -> 0, else ZoneOffset.of(suffix)); same approach as go-rust jiff-timestamp.
//   java-iso-date-time: DateTimeFormatter.ISO_DATE_TIME.parse(s); if the result carries a zone/offset ->
//     ZonedDateTime.from (offset_s = its offset), else LocalDateTime.from computed as if UTC, offset_s null.
//   frac_digits_kept = min(digits in the input fraction, 9).
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.MappingIterator;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fasterxml.jackson.dataformat.csv.CsvMapper;
import com.fasterxml.jackson.dataformat.csv.CsvParser;
import com.opencsv.CSVReader;
import com.opencsv.CSVReaderBuilder;
import com.opencsv.RFC4180Parser;
import com.univocity.parsers.csv.CsvParserSettings;
import org.apache.commons.csv.CSVFormat;
import org.apache.commons.csv.CSVRecord;

import java.io.*;
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.time.temporal.ChronoField;
import java.time.temporal.TemporalAccessor;
import java.time.temporal.TemporalQueries;
import java.util.*;
import java.util.function.Function;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class Harness {
    static final ObjectMapper JSON = new ObjectMapper();
    static final String JDK = "Temurin " + Runtime.version();

    interface CsvFn { List<List<String>> parse(String doc) throws Exception; }
    interface DtFn { ObjectNode parse(String s) throws Exception; }

    // ------------------------------------------------------------------ CSV
    static List<List<String>> commons(CSVFormat fmt, String doc) throws IOException {
        List<List<String>> out = new ArrayList<>();
        try (var p = fmt.parse(new StringReader(doc))) {
            for (CSVRecord r : p) out.add(new ArrayList<>(Arrays.asList(r.values())));
        }
        return out;
    }

    static List<List<String>> opencsv(CSVReader rd) throws Exception {
        List<List<String>> out = new ArrayList<>();
        try (rd) {
            String[] row;
            while ((row = rd.readNext()) != null) out.add(new ArrayList<>(Arrays.asList(row)));
        }
        return out;
    }

    static List<List<String>> fastcsv(String doc) throws IOException {
        List<List<String>> out = new ArrayList<>();
        try (var rd = de.siegmar.fastcsv.reader.CsvReader.builder().ofCsvRecord(doc)) {
            for (var r : rd) out.add(new ArrayList<>(r.getFields()));
        }
        return out;
    }

    static List<List<String>> univocity(String doc) {
        var p = new com.univocity.parsers.csv.CsvParser(new CsvParserSettings());
        List<List<String>> out = new ArrayList<>();
        for (String[] row : p.parseAll(new StringReader(doc))) {
            List<String> l = new ArrayList<>(row.length);
            for (String f : row) l.add(f == null ? "" : f);
            out.add(l);
        }
        return out;
    }

    static final CsvMapper CSVMAPPER = new CsvMapper();

    static List<List<String>> jackson(String doc) throws IOException {
        List<List<String>> out = new ArrayList<>();
        try (MappingIterator<List<String>> it = CSVMAPPER.readerForListOf(String.class)
                .with(CsvParser.Feature.WRAP_AS_ARRAY).readValues(new StringReader(doc))) {
            while (it.hasNextValue()) {
                List<String> row = it.nextValue();
                for (Object f : row) if (!(f instanceof String)) throw new IllegalStateException("non-string cell " + f);
                out.add(row);
            }
        }
        return out;
    }

    // ------------------------------------------------------------------ DT
    static final Pattern FRAC = Pattern.compile("[.,]([0-9]+)");
    static final BigInteger E9 = BigInteger.valueOf(1_000_000_000L);

    static int fracIn(String s) {
        Matcher m = FRAC.matcher(s);
        int n = 0;
        while (m.find()) n = m.group(1).length();
        return n;
    }

    static ObjectNode dtres(Instant i, Integer off, String s) {
        ObjectNode o = JSON.createObjectNode();
        o.put("epoch_ns", BigInteger.valueOf(i.getEpochSecond()).multiply(E9).add(BigInteger.valueOf(i.getNano())).toString());
        if (off == null) o.putNull("offset_s"); else o.put("offset_s", off.intValue());
        o.put("frac_digits_kept", Math.min(fracIn(s), 9));
        return o;
    }

    static final Pattern OFFSET_SUFFIX = Pattern.compile("([Zz]|[+-][0-9]{2}(:[0-9]{2}(:[0-9]{2})?)?)$");

    static ObjectNode instant(String s) {
        Instant i = Instant.parse(s);
        // Instant drops the offset; recover it from the accepted text's suffix with ZoneOffset.of.
        Matcher m = OFFSET_SUFFIX.matcher(s);
        Integer off = null;
        if (m.find()) off = m.group(1).equalsIgnoreCase("z") ? 0 : ZoneOffset.of(m.group(1)).getTotalSeconds();
        return dtres(i, off, s);
    }

    static ObjectNode isoDateTime(String s) {
        TemporalAccessor ta = DateTimeFormatter.ISO_DATE_TIME.parse(s);
        if (ta.query(TemporalQueries.zone()) != null) {
            ZonedDateTime z = ZonedDateTime.from(ta);
            return dtres(z.toInstant(), z.getOffset().getTotalSeconds(), s);
        }
        LocalDateTime l = LocalDateTime.from(ta);
        return dtres(l.toInstant(ZoneOffset.UTC), null, s);
    }

    // ------------------------------------------------------------------ registry
    static final String COMMONS = "Apache Commons CSV 1.14.1";
    static final String OPENCSV = "OpenCSV 5.12.0";

    static Object[] select(String name) {
        switch (name) {
            case "commons-csv-default": return new Object[]{COMMONS + " CSVFormat.DEFAULT.parse(Reader)", (CsvFn) d -> commons(CSVFormat.DEFAULT, d)};
            case "commons-csv-rfc4180": return new Object[]{COMMONS + " CSVFormat.RFC4180.parse(Reader)", (CsvFn) d -> commons(CSVFormat.RFC4180, d)};
            case "opencsv": return new Object[]{OPENCSV + " new CSVReader(Reader).readNext (default CSVParser)", (CsvFn) d -> opencsv(new CSVReader(new StringReader(d)))};
            case "opencsv-rfc4180": return new Object[]{OPENCSV + " CSVReaderBuilder.withCSVParser(new RFC4180Parser()).readNext",
                    (CsvFn) d -> opencsv(new CSVReaderBuilder(new StringReader(d)).withCSVParser(new RFC4180Parser()).build())};
            case "fastcsv": return new Object[]{"FastCSV 4.4.1 CsvReader.builder().ofCsvRecord(String)", (CsvFn) Harness::fastcsv};
            case "univocity": return new Object[]{"univocity-parsers 2.9.1 CsvParser(new CsvParserSettings()).parseAll(Reader) (null->\"\")", (CsvFn) Harness::univocity};
            case "jackson-csv": return new Object[]{"jackson-dataformat-csv 2.23.0 CsvMapper.readerForListOf(String).with(WRAP_AS_ARRAY)", (CsvFn) Harness::jackson};
            case "java-instant-parse": return new Object[]{"java.time Instant.parse (" + JDK + ")", (DtFn) Harness::instant};
            case "java-offsetdatetime-parse": return new Object[]{"java.time OffsetDateTime.parse (" + JDK + ")", (DtFn) s -> {
                OffsetDateTime o = OffsetDateTime.parse(s); return dtres(o.toInstant(), o.getOffset().getTotalSeconds(), s); }};
            case "java-zoneddatetime-parse": return new Object[]{"java.time ZonedDateTime.parse (" + JDK + ")", (DtFn) s -> {
                ZonedDateTime z = ZonedDateTime.parse(s); return dtres(z.toInstant(), z.getOffset().getTotalSeconds(), s); }};
            case "java-iso-date-time": return new Object[]{"java.time DateTimeFormatter.ISO_DATE_TIME.parse (" + JDK + ")", (DtFn) Harness::isoDateTime};
            default: return null;
        }
    }

    static String ename(Throwable e) {
        String m = "err:" + e.getClass().getSimpleName() + ": " + e.getMessage();
        m = m.replace('\n', ' ').replace('\r', ' ');
        return m.length() > 300 ? m.substring(0, 300) : m;
    }

    public static void main(String[] args) throws Exception {
        Object[] sel = args.length == 1 ? select(args[0]) : null;
        if (sel == null) { System.err.println("usage: Harness IMPL"); System.exit(2); }
        String desc = (String) sel[0];
        Object fn = sel[1];
        String op = fn instanceof CsvFn ? "csv" : "dt";
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        OutputStream out = new BufferedOutputStream(new FileOutputStream(FileDescriptor.out), 1 << 16);
        String line;
        while ((line = in.readLine()) != null) {
            if (line.isBlank()) continue;
            JsonNode req = JSON.readTree(line);
            ObjectNode resp = JSON.createObjectNode();
            String rop = req.path("op").asText();
            if (rop.equals("info")) {
                resp.put("impl", desc);
                resp.putArray("ops").add(op);
            } else if (rop.equals(op)) {
                ArrayNode r = resp.putArray("r");
                for (JsonNode item : req.get(op.equals("csv") ? "docs" : "s")) {
                    String x = item.asText();
                    try {
                        if (fn instanceof CsvFn c) r.add(JSON.valueToTree(c.parse(x)));
                        else r.add(((DtFn) fn).parse(x));
                    } catch (Throwable e) {
                        r.add(ename(e));
                    }
                }
            } else {
                resp.put("error", "unsupported op " + rop);
            }
            out.write(JSON.writeValueAsBytes(resp));
            out.write('\n');
            out.flush();
        }
    }
}
