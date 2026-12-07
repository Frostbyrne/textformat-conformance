<?php
// PHP harness (core ext only).  usage: php -d date.timezone=UTC harness.php IMPL
//   php-fgetcsv     php://memory stream + fgetcsv($h) loop, all defaults (length 0/unlimited, ",", '"',
//                   escape "\\").  PHP >= 8.4 emits E_DEPRECATED for relying on the default $escape;
//                   notices are silenced (error_reporting(0)), the default is still what is used.
//                   A blank line is yielded as [null] by fgetcsv; reported as [] (zero fields).
//   php-str_getcsv  str_getcsv($doc), all defaults.  NOTE: str_getcsv parses ONE record; it is applied
//                   to the whole document as the API documents (it does not split rows), so multi-row
//                   documents come back as one record.  Kept because "explode + str_getcsv" style use
//                   is common; judge accordingly.
//   php-date_create              date_create($s) (== new DateTimeImmutable($s), returns false on error)
//   php-fromformat-rfc3339       DateTimeImmutable::createFromFormat(DATE_RFC3339, $s)  "Y-m-d\TH:i:sP"
//   php-fromformat-rfc3339-ext   DateTimeImmutable::createFromFormat(DATE_RFC3339_EXTENDED, $s) "Y-m-d\TH:i:s.vP"
// createFromFormat returns an object even when getLastErrors() has WARNINGS (e.g. "The parsed date was
// invalid" -> Feb 30 silently overflows to Mar 1).  Plain usage checks only for false, so we report the
// object (accepted).  date.timezone=UTC: inputs without offset get the default zone (type 3 "UTC"),
// reported as offset_s null; explicit "Z" is type 2, "+00:00" type 1 -> offset_s 0.
// epoch_ns = 'U' seconds * 1e9 + 'u' microseconds * 1000, done in strings (years > 2262 overflow int64).
error_reporting(0);
$IMPL = $argv[1] ?? '';
$CSV = ['php-fgetcsv', 'php-str_getcsv'];
$DT = ['php-date_create', 'php-fromformat-rfc3339', 'php-fromformat-rfc3339-ext'];
if (!in_array($IMPL, array_merge($CSV, $DT), true)) { fwrite(STDERR, "unknown impl\n"); exit(2); }

function ename($m) { return substr(str_replace("\n", " ", "err:" . $m), 0, 300); }

function csv_one($impl, $doc) {
    try {
        if ($impl === 'php-str_getcsv') {
            return [array_map(fn($f) => (string)($f ?? ''), str_getcsv($doc))];
        }
        $h = fopen('php://memory', 'w+');
        fwrite($h, $doc);
        rewind($h);
        $out = [];
        while (($rec = fgetcsv($h)) !== false) {
            if ($rec === [null]) { $out[] = []; continue; }
            $out[] = array_map(fn($f) => (string)$f, $rec);
        }
        fclose($h);
        return $out;
    } catch (Throwable $e) {
        return ename(get_class($e) . ": " . $e->getMessage());
    }
}

function frac_in($s) {
    return preg_match_all('/[.,]([0-9]+)/', $s, $m) ? strlen(end($m[1])) : 0;
}

function epoch_str($sec, $us) {
    $ns = $us * 1000;
    if ($ns === 0) return $sec === 0 ? "0" : $sec . "000000000";
    if ($sec >= 0) return ($sec === 0 ? "" : (string)$sec) . ($sec === 0 ? (string)$ns : sprintf('%09d', $ns));
    $s2 = $sec + 1; $rem = 1000000000 - $ns;
    return "-" . ($s2 === 0 ? (string)$rem : (string)(-$s2) . sprintf('%09d', $rem));
}

function dt_one($impl, $s) {
    try {
        switch ($impl) {
            case 'php-date_create': $d = date_create_immutable($s); break;
            case 'php-fromformat-rfc3339': $d = DateTimeImmutable::createFromFormat(DATE_RFC3339, $s); break;
            default: $d = DateTimeImmutable::createFromFormat(DATE_RFC3339_EXTENDED, $s);
        }
        if ($d === false) {
            $e = DateTimeImmutable::getLastErrors();
            $msg = $e ? implode('; ', array_map(fn($k, $v) => "$k: $v", array_keys($e['errors']), $e['errors'])) : 'false';
            return ename("false: " . $msg);
        }
        $a = (array)$d;
        $off = ($a['timezone_type'] === 3 && $a['timezone'] === date_default_timezone_get()) ? null : $d->getOffset();
        $us = (int)$d->format('u');
        $kept = min(frac_in($s), 6);   // DateTime holds microseconds
        return ['epoch_ns' => epoch_str((int)$d->format('U'), $us), 'offset_s' => $off, 'frac_digits_kept' => $kept];
    } catch (Throwable $e) {
        return ename(get_class($e) . ": " . $e->getMessage());
    }
}

while (($line = fgets(STDIN)) !== false) {
    $req = json_decode($line, true);
    switch ($req['op'] ?? '') {
        case 'info':
            $out = ['impl' => "$IMPL (php " . PHP_VERSION . (in_array($IMPL, $DT, true) ? ", ext/date " . phpversion('date') : '') . ")",
                    'ops' => [in_array($IMPL, $CSV, true) ? 'csv' : 'dt']];
            break;
        case 'csv': $out = ['r' => array_map(fn($d) => csv_one($IMPL, $d), $req['docs'])]; break;
        case 'dt': $out = ['r' => array_map(fn($s) => dt_one($IMPL, $s), $req['s'])]; break;
        default: $out = ['error' => 'unknown op'];
    }
    echo json_encode($out, JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE | JSON_PRESERVE_ZERO_FRACTION), "\n";
    fflush(STDOUT);
}
