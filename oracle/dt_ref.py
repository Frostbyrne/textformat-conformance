#!/usr/bin/env python3
"""Exact RFC 3339 reference date-time parser + ISO 8601 extension classifier.

All arithmetic is integer / fractions.Fraction: epoch_ns is exact (floor to the nanosecond only
when more than 9 fractional digits are given; documented below).  Proleptic Gregorian calendar,
years 0000..9999 (year 0 = 1 BCE, a leap year).

Classes
  rfc3339-valid           matches RFC 3339 section 5.6 'date-time' (+ notes below)
  iso8601-extended-valid  not RFC 3339, but valid in the modelled ISO 8601-1:2019 profile
  invalid                 neither

RFC 3339 decisions (tags in brackets)
  R1  'T' separator may be 't'; 'Z' may be 'z' (RFC 3339 5.6 NOTE)            [lower-t] [lower-z]
  R2  a SPACE separator is accepted as rfc3339-valid (5.6 NOTE: "applications may choose ...
      separated by (say) a space character"), tagged; rejecting it is informational   [space-sep]
  R3  time-secfrac = "." 1*DIGIT: ANY number of digits is RFC 3339-valid.  More than 9 digits
      are tagged; the expected instant is TRUNCATED (floored) to the nanosecond       [frac>9]
      (The task list puts >9 digits under ISO extensions; the RFC grammar does not limit it, so it
      is classified rfc3339-valid with a tag.  Rejection => DT_REJECT_RFC3339, minor.)
  R4  '-00:00' (unknown local offset, RFC 3339 4.3) is valid; instant = UTC; expected offset_s 0;
      an impl that reports null (unknown) is acceptable (DT_OFFSET_POLICY info)       [unknown-offset]
  R5  offsets are restricted by the grammar to hour 00-23, minute 00-59 (+24:00 invalid)
  R6  Leap second: second=60 is valid SYNTAX anywhere (grammar comment: 00-60 "based on leap second
      rules").  Expected instant = the FOLLOWING second (i.e. 23:59:60.5Z == next-day 00:00:00.5Z).
      Acceptable alternatives (DT_LEAP_POLICY info): clamp to :59 keeping the fraction,
      clamp to :59.999999999, or rejection.  Tag [leap-real] when the UTC instant is 23:59:60 at
      the end of one of the 27 IERS leap-second days (1972-06-30 .. 2016-12-31), else [leap-nonreal]
      (RFC 3339 5.7 says such values cannot occur; rejecting them is correct, accepting them with the
      following-second mapping is also tolerated).
  R7  year 0000 is valid (4DIGIT); tagged because many libraries start at year 1      [year-0000]
  Digits are ASCII only; no leading/trailing whitespace; the whole string must match.

ISO 8601 extension profile (only forms listed here are modelled; anything else => invalid)
  dates: extended YYYY-MM-DD, YYYY-DDD (ordinal), YYYY-Www-D (week); basic YYYYMMDD, YYYYDDD,
         YYYYWwwD; reduced (standalone only) YYYY-MM, YYYY, YYYY-Www  -> start of period [reduced-date]
         date-only complete dates -> local midnight [date-only]
  time:  'T' (uppercase) then hh:mm:ss / hh:mm / hh (extended) or hhmmss / hhmm / hh (basic), with an
         optional decimal fraction ('.' or ',') on the LOWEST-order component [comma-frac]
         [frac-minute] [frac-hour] [reduced-time]; hour 24 only as 24:00[:00][.0...] = next day 00:00
         [hour24]; second 60 as in R6.
  date and time must both be basic or both extended (mixing => invalid 'mixed-basic-extended')
  offset: Z | +-hh | +-hh:mm (extended only) | +-hhmm (basic only) [offset-hh] [offset-hhmm];
          none => local time: epoch computed as if UTC, offset_s null [local]
Invalid reasons: impossible-date (day/month out of range, Feb 29 in common year, week 53 of a
  52-week year, ordinal day 366 of common year), hour-range, minute-range, second-range,
  offset-range, mixed-basic-extended, syntax.  'impossible-*' / *-range acceptance is SERIOUS
  (no correct instant exists); offset-range acceptance is info if the instant is arithmetically
  consistent; syntax acceptance is info.
"""
import json
import re
import sys
from fractions import Fraction

