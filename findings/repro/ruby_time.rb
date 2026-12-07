# Run: ruby findings/repro/ruby_time.rb   (ruby 3.4.10, time 0.4.1)
require 'time'
puts "ruby #{RUBY_VERSION} time #{Gem.loaded_specs['time']&.version || 'default'}"
['2024-02-30T00:00:00Z', '1900-02-29T00:00:00Z', '2024-04-31T00:00:00Z',
 '2024-02-29T23:95:59+05:30', '2024-02-29T23:60:00Z', '2024-02-29T12:00:00+00:60', '2024-02-29T12:00:00+05:99',
 '2024-02-29T24:00:00.5Z', '2024-02-29T23:59:61Z'].each do |s|
  r = begin; t = Time.iso8601(s); "#{t.utc.iso8601(3)} (utc_offset #{Time.iso8601(s).utc_offset})"; rescue => e; "#{e.class}: #{e.message}"; end
  r2 = begin; DateTime.iso8601(s).new_offset(0).iso8601; rescue => e; "#{e.class}"; end
  puts "Time.iso8601(#{s.inspect}) -> #{r}    | DateTime.iso8601 -> #{r2}"
end
