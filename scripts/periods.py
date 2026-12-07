#!/usr/bin/env python3
"""Time-grain arithmetic (regrouping and period comparison) shared by stats.py, charts.py and check. Standard library only.

Finds the smallest time grain of the data (day, week, month, quarter, year) and regroups it into larger grains.
Weeks are ISO weeks starting on Monday. Each group counts the days the data covers, to flag periods still in progress.
Grounds: references/knowledge/data-driven.md D35 (same weekdays and same months), X45 (multiples of 7 days), X57-X59 (decomposition, same period, moving average)
"""
import datetime as dt
import math
import re
import statistics

UNITS = ["day", "week", "month", "quarter", "year"]
NAMES = {"day": "day", "week": "week", "month": "month", "quarter": "quarter", "year": "year"}
COMPARE = {"day": "DoD", "week": "WoW", "month": "MoM", "quarter": "QoQ", "year": "YoY"}
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def parse_date(s):
    """Reads 2026-11-30, 2026-11 (month), 2026-Q4 (quarter), 2026-W48 (week), 2026 (year) as the first day of that period. (date, grain)"""
    s = str(s).strip()
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        return dt.date(int(m[1]), int(m[2]), int(m[3])), "day"
    m = re.fullmatch(r"(\d{4})-W(\d{1,2})", s)
    if m:
        return dt.date.fromisocalendar(int(m[1]), int(m[2]), 1), "week"
    m = re.fullmatch(r"(\d{4})-(\d{1,2})", s)
    if m:
        return dt.date(int(m[1]), int(m[2]), 1), "month"
    m = re.fullmatch(r"(\d{4})-?Q([1-4])", s)
    if m:
        return dt.date(int(m[1]), 3 * int(m[2]) - 2, 1), "quarter"
    m = re.fullmatch(r"(\d{4})", s)
    if m:
        return dt.date(int(m[1]), 1, 1), "year"
    raise ValueError(f"cannot read the date: {s} (use 2026-11-30, 2026-W48, 2026-11, 2026-Q4 or 2026)")


def grain_of(dates, hint=None):
    """Smallest grain of a date list. Daily dates that are all 7 days apart count as weekly."""
    if hint and hint != "day":
        return hint
    ds = sorted(set(dates))
    if len(ds) < 2:
        return hint or "day"
    gaps = {(b - a).days for a, b in zip(ds, ds[1:])}
    if min(gaps) == 1:
        return "day"
    if gaps <= {7, 14, 21}:
        return "week"
    if min(gaps) >= 28 and max(gaps) <= 31 * 2:
        return "month"
    if min(gaps) >= 89 and max(gaps) <= 92 * 2:
        return "quarter"
    if min(gaps) >= 365:
        return "year"
    return "day"