NS = 10**9
LEAP_SECOND_DAYS = {  # UTC dates whose last minute had 61 seconds (IERS Bulletin C, 1972-2016)
    (1972, 6, 30), (1972, 12, 31), (1973, 12, 31), (1974, 12, 31), (1975, 12, 31), (1976, 12, 31),
    (1977, 12, 31), (1978, 12, 31), (1979, 12, 31), (1981, 6, 30), (1982, 6, 30), (1983, 6, 30),
    (1985, 6, 30), (1987, 12, 31), (1989, 12, 31), (1990, 12, 31), (1992, 6, 30), (1993, 6, 30),
    (1994, 6, 30), (1995, 12, 31), (1997, 6, 30), (1998, 12, 31), (2005, 12, 31), (2008, 12, 31),
    (2012, 6, 30), (2015, 6, 30), (2016, 12, 31)}
assert len(LEAP_SECOND_DAYS) == 27

SERIOUS_INVALID = {"impossible-date", "hour-range", "minute-range", "second-range"}


def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def mdays(y, m):
    return [31, 29 if is_leap(y) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]


def days_from_civil(y, m, d):
    """Days since 1970-01-01 (H. Hinnant's algorithm, exact for all integer years)."""
    y -= m <= 2
    era = y // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def civil_from_days(z):
    z += 719468
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    return y + (m <= 2), m, d


def iso_weeks_in_year(y):
    # a year has 53 ISO weeks iff Jan 1 is Thursday, or leap year and Jan 1 is Wednesday
    jan1 = (days_from_civil(y, 1, 1) + 3) % 7  # 0=Monday (1970-01-01 was Thursday)
    return 53 if jan1 == 3 or (is_leap(y) and jan1 == 2) else 52


def week_date_to_days(y, w, d):
    jan4 = days_from_civil(y, 1, 4)
    wd_jan4 = (jan4 + 3) % 7  # 0=Monday
    week1_monday = jan4 - wd_jan4
    return week1_monday + (w - 1) * 7 + (d - 1)


