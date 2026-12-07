# Ruby harness (stdlib only).  usage: ruby harness.rb IMPL
#   ruby-csv              CSV.parse(doc)  -- all defaults (col_sep ",", quote '"', row_sep :auto,
#                         headers false, liberal_parsing false).  Returns Array<Array<String|nil>>:
#                         an EMPTY UNQUOTED field is yielded as nil (quoted "" -> ""); we report nil as ""
#                         because the protocol only allows strings (documented neutralisation).
#                         A BOM is NOT stripped by CSV.parse (only by File.open "bom|utf-8"), reported as is.
#   ruby-time-iso8601     Time.iso8601(s)   (require "time"; alias of Time.xmlschema)
#   ruby-datetime-iso8601 DateTime.iso8601(s)   (require "date")
#   ruby-time-new         Time.new(s)  (Ruby >= 3.2 string form; strict "YYYY-MM-DD[ T]HH:MM:SS[.f][zone]")
# Date-time: the runner sets TZ to a fixed odd zone '<LCL>-13:17:43' so a Time that the library
# created as LOCAL (no offset in input) is recognisable (zone == "LCL"); its epoch is then computed as
# if the wall clock were UTC (to_r + utc_offset) and offset_s = null.  Time/DateTime keep the fraction
# as an exact Rational: epoch_ns = floor(value * 1e9); frac_digits_kept = number of input fraction
# digits the library's value actually reproduces (exact rational comparison).
# DateTime cannot be offset-less: for input without offset it attaches +00:00 -> offset_s 0.
require "json"
gem "csv", "= 3.3.5"
require "csv"
require "time"
require "date"

IMPL = ARGV[0] or abort "usage: harness.rb IMPL"
LOCAL_ZONE = "LCL"

def ename(e)
  "err:#{e.class}: #{e.message.dup.force_encoding('UTF-8').scrub('?')}".gsub("\n", " ")[0, 300]
end

def frac_kept(s, subsec)
  m = s.scan(/[.,]([0-9]+)/).last
  f = m ? m[0] : ""
  f.length.downto(0) do |k|
    return k if subsec == Rational(f[0, k].to_i, 10**k)
  end
  (0..30).each { |k| return k if (subsec * 10**k).denominator == 1 }
  -1
end

def csv_one(doc)
  CSV.parse(doc).map { |rec| rec.map { |f| f.nil? ? "" : f } }
rescue StandardError => e
  ename(e)
end

def from_time(t, s)
  r = t.to_r
  if !t.utc? && t.zone == LOCAL_ZONE
    off = nil
    r += t.utc_offset
  else
    off = t.utc_offset
  end
  { "epoch_ns" => (r * 10**9).floor.to_s, "offset_s" => off, "frac_digits_kept" => frac_kept(s, t.subsec) }
end

def from_datetime(d, s)
  ns = ((d.ajd - Rational(4881175, 2)) * 86400 * 10**9).floor   # ajd of 1970-01-01T00:00Z = 2440587.5
  off = d.offset * 86400
  off = off.denominator == 1 ? off.to_i : off.to_f
  { "epoch_ns" => ns.to_s, "offset_s" => off, "frac_digits_kept" => frac_kept(s, d.sec_fraction) }
end

DT = {
  "ruby-time-iso8601" => ->(s) { from_time(Time.iso8601(s), s) },
  "ruby-time-new" => ->(s) { from_time(Time.new(s), s) },
  "ruby-datetime-iso8601" => ->(s) { from_datetime(DateTime.iso8601(s), s) },
}
abort "unknown impl #{IMPL}" unless IMPL == "ruby-csv" || DT.key?(IMPL)

def dt_one(s)
  DT[IMPL].call(s)
rescue StandardError => e
  ename(e)
end

$stdout.sync = true
$stdin.set_encoding("UTF-8")
$stdin.each_line do |line|
  req = JSON.parse(line)
  out =
    case req["op"]
    when "info"
      ver = IMPL == "ruby-csv" ? "csv #{CSV::VERSION}" : (IMPL.include?("datetime") ? "date #{Date::VERSION}" : "time #{Time.const_defined?(:VERSION) ? Time::VERSION : 'stdlib'}")
      { "impl" => "#{IMPL} (ruby #{RUBY_VERSION}p#{RUBY_PATCHLEVEL}, #{ver})", "ops" => [IMPL == "ruby-csv" ? "csv" : "dt"] }
    when "csv" then { "r" => req["docs"].map { |d| csv_one(d) } }
    when "dt" then { "r" => req["s"].map { |s| dt_one(s) } }
    else { "error" => "unknown op" }
    end
  puts JSON.generate(out)
end