def start_of(d, unit):
    if unit == "day":
        return d
    if unit == "week":
        return d - dt.timedelta(days=d.weekday())
    if unit == "month":
        return d.replace(day=1)
    if unit == "quarter":
        return dt.date(d.year, 3 * ((d.month - 1) // 3) + 1, 1)
    return dt.date(d.year, 1, 1)


def end_of(start, unit):
    """Last day of the period."""
    if unit == "day":
        return start
    if unit == "week":
        return start + dt.timedelta(days=6)
    if unit == "month":
        nxt = dt.date(start.year + (start.month == 12), start.month % 12 + 1, 1)
        return nxt - dt.timedelta(days=1)
    if unit == "quarter":
        m = start.month + 3
        nxt = dt.date(start.year + (m > 12), (m - 1) % 12 + 1, 1)
        return nxt - dt.timedelta(days=1)
    return dt.date(start.year, 12, 31)


def label_of(start, unit, short=False):
    """Period label in the report language (locales/<code>/strings.json dates)."""
    import l10n
    D = l10n.load()["dates"]
    mon = D["months"][start.month - 1]
    fmt = lambda key, **kw: D[key].format(y=start.year, yy=f"{start.year % 100:02d}", m=start.month, mon=mon, **kw)
    if unit == "day":
        return l10n.month_day(start) if short else start.isoformat()
    if unit == "week":
        e = start + dt.timedelta(days=6)
        return f'{l10n.month_day(start)}{l10n.load()["number"]["range"]}{l10n.month_day(e)}' if short else D["week"].format(date=start.isoformat())
    if unit == "month":
        return fmt("month_short") if short else fmt("month")
    if unit == "quarter":
        q = (start.month - 1) // 3 + 1
        return fmt("quarter_short", q=q) if short else fmt("quarter", q=q)
    return f"{start.year}" if short else fmt("year")


def days_in(start, unit, grain):
    """How many data cells the period should hold (in the smallest grain)."""
    end = end_of(start, unit)
    if grain == "day":
        return (end - start).days + 1
    if grain == "week":
        return len({start_of(start + dt.timedelta(days=i), "week") for i in range((end - start).days + 1)})
    if grain == "month":
        return {"month": 1, "quarter": 3, "year": 12}[unit]
    if grain == "quarter":
        return {"quarter": 1, "year": 4}[unit]
    return 1


def resample(rows, unit, grain):
    """rows: [(date, value or (numerator, denominator))]. Regrouped as [{start, end, label, value or k/n, have, need, partial}]."""
    need_i = UNITS.index(unit) >= UNITS.index(grain)
    if not need_i:
        raise ValueError(f"the data is by {NAMES[grain]}, so it cannot be split by {NAMES[unit]}")
    buckets = {}
    for d, v in rows:
        key = start_of(d, unit)
        b = buckets.setdefault(key, {"start": key, "have": set(), "vals": []})
        b["have"].add(start_of(d, grain))
        b["vals"].append(v)
    out = []
    for key in sorted(buckets):
        b = buckets[key]
        vals = b["vals"]
        item = {"start": key, "end": end_of(key, unit), "label": label_of(key, unit), "short": label_of(key, unit, True),
                "have": len(b["have"]), "need": days_in(key, unit, grain)}
        if isinstance(vals[0], tuple):
            item["k"] = sum(v[0] for v in vals)
            item["n"] = sum(v[1] for v in vals)
            item["value"] = item["k"] / item["n"] if item["n"] else None
        else:
            item["value"] = sum(vals)
        item["partial"] = item["have"] < item["need"]
        out.append(item)
    return out


def available(grain, span_days):
    """Grains the data can be regrouped into. Larger grains with less than one full period are dropped."""
    out = []
    for u in UNITS[UNITS.index(grain):]:
        if u == grain or span_days >= {"week": 7, "month": 28, "quarter": 89, "year": 365}.get(u, 1):
            out.append(u)
    return out


def change(a, b):
    """Relative change from a to b. None when a is 0."""
    return None if not a else (b - a) / a


def same_period_last_year(series, item):
    """Same period last year (YoY): the group that started on the same day a year earlier. A partial period is marked to compare the same number of days."""
    try:
        target = item["start"].replace(year=item["start"].year - 1)
    except ValueError:
        target = item["start"] - dt.timedelta(days=365)
    for s in series:
        if s["start"] == target:
            return s
    return None


def moving_average(values, w=7):
    """Trailing mean over w cells. The first w-1 cells are None."""
    out = []
    for i in range(len(values)):
        win = values[max(0, i - w + 1):i + 1]
        out.append(sum(win) / w if len(win) == w and None not in win else None)
    return out


def weekday_index(days):
    """days: [(date, value)]. Weekday mean / overall mean, keyed 0 (Monday) to 6 (seasonal index). Uneven weekday counts are averaged."""
    by = {i: [] for i in range(7)}
    for d, v in days:
        by[d.weekday()].append(v)
    allm = statistics.fmean(v for _, v in days)
    return {i: (statistics.fmean(xs) / allm if xs and allm else None) for i, xs in by.items()}


def outliers(days, w=7, z=3.5):
    """Days whose ratio to the median of the same weekday over the previous 4 weeks stands out (robust z, MAD). [(date, value, expected, z)]"""
    by_date = dict(days)
    ratios = []
    for d, v in days:
        prev = [by_date.get(d - dt.timedelta(days=7 * k)) for k in range(1, 5)]
        prev = [p for p in prev if p]
        if len(prev) >= 3:
            exp = statistics.median(prev)
            ratios.append((d, v, exp, math.log(v / exp) if v > 0 and exp > 0 else -5.0))
    if len(ratios) < 10:
        return []
    med = statistics.median(r[3] for r in ratios)
    mad = statistics.median(abs(r[3] - med) for r in ratios) or 1e-9
    return [(d, v, e, 0.6745 * (r - med) / mad) for d, v, e, r in ratios if abs(0.6745 * (r - med) / mad) > z]


def window(data, start, end):
    """Sum of values within [start, end]. Rates sum (numerator, denominator). None when no cell falls inside."""
    vals = [v for d, v in data if start <= d <= end]
    if not vals:
        return None
    if isinstance(vals[0], tuple):
        return (sum(v[0] for v in vals), sum(v[1] for v in vals)), len(vals)
    return sum(vals), len(vals)


def shift_year(d, years=-1):
    try:
        return d.replace(year=d.year + years)
    except ValueError:
        return d.replace(year=d.year + years, day=28)


def weekday_mix(start, end):
    """Days per weekday in the period. Equal lengths with different weekend counts mix in a weekday effect."""
    out = [0] * 7
    d = start
    while d <= end:
        out[d.weekday()] += 1
        d += dt.timedelta(days=1)
    return out
