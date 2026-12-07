// Run (JDK 11+ single-file launch):
//   java -cp univocity-parsers-2.9.1.jar UnivocityNul.java
import com.univocity.parsers.csv.CsvParser;
import com.univocity.parsers.csv.CsvParserSettings;
import java.io.StringReader;
import java.util.Arrays;

public class UnivocityNul {
    public static void main(String[] a) {
        String[] docs = { "\"a\u0000b\"\n", "\"a\u0000b\"", "a\u0000b", "x\n\"a\u0000b\"", "\"a\u0000b\",c" };
        for (String d : docs) {
            CsvParser p = new CsvParser(new CsvParserSettings());          // all defaults
            StringBuilder sb = new StringBuilder();
            for (String[] row : p.parseAll(new StringReader(d))) {
                sb.append('[');
                for (String f : row) sb.append(f == null ? "null" : '"' + f.replace("\u0000", "\\0") + '"' + " (len " + (f == null ? 0 : f.length()) + ") ");
                sb.append("] ");
            }
            System.out.println(d.replace("\u0000", "\\0").replace("\n", "\\n") + "  ->  " + sb);
        }
    }
}