class Bad(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


def _result(cls, days, tod_frac, off_s, tags, frac_digits, leap):
    """days: days since epoch of the local date; tod_frac: Fraction seconds into local day
    (for leap seconds already the 'following second' mapping); off_s: int or None."""
    total = Fraction(days * 86400) + tod_frac - (off_s or 0)
    ns = (total * NS).__floor__()
    out = {"cls": cls, "epoch_ns": str(ns), "offset_s": off_s,
           "frac_digits": frac_digits, "frac_digits_kept": min(frac_digits, 9),
           "tags": sorted(tags)}
    if leap:
        # leap-second alternatives: clamp-to-59 (+fraction) and 59.999999999
        out["leap_alternatives"] = [str(ns - NS), str((ns // NS) * NS - 1)]
    return out


_RFC = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})([Tt ])([0-9]{2}):([0-9]{2}):([0-9]{2})"
                  r"(\.[0-9]+)?([Zz]|[+-][0-9]{2}:[0-9]{2})", re.ASCII)


def _check_date(y, m, d):
    if not 1 <= m <= 12 or not 1 <= d <= mdays(y, m):
        raise Bad("impossible-date")


def _leap_tags(days, tod_int, off_s, tags):
    """tod_int: local seconds of the :59 second (second 60 -> 59). Determine real/nonreal."""
    utc = days * 86400 + tod_int - (off_s or 0)
    ud, us = divmod(utc, 86400)
    tags.add("leap-second")
    if us == 86399 and civil_from_days(ud) in LEAP_SECOND_DAYS and off_s is not None:
        tags.add("leap-real")
    else:
        tags.add("leap-nonreal")


def parse_rfc3339(s):
    m = _RFC.fullmatch(s)
    if not m:
        raise Bad("syntax")
    y, mo, d, sep, hh, mi, ss, frac, off = m.groups()
    y, mo, d, hh, mi, ss = map(int, (y, mo, d, hh, mi, ss))
    tags = set()
    if sep == "t":
        tags.add("lower-t")
    if sep == " ":
        tags.add("space-sep")
    _check_date(y, mo, d)
    if hh > 23:
        raise Bad("hour-range")
    if mi > 59:
        raise Bad("minute-range")
    if ss > 60:
        raise Bad("second-range")
    if off in "Zz":
        off_s = 0
        if off == "z":
            tags.add("lower-z")
    else:
        oh, om = int(off[1:3]), int(off[4:6])
        if oh > 23 or om > 59:
            raise Bad("offset-range")
        off_s = (oh * 3600 + om * 60) * (-1 if off[0] == "-" else 1)
        if off == "-00:00":
            tags.add("unknown-offset")
    if y == 0:
        tags.add("year-0000")
    fd = len(frac) - 1 if frac else 0
    if fd > 9:
        tags.add("frac>9")
    fr = Fraction(int(frac[1:]), 10**fd) if frac else Fraction(0)
    days = days_from_civil(y, mo, d)
    leap = ss == 60
    if leap:
        _leap_tags(days, hh * 3600 + mi * 60 + 59, off_s, tags)
    tod = Fraction(hh * 3600 + mi * 60 + ss) + fr
    return _result("rfc3339-valid", days, tod, off_s, tags, fd, leap)


# ---------------- ISO 8601 extension profile ----------------
_D_EXT = [
    (re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", re.ASCII), "cal"),
    (re.compile(r"([0-9]{4})-W([0-9]{2})-([1-7])", re.ASCII), "week"),
    (re.compile(r"([0-9]{4})-([0-9]{3})", re.ASCII), "ord"),
]
_D_BAS = [
    (re.compile(r"([0-9]{4})([0-9]{2})([0-9]{2})", re.ASCII), "cal"),
    (re.compile(r"([0-9]{4})W([0-9]{2})([1-7])", re.ASCII), "week"),
    (re.compile(r"([0-9]{4})([0-9]{3})", re.ASCII), "ord"),
]
_D_RED = [
    (re.compile(r"([0-9]{4})-([0-9]{2})", re.ASCII), "ym"),
    (re.compile(r"([0-9]{4})-W([0-9]{2})", re.ASCII), "yw"),
    (re.compile(r"([0-9]{4})W([0-9]{2})", re.ASCII), "yw"),
    (re.compile(r"([0-9]{4})", re.ASCII), "y"),
]
_FR = r"(?:[.,]([0-9]+))?"
_T_EXT = re.compile(r"([0-9]{2})(?::([0-9]{2})(?::([0-9]{2}))?)?" + _FR, re.ASCII)
_T_BAS = re.compile(r"([0-9]{2})(?:([0-9]{2})(?:([0-9]{2}))?)?" + _FR, re.ASCII)
_OFF = re.compile(r"Z|([+-])([0-9]{2})(?:(:)?([0-9]{2}))?", re.ASCII)


def _date_days(kind, g, tags):
    y = int(g[0])
    if kind == "cal":
        mo, d = int(g[1]), int(g[2])
        _check_date(y, mo, d)
        return days_from_civil(y, mo, d)
    if kind == "ord":
        o = int(g[1])
        tags.add("ordinal-date")
        if not 1 <= o <= (366 if is_leap(y) else 365):
            raise Bad("impossible-date")
        return days_from_civil(y, 1, 1) + o - 1
    if kind == "week":
        w, d = int(g[1]), int(g[2])
        tags.add("week-date")
        if not 1 <= w <= iso_weeks_in_year(y):
            raise Bad("impossible-date")
        return week_date_to_days(y, w, d)
    raise AssertionError(kind)


def parse_iso_ext(s):
    tags = set()
    # split date / time on 'T'
    if "T" in s:
        ds, ts = s.split("T", 1)
        if not ts:
            raise Bad("syntax")
    else:
        ds, ts = s, None
    fmt = None
    days = None
    for pats, f in ((_D_EXT, "ext"), (_D_BAS, "bas")):
        for rx, kind in pats:
            m = rx.fullmatch(ds)
            if m:
                days = _date_days(kind, m.groups(), tags)
                fmt = f
                break
        if days is not None:
            break
    if days is None:
        if ts is not None:
            raise Bad("syntax")
        for rx, kind in _D_RED:
            m = rx.fullmatch(ds)
            if m:
                g = m.groups()
                y = int(g[0])
                tags.add("reduced-date")
                if kind == "ym":
                    mo = int(g[1])
                    if not 1 <= mo <= 12:
                        raise Bad("impossible-date")
                    days = days_from_civil(y, mo, 1)
                elif kind == "yw":
                    w = int(g[1])
                    tags.add("week-date")
                    if not 1 <= w <= iso_weeks_in_year(y):
                        raise Bad("impossible-date")
                    days = week_date_to_days(y, w, 1)
                else:
                    days = days_from_civil(y, 1, 1)
                return _result("iso8601-extended-valid", days, Fraction(0), None, tags | {"local"}, 0, False)
        raise Bad("syntax")
    if ts is None:
        tags |= {"date-only", "local"}
        return _result("iso8601-extended-valid", days, Fraction(0), None, tags, 0, False)
    # time part: find offset suffix
    mo_ = re.search(r"(Z|[+-][0-9:]*)\Z", ts, re.ASCII)
    tpart, opart = (ts[:mo_.start()], mo_.group(0)) if mo_ else (ts, None)
    tfmt = None
    tm = _T_EXT.fullmatch(tpart)
    if tm and (tm.group(2) is None or ":" in tpart):
        tfmt = "ext" if ":" in tpart else "either"
    else:
        tm = _T_BAS.fullmatch(tpart)
        if tm:
            tfmt = "bas" if tm.group(2) is not None else "either"
    if not tm:
        # distinguish mixed basic/extended for a helpful reason
        raise Bad("syntax")
    if tfmt != "either" and tfmt != fmt:
        raise Bad("mixed-basic-extended")
    hh, mi, ss, fr = tm.groups()
    hh = int(hh)
    fd = len(fr) if fr else 0
    frv = Fraction(int(fr), 10**fd) if fr else Fraction(0)
    if fr and "," in tpart:
        tags.add("comma-frac")
    if mi is None:
        tags.add("reduced-time")
        if fr:
            tags.add("frac-hour")
        mi_i, ss_i, unit = 0, 0, 3600
    elif ss is None:
        tags.add("reduced-time")
        if fr:
            tags.add("frac-minute")
        mi_i, ss_i, unit = int(mi), 0, 60
    else:
        mi_i, ss_i, unit = int(mi), int(ss), 1
    if hh == 24:
        if mi_i or ss_i or frv:
            raise Bad("hour-range")
        tags.add("hour24")
    elif hh > 23:
        raise Bad("hour-range")
    if mi_i > 59:
        raise Bad("minute-range")
    if ss_i > 60 or (ss_i == 60 and unit != 1):
        raise Bad("second-range")
    off_s = None
    if opart is None:
        tags.add("local")
    elif opart == "Z":
        off_s = 0
    else:
        om = _OFF.fullmatch(opart)
        if not om:
            raise Bad("syntax")
        sign, oh, colon, omin = om.groups()
        if omin is None:
            tags.add("offset-hh")
        elif colon:
            if fmt != "ext":
                raise Bad("mixed-basic-extended")
        else:
            tags.add("offset-hhmm")
            if fmt != "bas":
                raise Bad("mixed-basic-extended")
        oh, omin = int(oh), int(omin or 0)
        if oh > 23 or omin > 59:
            raise Bad("offset-range")
        off_s = (oh * 3600 + omin * 60) * (-1 if sign == "-" else 1)
        if off_s == 0 and sign == "-":
            tags.add("unknown-offset")
    if fmt == "bas":
        tags.add("basic-format")
    if fd > 9:
        tags.add("frac>9")
    leap = ss_i == 60
    if leap:
        _leap_tags(days, hh * 3600 + mi_i * 60 + 59, off_s, tags)
    tod = Fraction(hh * 3600 + mi_i * 60 + ss_i) + frv * unit
    if unit != 1 and fr and (frv * unit * NS).denominator != 1:
        tags.add("frac-inexact")
    return _result("iso8601-extended-valid", days, tod, off_s, tags, fd, leap)


def classify(s):
    try:
        return parse_rfc3339(s)
    except Bad as e1:
        r1 = e1.reason
    try:
        return parse_iso_ext(s)
    except Bad as e2:
        r2 = e2.reason
    reasons = sorted({r for r in (r1, r2) if r != "syntax"}) or ["syntax"]
    return {"cls": "invalid", "reasons": reasons,
            "serious_if_accepted": bool(SERIOUS_INVALID & set(reasons)), "tags": []}


if __name__ == "__main__":
    for a in (sys.argv[1:] or [l.rstrip("\n") for l in sys.stdin]):
        print(json.dumps({"s": a, **classify(a)}, ensure_ascii=False))
