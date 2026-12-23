#!/usr/bin/env python3
"""Recomputes the numbers of a metric report. Standard library only.

Do not do the math in your head. Copy the values this script prints into the report. Formulas and sources: references/stats-checklist.md.

Usage:
  python3 -I scripts/stats.py ratio 210 1546              rate and 95% Wilson interval. With 0 events, also the rule of three upper bound
  python3 -I scripts/stats.py diff 248 2362 318 1546      difference of two rates, its interval and tests (the first is the base)
  python3 -I scripts/stats.py change 145 214              change in counts, percent change, multiple
  python3 -I scripts/stats.py per 14520000 10100 --vs 15570000 10850   value per person (mean amount) and the difference of two groups
  python3 -I scripts/stats.py back 10.5 --k 248           back-calculate the denominator from a rounded rate and the numerator (--n: the numerator)
  python3 -I scripts/stats.py threshold 210 0.10          counts out of n that let you say the rate cleared a threshold
  python3 -I scripts/stats.py threshold 9000 --vs 480 4000   counts that let you say higher or lower than a base group (previous period, control)
  python3 -I scripts/stats.py threshold 40 0.10 --expected 0.05   whether a re-judgment on 40 can pass or fall short at all, and how likely each is
  python3 -I scripts/stats.py size 0.136 0.16 --weekly-total 1546   sample per arm for comparing two rates, and the weeks it takes
                                                          (--weekly-total is the weekly inflow of all arms together, --weekly-per-arm of one arm;
                                                          count only the eligible people. --observe-days 7 adds the observation window)
  python3 -I scripts/stats.py mde 0.136 1546              smallest difference detectable with n per arm (MDE)
  python3 -I scripts/stats.py fpr --success-rate 0.12     false positive risk of a significant win, from the team's past success rate.
                                                          Without --success-rate, prints the published range of success rates, marked assumed
  python3 -I scripts/stats.py peek 10 28 --p 0.02         a test read at day 10 of 28: false win rate of two looks, and the p an early stop needs
  python3 -I scripts/stats.py project --done 300 10000 345 10000 --recent 150 5000 155 5000 --left 8000 --lift 0.10   a test in the middle: where it ends, the chance of reaching the goal, the line in counts, the cost of waiting
  python3 -I scripts/stats.py fade --early 90 3000 129 3000 --late 250 8000 252 8000   effect of B over A in an early and a late part, and whether it changed
                                                          (numerator and denominator of A, then of B)
  python3 -I scripts/stats.py cost 2400000 300 --goal 9000 --from 2000000 290 --next 4000000
                                                          cost per result with its interval, the results a goal needs, what the last extra spend bought,
                                                          and what the next budget has to bring
  python3 -I scripts/stats.py srm 5000 5200 --ratio 1:1   SRM (sample ratio mismatch) chi-square
  python3 -I scripts/stats.py srm 5000 5200 --tolerance   group size range that is not SRM for the same total (for judging a re-run)
  python3 -I scripts/stats.py mean --csv orders.csv --col revenue --by variant   mean of per-user values with a 95% confidence interval, and the difference interval for two groups
  python3 -I scripts/stats.py mean --sum 14520000 --n 10100 [--sd 3200]     with only a sum and a count, the mean only; with a standard deviation, the interval too
  python3 -I scripts/stats.py mix "ads:231/2178,other:17/184" "ads:300/1386,other:18/160"
                                                          splits the change of an overall rate into mix effect and rate effect (the first is the base)
  python3 -I scripts/stats.py mix --base "wk1=ads:231/2178,other:17/184" --base "wk2=ads:120/1400,other:9/150" --abnormal wk2 "ads:300/1386,other:18/160"
                                                          the same split against several labelled bases, with a table to cite and a warning when the base is abnormal
  python3 -I scripts/stats.py period --csv daily.csv --date date --value revenue [--where channel=search]
  python3 -I scripts/stats.py period --csv daily.csv --date date --k orders --n visitors   for a rate, the numerator and denominator columns
                                                          finds the smallest grain of the data, regroups it into larger grains and prints DoD, WoW, MoM, QoQ, YoY,
                                                          the 7-day moving average, weekday index, outliers and periods in progress. --spec prints a periods chart spec
  python3 -I scripts/stats.py xmr 410 430 520 498 ...     natural process limits (Wheeler XmR) of a weekly count and the signals of the latest point
  python3 -I scripts/stats.py xmr --rates 7/152,0/45,...  the same for a rate with changing denominators (Laney p')
  python3 -I scripts/stats.py xmr --rates ... --baseline 14 --judge 7 --target 0.40
                                                          limits from the first 14 points, judged on the last 7: common or special cause, and target assurance.
                                                          --lower-better reverses the good side, --neutral names the direction only (counts that ad spend buys)
  python3 -I scripts/stats.py pace 153 46 369 --target 700 --left 4
                                                          pace needed per period to reach a target. Under 8 points it gives no trend and no target-reach call
Run without arguments, it prints this help and exits with code 2 (like the other scripts).
Common options: --level 0.95 (interval), --alpha 0.05, --power 0.8, --one-sided
                --comparisons 6 (with six metrics or segments compared, divides alpha by six: wider intervals, larger samples. Bonferroni correction)
"""
import argparse
import ast
import itertools
import math
import operator
import os
import re
import sys
from statistics import NormalDist

sys.dont_write_bytecode = True  # the skill folder may be shared or read-only
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I leaves the script folder off the path
import l10n  # noqa: E402

N01 = NormalDist()


def pct(x, d=2):
    return f"{100 * x:.{d}f}%"


def pp(x, d=2):
    return f"{100 * x:+.{d}f} pp"


def psmall(p):
    return "< 1e-12" if p < 1e-12 else f"= {p:.4g}"


class Bad(Exception):
    """Input that cannot be computed. main reports it in one line and exits with code 2."""


def need(ok, msg):
    if not ok:
        raise Bad(msg)


def need_frac(k, n, what="rate"):
    need(n >= 1 and 0 <= k <= n, f"{what}: the denominator must be 1 or more, and the numerator between 0 and the denominator (got {num(k)}/{num(n)})")


def need_rate(p, what):
    need(0 < p < 1, f"{what} must be a rate between 0 and 1 (0.10 for 10%). Got {p:g}")


def lvl(level):
    return f"{100 * level:.2f}".rstrip("0").rstrip(".") + "%"


def num(x):
    return f"{x:,.0f}" if abs(x - round(x)) < 1e-9 else f"{x:,.2f}"


def wilson(k, n, level=0.95):
    """Wilson score interval. Wilson (1927), Brown, Cai, DasGupta (2001)."""
    if n <= 0:
        return (float("nan"), float("nan"))
    z = N01.inv_cdf(1 - (1 - level) / 2)
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, mid - half), min(1.0, mid + half))


def newcombe(k1, n1, k2, n2, level=0.95):
    """Interval for the difference of two rates (p2 - p1). Newcombe (1998) method 10."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1, level)
    l2, u2 = wilson(k2, n2, level)
    d = p2 - p1
    return (d - math.sqrt((p2 - l2) ** 2 + (u1 - p1) ** 2), d + math.sqrt((u2 - p2) ** 2 + (p1 - l1) ** 2))


def ztest(k1, n1, k2, n2):
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return (0.0, 1.0)
    z = (k2 / n2 - k1 / n1) / se
    return (z, 2 * (1 - N01.cdf(abs(z))))


def lchoose(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher(k1, n1, k2, n2):
    """Fisher exact test (two-sided). Sums the probabilities of tables no more likely than the observed one."""
    m = k1 + k2
    lo, hi = max(0, m - n2), min(m, n1)
    base = lchoose(n1 + n2, m)
    logp = lambda x: lchoose(n1, x) + lchoose(n2, m - x) - base
    obs = logp(k1)
    return min(1.0, sum(math.exp(logp(x)) for x in range(lo, hi + 1) if logp(x) <= obs + 1e-9))


def size_two(p1, p2, alpha=0.05, power=0.8, one_sided=False):
    """Sample per arm for a two-rate z test. Pooled variance under the null, separate variances under the alternative."""
    za = N01.inv_cdf(1 - (alpha if one_sided else alpha / 2))
    zb = N01.inv_cdf(power)
    pb = (p1 + p2) / 2
    a = za * math.sqrt(2 * pb * (1 - pb))
    b = zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return (a + b) ** 2 / (p2 - p1) ** 2


def size_with_history(p1, p2, have, alpha=0.05, power=0.8, one_sided=False):
    """New sample needed when the base side is already in hand (have), or None when no amount of new data is enough."""
    za, zb = N01.inv_cdf(1 - (alpha if one_sided else alpha / 2)), N01.inv_cdf(power)
    def enough(n):
        pb = (p1 * have + p2 * n) / (have + n)
        return za * math.sqrt(pb * (1 - pb) * (1 / have + 1 / n)) + zb * math.sqrt(p1 * (1 - p1) / have + p2 * (1 - p2) / n) <= abs(p2 - p1)
    return edge(enough, 1, 10 ** 9)


def gammq(a, x):
    """Regularized upper incomplete gamma function Q(a, x). Used for chi-square tail probabilities."""
    if x <= 0:
        return 1.0
    if x < a + 1:
        term = total = 1.0 / a
        ap = a
        for _ in range(500):
            ap += 1
            term *= x / ap
            total += term
            if abs(term) < abs(total) * 1e-14:
                break
        return 1.0 - total * math.exp(-x + a * math.log(x) - math.lgamma(a))
    tiny = 1e-300
    b = x + 1 - a
    c = 1 / tiny
    d = 1 / b
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = tiny if abs(d) < tiny else d
        c = b + an / c
        c = tiny if abs(c) < tiny else c
        d = 1 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-14:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


XMR_MIN, XMR_FIRM, RUN = 6, 17, 8  # fewer than 6 points: no limits; under 17: provisional (Deming Alliance); 8 in a row on one side


def xmr(values):
    """Natural process limits from the values themselves (Wheeler): mean ± 2.66 × average moving range.
    Returns None under XMR_MIN points, else dict(center, upper, lower, firm)."""
    xs = [float(v) for v in values if v is not None]
    if len(xs) < XMR_MIN:
        return None
    mr = sum(abs(b - a) for a, b in zip(xs, xs[1:])) / (len(xs) - 1)
    c = sum(xs) / len(xs)
    lo = c - 2.66 * mr
    return {"center": c, "upper": c + 2.66 * mr, "lower": max(lo, 0.0) if min(xs) >= 0 else lo, "firm": len(xs) >= XMR_FIRM}


def laney(pairs):
    """What Laney p' limits are built from, for rates whose denominators change: the overall rate, and sigma_z from the moving range of the
    standardized rates. It corrects the false alarms of plain binomial limits on large samples (overdispersion). rate_limits turns it into limits.
    pairs: [(k, n), ...]. Returns None under XMR_MIN points."""
    ps = [(k, n) for k, n in pairs if n]
    if len(ps) < XMR_MIN:
        return None
    events, total = sum(k for k, _ in ps), sum(n for _, n in ps)
    pbar = events / total
    sz = 0.0
    if 0 < pbar < 1:
        z = [(k / n - pbar) / math.sqrt(pbar * (1 - pbar) / n) for k, n in ps]
        sz = sum(abs(b - a) for a, b in zip(z, z[1:])) / (len(z) - 1) / 1.128
    calm = sz < 1 and min(events, total - events) < RARE * len(ps)  # periods of a few events are mostly alike, which does not mean that they vary less than chance
    return {"center": pbar, "sigma_z": 1.0 if calm else sz, "calm": calm, "base_k": events, "base_total": total, "firm": len(ps) >= XMR_FIRM}


RARE = 5            # an expected count under this: the normal curve behind Laney's limits does not hold, so the limit is a count
ONE_SIDE = 0.00135  # the chance outside three sigma on one side
PERIOD = 10 ** 6    # a rare count is read as a rate on this many chances in every period


def few(lim, n):
    """Whether fewer than RARE events, or fewer than RARE non-events, are expected among n at the baseline's rate, or stand in the baseline itself."""
    return round(min(lim["center"], 1 - lim["center"]) * min(n, lim["base_total"]), 6) < RARE  # rounded, or five events and five non-events read apart


def rare_counts(base, values):
    """Whether these are counts too rare for an XmR chart, which needs an average above 1.0 (Wheeler): whole numbers averaging under 1 in the baseline.
    https://www.qualitydigest.com/static/magazine/dec96/toolkit.html"""
    return sum(base) < len(base) and all(v >= 0 and float(v).is_integer() for v in values)


def rate_limits(lim, n, least=0.0):
    """(lower, upper) of a rate on n: Laney's p' limits from the baseline lim. The baseline is a sample too, so its size widens them a little
    (6% after eight equal periods). Where the expected count is small they are never narrower than what Fisher's exact test calls ordinary.
    A large period after calm ones of a few events gets the narrower of the two: the normal curve would let a stop pass.
    least: the smallest sigma_z to use."""
    c = lim["center"]
    half = 3 * math.sqrt(c * (1 - c) * (1 / n + 1 / lim["base_total"])) * max(least, lim["sigma_z"])
    lo, up = max(0.0, c - half), min(1.0, c + half)
    small = few(lim, n)
    if small or lim["calm"]:
        n = round(n)
        a, b = ordinary(round(lim["base_k"]), round(lim["base_total"]), n)
        lo, up = (min(lo, a / n), max(up, b / n)) if small else (max(lo, a / n), min(up, b / n))
    return lo, up


def ordinary(k0, n0, n):
    """Fewest and most events among n that are no surprise after k0 events among n0: Fisher's exact test, each side at ONE_SIDE."""
    def choose(a, b):
        return math.lgamma(a + 1) - math.lgamma(b + 1) - math.lgamma(a - b + 1)

    def tail(k, step):
        """Chance of k or more (step 1), or of k or fewer (step -1), events among n when k0 + k fall on n0 + n people at random."""
        i, sum_, all_ = k, 0.0, choose(n0 + n, k0 + k)
        while 0 <= i <= n and 0 <= k0 + k - i <= n0:
            term = math.exp(choose(n, i) + choose(n0, k0 + k - i) - all_)
            sum_ += term
            if term <= 1e-9 * sum_:
                break
            i += step
        return sum_

    def furthest(ok, far):
        """The largest step from 0 to far that is still ordinary."""
        near = 0
        while near < far:
            mid = (near + far + 1) // 2
            near, far = (mid, far) if ok(mid) else (near, mid - 1)
        return near
    mean = min(n, round(k0 * n / n0))
    return mean - furthest(lambda j: tail(mean - j, -1) >= ONE_SIDE, mean), mean + furthest(lambda j: tail(mean + j, 1) >= ONE_SIDE, n - mean)


MIN_N = 30      # a rate on fewer than this many is not judged: left out of limits, lines and scales, drawn hollow
TREND_MIN = 8   # fewer points than this: no trend and no target-reach call (Wheeler; NHS Making Data Count asks for 15 or more)


def fits(baseline, judge, periods):
    """Whether declared windows fit into that many periods. A series no longer than its judged window has too little history, which is no slip."""
    return baseline is None or periods <= judge or 1 <= baseline <= periods - judge


def spc(values=None, pairs=None, baseline=None, judge=1, higher=True, target=None, min_n=MIN_N, count=True):
    """One signal rule for every chart of a report: limits from the baseline window, judged on the judge window. Wheeler's two main rules:
    a judged point outside the limits, or RUN in a row up to the latest on one side of the center. Where events are rare, a judged window is also added up.
    values: counts, or pairs: [(k, n), ...] for rates. None entries and rates on fewer than min_n are left out and counted in "dropped".
    count: False when whole numbers are measured and not counted (days, a percent without its n).
    baseline: how many of the first periods build the limits (default: all but the judged ones). judge: how many of the last periods are judged.
    higher: True if up is good, False if down is good, None when the direction is neither (a count that spend buys).
    Returns cause 'short' | 'common' | 'special', side, sense ('improvement', 'concern', 'increase', 'decrease'),
    the limits at the last judged point, and assurance against the target ('pass', 'fail', 'vary') in NHS Making Data Count terms.
    side_i: for each usable point "above" or "below" its own limits, or None. Charts draw from it, so a point and its verdict cannot disagree.
    together: (k, n, fewest, most) of the judged window when only its periods added up are out of line (rare events), with what chance gives for that total.
    n is None for a count."""
    judge, is_rate = max(1, int(judge)), pairs is not None
    raw_pts = list(pairs if is_rate else values)
    if is_rate:
        idx = [i for i, p in enumerate(raw_pts) if p is not None and p[1] and p[1] >= min_n]
        usable = [tuple(raw_pts[i]) for i in idx]
        xs = [k / n for k, n in usable]
    else:
        idx = [i for i, v in enumerate(raw_pts) if v is not None]
        usable = xs = [float(raw_pts[i]) for i in idx]
    # A period left out makes its own window shorter, or one after a known change would slip into the baseline. With none left to judge, the latest usable period is judged
    judged = sum(i >= len(raw_pts) - judge for i in idx) or min(1, len(xs))
    base_n = min(len(xs) if baseline is None else sum(i < int(baseline) for i in idx), len(xs) - judged)
    if count and not is_rate and rare_counts(xs[:base_n], xs):
        r = spc(pairs=[None if v is None else (int(v), PERIOD) for v in raw_pts], baseline=baseline, judge=judge, higher=higher,
                target=None if target is None else target / PERIOD)
        back = lambda v: None if v is None else round(v * PERIOD, 6)
        return dict(r, center=back(r["center"]), lower=back(r["lower"]), upper=back(r["upper"]), together=r["together"] and (r["together"][0], None, *r["together"][2:]),
                    limits_i=r["limits_i"] and [(back(a), back(b)) for a, b in r["limits_i"]])
    dropped = len(raw_pts) - len(usable)
    out = {"kind": "Laney p'" if is_rate else "XmR", "cause": "short", "key": "short", "side": None, "sense": None, "out_above": 0, "out_below": 0,
           "run_n": 0, "center": None, "lower": None, "upper": None, "base_n": base_n, "judge_n": judged, "firm": False,
           "dropped": dropped, "assurance": None, "points": len(xs), "idx": idx, "limits_i": None, "side_i": None, "run": None, "together": None}
    lim = laney(usable[:base_n]) if is_rate else xmr(usable[:base_n])
    if lim is None:
        return out
    c = lim["center"]
    rare = is_rate and few(lim, usable[-1][1])
    if rare:
        out["kind"] = "Fisher exact"

    limits = [rate_limits(lim, n) for _, n in usable] if is_rate else [(lim["lower"], lim["upper"])] * len(xs)
    side_i = ["above" if x > hi else "below" if x < lo else None for x, (lo, hi) in zip(xs, limits)]
    sides = [s for s in side_i[-judged:] if s]
    above, below = sides.count("above"), sides.count("below")
    side_of = lambda v: "above" if v > c else "below" if v < c else None
    s_last, run_n = side_of(xs[-1]), 0
    for v in reversed(xs):
        if s_last and side_of(v) == s_last:
            run_n += 1
        else:
            break
    run = s_last if run_n >= RUN else None
    # Where events are rare a row of zeros is routine, and one period can hardly leave its limits. So periods are also read together:
    # a run without RUN periods of a usual size counts only when its events are no longer ordinary after the baseline before it, and a judged window is one long period
    total = lambda points: [sum(x) for x in zip(*points)]
    if run and is_rate and sum(not few(lim, n) for _, n in usable[-run_n:]) < RUN:
        (k, n), (k0, n0) = total(usable[-run_n:]), total(usable[:min(base_n, len(xs) - run_n)])
        a, b = ordinary(round(k0), round(n0), round(n))
        run = run if not a <= k <= b else None
    if rare and judged > 1 and not sides:
        k, n = total(usable[-judged:])
        a, b = rate_limits(lim, n, least=1.0)  # periods added up vary at least as much as chance makes them
        if not a <= k / n <= b:
            sides, out["together"] = ["above" if k / n > b else "below"], (k, n, math.ceil(round(a * n, 6)), math.floor(round(b * n, 6)))
    side = ("above" if above > below else "below" if below > above else sides[-1]) if sides else run
    lo, hi = limits[-1]
    out.update(center=c, lower=lo, upper=hi, firm=lim["firm"], out_above=above, out_below=below, run_n=run_n, run=run, side=side,
               limits_i=limits, side_i=side_i)
    if side is None:
        out.update(cause="common", key="none")
    else:
        sense = ("increase" if side == "above" else "decrease") if higher is None else ("improvement" if (side == "above") == bool(higher) else "concern")
        out.update(cause="special", sense=sense, key=side if sides else "run_" + side)
    # Assurance describes a stable process. While a special cause is in the judged window the old limits no longer describe it, so no assurance is given
    if target is not None and higher is not None and out["cause"] == "common":
        if (lo >= target) if higher else (hi <= target):
            out["assurance"] = "pass"
        elif (hi < target) if higher else (lo > target):
            out["assurance"] = "fail"
        elif not rare or any((x < target) if higher else (x > target) for x in xs):  # few events and no miss so far: no call either way
            out["assurance"] = "vary"
    return out


def pace(values, target, left, higher=True, level=0.95):
    """Progress to a target. Always: the pace needed per period from the latest value. Only from TREND_MIN points:
    a straight-line trend with a prediction interval at the target period, and whether it reaches the target.
    Under TREND_MIN points the call is 'hold': two or three points are not a trend."""
    # An empty period keeps its place on the time axis: the trend is fitted on the real period numbers, so a gap
    # neither pulls the later points closer nor shortens the run to the target date
    at = [(i, float(v)) for i, v in enumerate(values) if v is not None]
    need(len(at) >= 1, "give at least one value")
    need(left > 0, "--left is the number of periods left until the target date (1 or more)")
    ix, xs = [i for i, _ in at], [v for _, v in at]
    x0 = len(values) - 1 + left
    steps = [(b - a) / (j - i) for (i, a), (j, b) in zip(at, at[1:])]
    out = {"points": len(xs), "latest": xs[-1], "target": target, "left": left, "need": (target - xs[-1]) / (x0 - ix[-1]),
           "seen": (min(steps), max(steps)) if steps else None, "call": "hold", "forecast": None, "lower": None, "upper": None,
           "gaps": len(values) - len(xs)}
    if (xs[-1] >= target) if higher else (xs[-1] <= target):
        out["call"] = "met"
        return out
    if len(xs) < TREND_MIN:
        return out
    n = len(xs)
    mx, my = sum(ix) / n, sum(xs) / n
    sxx = sum((i - mx) ** 2 for i in ix)
    slope = sum((i - mx) * (x - my) for i, x in at) / sxx
    resid = [x - (my + slope * (i - mx)) for i, x in at]
    s_ = math.sqrt(sum(r * r for r in resid) / (n - 2))
    fc = my + slope * (x0 - mx)
    half = t_inv(1 - (1 - level) / 2, n - 2) * s_ * math.sqrt(1 + 1 / n + (x0 - mx) ** 2 / sxx)
    out.update(forecast=fc, lower=fc - half, upper=fc + half, slope=slope)
    good_lo, good_hi = (fc - half, fc + half) if higher else (-(fc + half), -(fc - half))
    t = target if higher else -target
    out["call"] = "reach" if good_lo >= t else "miss" if good_hi < t else "unsure"
    return out


def cmd_pace(a):
    r = pace([None if v.strip().lower() in ('', '-', 'none', 'na') else float(v) for v in a.values], a.target, a.left, higher=not a.lower_better, level=a.level)
    print(f"latest          {r['latest']:,.2f}  ({r['points']} points)")
    print(f"target          {r['target']:,.2f}  in {r['left']} periods")
    if r["call"] == "met":
        print("already at the target")
        return 0
    print(f"pace needed     {r['need']:+,.2f} per period")
    if r["seen"]:
        print(f"seen so far     {r['seen'][0]:+,.2f} to {r['seen'][1]:+,.2f} per period")
    if r["call"] == "hold":
        print(f"call            hold: {r['points']} points. A trend and a target-reach call need {TREND_MIN} or more. Show the pace needed only")
        return 0
    print(f"trend           {r['slope']:+,.2f} per period; at the target date {r['forecast']:,.2f} ({lvl(a.level)} prediction interval {r['lower']:,.2f} ~ {r['upper']:,.2f})")
    print("call            " + {"reach": "the whole interval is past the target: on course",
                                "miss": "the whole interval is short of the target: not on course",
                                "unsure": "the interval straddles the target: cannot tell"}[r["call"]])
    return 0


def cmd_xmr(a):
    if a.rates:
        pairs = []
        for t in a.rates.split(","):
            k, n = (int(x) for x in t.strip().split("/"))
            need_frac(k, n)
            pairs.append((k, n))
        data, last, show = {"pairs": pairs}, pairs[-1][0] / pairs[-1][1], pct
        need(len(pairs) >= 2, "give at least two periods")
    else:
        xs = [float(v) for v in a.values]
        need(len(xs) >= 2, "give at least two periods")
        data, last, show = {"values": xs}, xs[-1], (lambda v: f"{v:,.1f}")
    points = len(pairs if a.rates else xs)
    need(fits(a.baseline, a.judge, points), f"--baseline {a.baseline} and --judge {a.judge} do not fit in {points} points")
    r = spc(**data, baseline=a.baseline, judge=a.judge, higher=None if a.neutral else not a.lower_better, target=a.target, count=not a.measure)
    windows = a.baseline or a.judge != 1 or a.target is not None or a.neutral or a.lower_better
    if r["dropped"]:
        print(f"left out        {r['dropped']} points (empty, or a rate on fewer than {MIN_N})")
    if a.rates and pairs[-1][1] < MIN_N:
        print(f"latest          {pairs[-1][0]}/{pairs[-1][1]} is one of them. It is not judged: say 'sample too small' instead of a signal")
        if not windows:
            return 0
    if not a.rates and r["kind"] == "Fisher exact":
        print("read as counts  whole numbers that average under 1 a period. For days, hours or percentages add --measure")
    if r["cause"] == "short":
        print(f"{r['base_n']} usable points in the baseline: limits need {XMR_MIN}. Say 'too little history' instead of a signal" if windows else
              f"{r['points']} points: natural process limits need {XMR_MIN} before the latest one. Say 'too little history' instead of a signal")
        return 0
    if windows:
        print(f"{r['kind']} limits   baseline: the first {r['base_n']} points, judged: the last {r['judge_n']}. center {show(r['center'])}, limits at the latest {show(r['lower'])} ~ {show(r['upper'])}"
              + ("" if r["firm"] else f"  (provisional under {XMR_FIRM})"))
        print(f"outside         {r['out_above']} above, {r['out_below']} below in the judged window; {r['run_n']} in a row on one side of the center")
        if r["together"]:
            k, n, lo, hi = r["together"]
            print(f"together        {f'{k:,}/{n:,}' if n else f'{k:,}'} in the judged window{f' ({pct(k / n)})' if n else ''} is {r['side']} the limits for that many ({lo:,} to {hi:,})")
        behind = f", on the last value with a sample of {MIN_N} or more" if a.rates and pairs[-1][1] < MIN_N else ""
        print("cause           " + ("common cause variation: do not explain single moves" if r["cause"] == "common" else f"special cause ({r['sense']})") + behind)
        if r["assurance"]:
            print("assurance       " + {"pass": "the limits sit entirely on the good side of the target: target assured",
                                        "fail": "the limits sit entirely short of the target: not achievable without changing the process",
                                        "vary": "the limits straddle the target: hit and miss"}[r["assurance"]])
        return 0
    r1, run, n = r["side_i"][-1], r["run"], r["run_n"]
    print(f"{r['kind']} limits   from the {r['base_n']} periods before the latest. center {show(r['center'])}, limits for the latest {show(r['lower'])} ~ {show(r['upper'])}  ({r['base_n']} points"
          + ("" if r["firm"] else f", provisional under {XMR_FIRM}") + ")")
    print(f"latest          {show(last)}")
    print(f"rule 1          " + (f"signal: the latest point is {r1} the limits" if r1 else "no signal: inside the limits (routine variation)"))
    print(f"run of {RUN}        " + (f"signal: {n} in a row {run} the center" if run else f"no signal ({n} in a row on one side)"))
    if not (r1 or run):
        print("  Routine variation. Do not explain a single week's move; WBR owners say 'nothing to see here'.")
    return 0


def cmd_ratio(a):
    k, n = a.k, a.n
    need_frac(k, n)
    p = k / n
    lo, hi = wilson(k, n, a.level)
    lv = lvl(a.level)
    print(f"rate            {pct(p)}  ({num(k)}/{num(n)})")
    print(f"{lv} Wilson CI   {pct(lo)} ~ {pct(hi)}  (width {100 * (hi - lo):.2f} pp)")
    if k == 0 or k == n:
        tail = 1 - a.level
        exact = 1 - tail ** (1 / n)
        side = "upper bound" if k == 0 else "lower bound"
        show = (lambda v: pct(v)) if k == 0 else (lambda v: pct(1 - v))
        what = "never occurred" if k == 0 else "always occurred"
        coef = -math.log(tail)
        rule = f"rule of three {show(3 / n)} (3/{num(n)})" if abs(a.level - 0.95) < 1e-9 else f"approximation {show(coef / n)} ({coef:.1f}/{num(n)})"
        print(f"{what}: one-sided {lv} {side}  {rule}, exact {show(exact)}")
        print("  Zero events is not 0%. Report it with the upper bound, and first check that tracking works (Twyman's law).")
    if n < 30:
        print(f"  n is {num(n)}, so the interval is wide. Do not judge on this rate alone.")
    one = 100 * p
    print(f"write as        {one:.1f}% ({num(k)}/{num(n)}, {lv} CI {100 * lo:.1f}~{100 * hi:.1f}%)")
    return 0


def cmd_diff(a):
    k1, n1, k2, n2 = a.k1, a.n1, a.k2, a.n2
    need_frac(k1, n1, "base")
    need_frac(k2, n2, "comparison")
    p1, p2 = k1 / n1, k2 / n2
    lo, hi = newcombe(k1, n1, k2, n2, a.level)
    z, pz = ztest(k1, n1, k2, n2)
    lv = lvl(a.level)
    print(f"base            {pct(p1)}  ({num(k1)}/{num(n1)})  CI {pct(wilson(k1, n1, a.level)[0])} ~ {pct(wilson(k1, n1, a.level)[1])}")
    print(f"comparison      {pct(p2)}  ({num(k2)}/{num(n2)})  CI {pct(wilson(k2, n2, a.level)[0])} ~ {pct(wilson(k2, n2, a.level)[1])}")
    print(f"difference      {pp(p2 - p1)}  {lv} CI {pp(lo)} ~ {pp(hi)}")
    if p1 > 0:
        print(f"relative change {100 * (p2 - p1) / p1:+.1f}%  ({p2 / p1:.2f}x)")
    m = a.comparisons
    adj = (lambda p: f", p adjusted for {m} comparisons {psmall(min(1.0, p * m))}") if m > 1 else (lambda p: "")
    before = "unadjusted " if m > 1 else ""
    print(f"z test          z = {z:.2f}, {before}p {psmall(pz)} (two-sided){adj(pz)}")
    exp_min = min(n1, n2) * min((k1 + k2), (n1 + n2 - k1 - k2)) / (n1 + n2)
    if exp_min < 5 or min(k1, k2, n1 - k1, n2 - k2) < 5:
        pf = fisher(k1, n1, k2, n2)
        print(f"Fisher exact    {before}p {psmall(pf)}{adj(pf)} (expected cell counts are small, so use this instead of the z test)")
    if m > 1:
        print(f"  {m} comparisons were made, so judge by the interval and the adjusted p. Do not call it significant from the unadjusted p alone.")
    if lo <= 0 <= hi:
        print("  The interval includes 0. Do not claim a direction; write 'this sample could not confirm a difference'.")
    else:
        print("  The interval excludes 0. Chance is an unlikely explanation, but this calculation does not tell the cause.")
        print("  If this is the goal metric of an experiment and you would ship on it, also run `fpr` (false positive risk, X61).")
    return 0


def fpr(rate, alpha, power, one_sided):
    # Kohavi, Deng, Vermeer (KDD 2022): a two-sided test wins in the expected direction at alpha / 2
    a = alpha if one_sided else alpha / 2
    return a * (1 - rate) / (a * (1 - rate) + power * rate)


# Table 2 of Kohavi, Deng, Vermeer (2022)
PUBLISHED_SUCCESS = ((0.08, "Airbnb Search"), (0.10, "Booking.com, Google Ads, Netflix"), (0.15, "Bing"), (0.20, "Avinash Kaushik"), (0.33, "Microsoft"))


def cmd_fpr(a):
    side = "one-sided" if a.one_sided else "two-sided"
    given = "given" if a.power_given else "assumed: pass --test to use the power this test had"
    if a.test:
        base, rel, n = a.test
        need_rate(base, "the base rate")
        need(0 < base * (1 + rel) < 1 and rel != 0 and n >= 2, "--test takes the base rate, the relative lift worth finding (0.10) and the sample per arm")
        p2 = base * (1 + rel)
        se = math.sqrt((base * (1 - base) + p2 * (1 - p2)) / n)
        a.power = N01.cdf(abs(p2 - base) / se - N01.inv_cdf(1 - a.alpha / (1 if a.one_sided else 2)))
        given = f"of this test for {100 * rel:+g}% on {pct(base)} with {n:,.0f} per arm"
    print(f"alpha {a.alpha:g} {side}, power {a.power:.2f} ({given})  (FPR = P(no real effect | significant win))")
    if a.success_rate is not None:
        need_rate(a.success_rate, "--success-rate")
        r = fpr(a.success_rate, a.alpha, a.power, a.one_sided)
        print(f"false positive risk {pct(r, 1)}  (success rate {pct(a.success_rate, 1)}, given)")
    else:
        print("no --success-rate given, so these are assumed values from published success rates (X61):")
        for rate, label in PUBLISHED_SUCCESS:
            print(f"  success rate {pct(rate, 0):>4}  false positive risk {pct(fpr(rate, a.alpha, a.power, a.one_sided), 1):>6}  ({label})")
        r = fpr(0.10, a.alpha, a.power, a.one_sided)
        print(f"default for the report: {pct(r, 1)} (success rate 10%, assumed)")
    print(f"  It holds for a win with p below {a.alpha:.3g}. Write it next to the p-value of that goal metric. It is not the chance the result is wrong in general;")
    print("  it is the share of significant wins that would be false, given how often ideas really work.")
    print("  Low power raises it, so state the power beside it. A surprising or very large lift needs")
    print("  a very low p-value, or a rerun or holdout, before a wide rollout (stats-checklist section 5).")
    return 0


def cmd_change(a):
    x, y = a.a, a.b
    diff = y - x
    print("change          " + (f"{diff:+,.0f}" if abs(diff - round(diff)) < 1e-9 else f"{diff:+,.2f}") + f"  ({num(x)} to {num(y)})")
    if x != 0:
        print(f"percent change  {100 * (y - x) / x:+,.1f}%")
        print(f"multiple        {y / x:,.2f}x")
    else:
        print("The base is 0, so there is no percent change or multiple. Report the actual counts.")
    if min(abs(x), abs(y)) < 30:
        print("  The base is below 30. Report the actual counts along with the percent change.")
    return 0


def cmd_per(a):
    if a.count <= 0:
        print("the divisor must be greater than 0")
        return 2
    base = a.total / a.count
    print(f"per person      {base:,.2f}  ({num(a.total)} / {num(a.count)})")
    if a.vs:
        t2, c2 = a.vs
        if c2 <= 0:
            print("the divisor must be greater than 0")
            return 2
        other = t2 / c2
        print(f"comparison      {other:,.2f}  ({num(t2)} / {num(c2)})")
        print(f"difference      {other - base:+,.2f}" + (f"  ({100 * (other - base) / base:+.1f}%)" if base else ""))
    print("  A sum and a count alone give no interval. With amounts, a few people can move the mean a lot.")
    print("  For an interval, get the variance of per-user values or the raw data. Without them, report the value and state 'no interval'.")
    return 0


def cmd_back(a):
    d = a.decimals
    target = round(a.pct, d)
    hit = lambda k, n: n > 0 and round(100 * k / n, d) == target
    if a.k is not None:
        k = a.k
        if target <= 0:
            print("with a rate of 0 the denominator cannot be back-calculated")
            return 2
        c = 100 * k / target
        cand = [n for n in range(max(1, int(c * 0.9)), int(c * 1.1) + 2) if hit(k, n)]
        if not cand:
            print("no denominator fits. Check whether the numerator or the rate is defined differently.")
            return 1
        mid = round(c)
        print(f"denominator     {num(min(cand))} ~ {num(max(cand))}  (middle {num(mid)})")
        print(f"  The range of denominators that round to {a.pct}%. In the report, write 'about {num(mid)} (back-calculated)'.")
    elif a.n is not None:
        n = a.n
        cand = [k for k in range(0, n + 1) if hit(k, n)]
        if not cand:
            print("no numerator fits. Check whether the denominator or the rate is defined differently.")
            return 1
        print(f"numerator       {num(min(cand))} ~ {num(max(cand))}")
        print("  In the report, write 'about N (back-calculated)'.")
    else:
        print("give either --k or --n")
        return 2
    return 0


def edge(ok, lo, hi):
    """The smallest k where ok(k) is True, when ok turns from False to True once. None if there is none."""
    if not ok(hi):
        return None
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def cmd_threshold(a):
    n = a.n
    need(n >= 1, f"the sample must be 1 or more (got {n})")
    if a.vs:
        k0, n0 = a.vs
        need_frac(k0, n0, "base group")
        lv = lvl(a.level)
        up = edge(lambda k: newcombe(k0, n0, k, n, a.level)[0] > 0, 0, n)
        first_not_below = edge(lambda k: newcombe(k0, n0, k, n, a.level)[1] >= 0, 0, n)
        down = None if first_not_below == 0 else (n if first_not_below is None else first_not_below - 1)
        print(f"base {pct(k0 / n0)} ({num(k0)}/{num(n0)}), sample to compare {num(n)}")
        if up is not None:
            print(f"whole {lv} CI of the difference above 0   {num(up)} or more ({pct(up / n)})  then say 'higher than the base'")
        else:
            print(f"whole {lv} CI of the difference above 0   not possible with this sample")
        if down is not None:
            print(f"whole {lv} CI of the difference below 0   {num(down)} or fewer ({pct(down / n)})  then say 'lower than the base'")
        else:
            print(f"whole {lv} CI of the difference below 0   not possible with this sample")
        print("  In between, the interval of the difference includes 0. Report it as no confirmed difference and collect more sample.")
        if a.expected is not None:
            e = a.expected
            need(0 < e < 1, f"--expected must be a rate between 0 and 1. Got {e:g}")
            pmf = lambda k: math.exp(lchoose(n, k) + k * math.log(e) + (n - k) * math.log(1 - e))
            p_up = sum(pmf(k) for k in range(up, n + 1)) if up is not None else 0.0
            p_down = sum(pmf(k) for k in range(0, down + 1)) if down is not None else 0.0
            print(f"if the true rate is {pct(e)}: higher {100 * p_up:.0f}%, lower {100 * p_down:.0f}%, no confirmed difference {100 * (1 - p_up - p_down):.0f}%")
        print("  If the two sides are periods and not randomized groups, this is not an experiment: past the line, check the cause separately.")
        return 0
    if a.p0 is None:
        print("give one of a threshold rate (such as 0.10) or --vs <base numerator> <base denominator>")
        return 2
    t = a.p0
    need(0 < t < 1, f"the threshold must be a rate between 0 and 1 (0.10 for 10%). Got {t:g}")
    point = math.ceil(t * n - 1e-9)
    sure = next((k for k in range(0, n + 1) if wilson(k, n, a.level)[0] >= t), None)
    below = max((k for k in range(0, n + 1) if wilson(k, n, a.level)[1] < t), default=None)
    lv = lvl(a.level)
    print(f"threshold {pct(t)}, sample {num(n)}")
    print(f"point estimate at or above the threshold   {num(point)} or more ({pct(point / n)})")
    if sure is not None:
        print(f"whole {lv} CI above the threshold          {num(sure)} or more ({pct(sure / n)})  then say 'cleared'")
    else:
        print(f"whole {lv} CI above the threshold          not possible with this sample")
    if below is not None:
        print(f"whole {lv} CI below the threshold          {num(below)} or fewer ({pct(below / n)})  then say 'fell short'")
    else:
        print(f"whole {lv} CI below the threshold          not possible with this sample (even 0 events leaves the interval across the threshold)")
    print("  In between, the interval spans the threshold. Hold the verdict and collect more sample.")
    can_pass, can_fail = sure is not None, below is not None
    if can_pass and can_fail:
        print(f"decidable       yes: {num(n)} can land on either side")
    elif can_pass or can_fail:
        side = "pass" if can_pass else "fall short"
        print(f"decidable       one side only: this sample can {side} but never the other. A re-judgment on it cannot change the decision both ways; pool more periods or judge a larger group")
    else:
        print("decidable       no: with this sample every result spans the threshold. Do not schedule a re-judgment on it")
    if a.expected is not None:
        e = a.expected
        need(0 < e < 1, f"--expected must be a rate between 0 and 1. Got {e:g}")
        pmf = lambda k: math.exp(lchoose(n, k) + k * math.log(e) + (n - k) * math.log(1 - e))
        p_pass = sum(pmf(k) for k in range(sure, n + 1)) if can_pass else 0.0
        p_fail = sum(pmf(k) for k in range(0, below + 1)) if can_fail else 0.0
        print(f"if the true rate is {pct(e)}: pass {100 * p_pass:.0f}%, fall short {100 * p_fail:.0f}%, still spanning {100 * (1 - p_pass - p_fail):.0f}%")
        if max(p_pass, p_fail) < 0.5:
            print("  The likely result is 'no call yet'. Set the date later, pool cohorts, or lower the bar to what this n can show")
    return 0


def cmd_size(a):
    p1, p2 = a.p1, a.p2
    need_rate(p1, "the base rate")
    need_rate(p2, "the comparison rate")
    need(a.arms >= 2, "there must be two or more arms")
    need(a.weekly_total is None or a.weekly_per_arm is None, "give only one of --weekly-total and --weekly-per-arm")
    weekly = a.weekly_total if a.weekly_total is not None else (a.weekly_per_arm * a.arms if a.weekly_per_arm is not None else None)
    need(weekly is None or weekly > 0, "the weekly inflow must be 1 or more")
    if p1 == p2:
        print("the two rates are equal, so there is no difference to detect")
        return 2
    n = size_two(p1, p2, a.alpha, a.power, a.one_sided)
    per = math.ceil(n)
    pb = (p1 + p2) / 2
    c = round(2 * (N01.inv_cdf(1 - a.alpha / (1 if a.one_sided else 2)) + N01.inv_cdf(a.power)) ** 2)  # 16 at alpha 0.05 and power 0.8
    rule = c * pb * (1 - pb) / (p2 - p1) ** 2
    side = "one-sided" if a.one_sided else "two-sided"
    print(f"base {pct(p1)} to {pct(p2)} ({pp(p2 - p1)}, relative {100 * (p2 - p1) / p1:+.1f}%)")
    print(f"sample per arm  {per:,}  (alpha {a.alpha:g} {side}, power {a.power:g})")
    print(f"total sample    {per * a.arms:,}  ({a.arms} arms)")
    if a.have:
        need(a.have > 0, "--have must be 1 or more")
        new = size_with_history(p1, p2, a.have, a.alpha, a.power, a.one_sided)
        per_week = weekly / a.arms if weekly else None
        print(f"with {a.have:,} of the base already in hand  " + (f"{new:,} new" + (f", {new / per_week:.1f} weeks from now" if per_week else "") if new else "no amount of new data is enough; collect more history"))
        print("  This compares two periods, not two random groups: it can confirm a change, not its cause.")
        return 0
    print(f"rule of thumb   {math.ceil(rule - 1e-9):,} per arm  ({c} × p(1 − p) / δ², p is the mean of the two rates, for cross-checking)")
    base = c * p1 * (1 - p1) / (p2 - p1) ** 2
    print(f"base rate rule  {math.ceil(base - 1e-9):,} per arm  (the same formula with the base rate only. It drifts from the value above when the difference is large)")
    if weekly:
        weeks = per * a.arms / weekly
        given = "--weekly-total" if a.weekly_total is not None else "--weekly-per-arm"
        print(f"duration        {weeks:.1f} weeks  (total weekly inflow {weekly:,.0f}, per arm {weekly / a.arms:,.0f}, given as {given}), rounded up to whole weeks {max(1, math.ceil(weeks))}")
        print("  Run an experiment for at least one week to cover weekday effects, then extend in whole weeks.")
        print("  For metrics measured later (such as 7-day reuse), add the observation window of the last people to enter.")
        if a.observe_days:
            enrol = max(1, math.ceil(weeks))
            total = math.ceil(enrol + a.observe_days / 7 - 1e-9)
            print(f"with observation  enrol {enrol} weeks + observe {a.observe_days} days = {total} weeks until the result")
        print("  The weekly inflow is the eligible people only (those who can see the change), not all sign-ups.")
    return 0


def mde_two(p, n, direction=1, alpha=0.05, power=0.8, one_sided=False):
    """Smallest detectable difference from base rate p with n per arm, by inverting size_two.
    The delta chart uses it too, always for one comparison at 5% and 80% power: beside a value from mde --comparisons, say what each is for."""
    lo, hi = 1e-9, (1 - p - 1e-9) if direction > 0 else (p - 1e-9)
    for _ in range(200):
        mid = (lo + hi) / 2
        if size_two(p, p + direction * mid, alpha, power, one_sided) > n:
            lo = mid
        else:
            hi = mid
    return hi


def poisson_ci(k, level=0.95):
    """Exact (Garwood) interval of an event count, by bisection on the Poisson tail. From 200 events the Wilson-Hilferty form, which agrees to four digits there."""
    tail = (1 - level) / 2
    if k >= 200:
        z = N01.inv_cdf(1 - tail)
        side = lambda x, sign: x * (1 - 1 / (9 * x) + sign * z / (3 * math.sqrt(x))) ** 3
        return side(k, -1), side(k + 1, 1)
    cdf = lambda x, m: sum(math.exp(-m + i * math.log(m) - math.lgamma(i + 1)) for i in range(int(x) + 1)) if m > 0 else 1.0
    def solve(f, lo, hi):
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2
    top = k + 10 * math.sqrt(k + 1) + 10
    low = 0.0 if k == 0 else solve(lambda m: 1 - cdf(k - 1, m) < tail, 0.0, float(k))
    return low, solve(lambda m: cdf(k, m) > tail, float(k), top)


def chance_at_least(gate, seen, ratio):
    """P(the next count >= gate) when `seen` results predict seen * ratio. Both counts are uncertain, so the next one is negative binomial (gamma-Poisson)."""
    r, q = seen + 0.5, ratio
    pmf = lambda i: math.exp(math.lgamma(r + i) - math.lgamma(r) - math.lgamma(i + 1) - r * math.log1p(q) + i * (math.log(q) - math.log1p(q)))
    return max(0.0, 1 - sum(pmf(i) for i in range(gate)))


def cmd_cost(a):
    """Cost per result. The count of results is the uncertain part (Poisson), so its interval turned over is the interval of the cost."""
    need(a.spend > 0, "the spend must be more than 0")
    need(a.results >= 0, "the results must be 0 or more")
    lv, k = lvl(a.level), a.results
    lo, hi = poisson_ci(k, a.level)
    money = lambda v: num(round(v)) if v >= 100 else f"{v:.2f}"
    if k:
        print(f"cost per result  {money(a.spend / k)}  ({money(a.spend)} for {num(k)}; {lv} CI {money(a.spend / hi)} to {money(a.spend / lo)})")
    else:
        print(f"cost per result  at least {money(a.spend / hi)}  ({money(a.spend)} for 0 results; {lv} lower bound)")
    if a.goal is not None:
        need(a.goal > 0, "--goal must be more than 0")
        costs = (a.spend / hi, a.spend / lo if k else math.inf)
        par = a.spend / a.goal  # results that would land exactly on the goal
        ok = edge(lambda x: poisson_ci(x, a.level)[0] >= par, 0, int(par + 10 * math.sqrt(par + 1) + 20))
        over = edge(lambda x: poisson_ci(x, a.level)[1] >= par, 0, int(par) + 1)
        bad = over - 1 if over else None
        state = "within the goal" if costs[1] <= a.goal else "over the goal" if costs[0] > a.goal else "spans the goal: no call from this number alone"
        print(f"goal {money(a.goal)}: {state}")
        print(f"  at this spend, {num(ok)} results or more say 'within the goal'" + (f", {num(bad)} or fewer say 'over the goal'" if bad is not None else ""))
    if a.base:
        s0, k0 = a.base
        need(s0 > 0 and k0 >= 0, "--from takes the earlier spend and results")
        ds, dk = a.spend - s0, k - k0
        half = N01.inv_cdf((1 + a.level) / 2) * math.sqrt(k + k0)
        print(f"extra spend      {money(s0)} to {money(a.spend)} ({ds / s0 * 100:+.1f}%) went with {num(k0)} to {num(k)} results ({dk:+,.0f}; {lv} CI {dk - half:+,.0f} to {dk + half:+,.0f})")
        if ds > 0:
            print("  cost of one extra result  " + (money(ds / dk) if dk > 0 else "no extra results") + (f"  (at best {money(ds / (dk + half))})" if dk + half > 0 else ""))
            if dk - half <= 0 < dk + half:
                print(f"  The extra results are not told apart from none. Report the two counts ({num(k0)} to {num(k)} for {ds / s0 * 100:+.1f}% spend), not a cost per extra result.")
            print("  Judge more budget by the extra results, not by the average cost. Two periods are not a test: say what else changed.")
    if a.next is not None:
        need(a.next > 0, "--next must be more than 0")
        flat = a.next * k / a.spend
        print(f"next budget {money(a.next)}: {num(round(flat))} results only if every extra unit works like the average one, which it rarely does"
              + (f"; the goal needs {num(math.ceil(a.next / a.goal))}" if a.goal else ""))
        if a.goal and a.next > a.spend and k:
            gate = math.ceil(k + (a.next - a.spend) / a.goal)
            idle, flat_p = chance_at_least(gate, k, 1.0), chance_at_least(gate, k, a.next / a.spend)
            print(f"  line for the step: {num(gate)} results or more ({num(k)} now + {money(a.next - a.spend)} / {money(a.goal)}), so the added money itself meets the goal")
            print(f"  chance of passing it: {idle * 100:.0f}% if the added money buys nothing, {flat_p * 100:.0f}% if it works like the average")
    return 0


def both_inside(c1, c2, r):
    """P(|Z1| <= c1 and |Z2| <= c2) for two standard normals with correlation r (Simpson over Z1)."""
    phi = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    sd, m = math.sqrt(1 - r * r), 400
    f = lambda z: math.exp(-z * z / 2) / math.sqrt(2 * math.pi) * (phi((c2 - r * z) / sd) - phi((-c2 - r * z) / sd))
    h = 2 * c1 / m
    return h / 3 * sum((1 if i in (0, m) else 4 if i % 2 else 2) * f(-c1 + i * h) for i in range(m + 1))


def cmd_peek(a):
    """A test read before its planned end: how often two looks at alpha give a false win, and the p an early look needs
    (O'Brien-Fleming shape for two looks, this one and the final one, solved so both together keep alpha)."""
    need(0 < a.done < a.planned, f"the part done must be more than 0 and less than the planned total (got {a.done:g} of {a.planned:g})")
    t = a.done / a.planned
    r = math.sqrt(t)
    two = lambda c: math.erfc(c / math.sqrt(2))
    z = N01.inv_cdf(1 - a.alpha / 2)
    lo, hi = z, 6.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if 1 - both_inside(mid / r, mid, r) > a.alpha:
            lo = mid
        else:
            hi = mid
    now, last = two(hi / r), two(hi)
    lo, hi = z, 6.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if 1 - both_inside(mid, mid, r) > a.alpha else (lo, mid)
    both, any_way = two(hi), 1 - both_inside(z, z, r)
    print(f"read at {a.done:g} of {a.planned:g} ({pct(t)} of the plan), alpha {a.alpha:g} two-sided")
    print(f"with no real effect, p < {a.alpha:g} at either look   {pct(any_way, 1)}  (planned {pct(a.alpha, 1)}), a win or a loss")
    print(f"  of these, false wins for the new version       {pct(any_way / 2, 1)}  (planned {pct(a.alpha / 2, 1)}). Quote this one when the worry is shipping something that does nothing")
    early = "under 0.000001" if now < 1e-6 else f"{now:.{max(4, 1 - math.floor(math.log10(now)))}f}"  # two digits that say something, never 0.0000
    print(f"p needed at this look to stop early              {early}  (O'Brien-Fleming limit, then {last:.3f} at the end; the looser Pocock limit is {both:.3f} at both looks)")
    print("  A plan that names no stopping rule has none: call this limit a common choice, not the plan's.")
    if a.p is not None:
        need(0 <= a.p <= 1, f"--p must be between 0 and 1. Got {a.p:g}")
        print(f"p = {a.p:g}: " + ("past the early boundary. Still check guardrails and whether the effect holds by day (fade)" if a.p <= now else
                                "not enough to stop early. Keep to the planned end, or decide on something other than this p"))
    print("  This is for stopping on a win. Stopping for harm to customers does not need to wait for it.")
    return 0


def cmd_project(a):
    """A test in the middle: what is in hand is fixed, only the rest can move. Where A and B end, how likely B is to reach the goal, and what waiting costs."""
    ka, na, kb, nb = a.done
    need_frac(ka, na, "done A"); need_frac(kb, nb, "done B")
    left = a.left if len(a.left) == 2 else a.left * 2
    need(len(a.left) <= 2 and min(left) >= 0 and max(left) > 0, "--left takes the sample still to come per arm (one number, or one for A and one for B)")
    need((a.lift is None) != (a.points is None), "give the goal as --lift 0.10 (relative) or --points 0.02 (difference of the rates)")
    ea, eb = na + left[0], nb + left[1]
    rel, add = 1 + (a.lift or 0), a.points or 0
    goal = "" if not (a.lift or a.points) else (f"{100 * a.lift:+g}% or more " if a.points is None else f"{pp(a.points)} or more ")
    rows = [("at the rate so far", ka, na, kb, nb)]
    if a.recent:
        ra, ma, rb, mb = a.recent
        need_frac(ra, ma, "recent A"); need_frac(rb, mb, "recent B")
        rows.insert(0, ("at the recent rate", ra, ma, rb, mb))
    base = rows[0]
    same = "if B equals A from now"
    rows.append((same, base[1], base[2], base[1] * base[4] / base[2], base[4]))
    print(f"fixed so far     A {ka:,}/{na:,}, B {kb:,}/{nb:,}. Still to come: {left[0]:,} for A, {left[1]:,} for B")
    for name, x, n, y, m in rows:
        pa, pb = x / n, y / m
        end_a, end_b = ka + left[0] * pa, kb + left[1] * pb
        gap = end_b / eb - rel * end_a / ea - add
        # the spread of a rate; half an event more keeps it above zero when none has come yet, or when all have
        sa, sb = ((h := e / t if 0 < e < t else (e + 0.5) / (t + 1)) * (1 - h) for e, t in ((x, n), (y, m)))
        sb = sa if name == same else sb
        var = left[1] * sb / eb ** 2 + rel ** 2 * left[0] * sa / ea ** 2  # the people still to come
        if name == same:  # one rate, known from A only: being wrong about it moves both groups together
            var += (left[1] / eb - rel * left[0] / ea) ** 2 * sa / n
        else:
            var += (left[1] / eb) ** 2 * sb / m + (rel * left[0] / ea) ** 2 * sa / n
        chance = N01.cdf(gap / math.sqrt(var)) if var else float(gap >= 0)
        print(f"{name:23}  A ends at {end_a:,.0f} ({pct(end_a / ea)}), B at {end_b:,.0f} ({pct(end_b / eb)}); chance that B is {goal}above A: {100 * chance:.0f}%")
    expect = ka + left[0] * base[1] / base[2]
    print(f"line at the end          {num(math.ceil((rel * expect / ea + add) * eb))} or more in B, if A ends at {expect:,.0f}")
    print(f"if B gets none from now  B still ends at {pct(kb / eb)}, A so far is at {pct(ka / na)}. For a harm metric this is B's best case")
    gain = [f"{left[0] * (y / m - x / n):+,.0f} {name}" for name, x, n, y, m in rows[:-1]]
    print(f"cost of waiting          B for everyone now, instead of finishing the split, changes the count by {', '.join(gain)}. B already has its own share")
    print("  These are projections, not results: mark them so. The chances carry the uncertainty of the rates they start from.")
    return 0


def cmd_fade(a):
    """Did the effect of B over A change between an early and a late part of the test (novelty, a one-off, a logging fault)?"""
    (ka, na), (kb, nb) = a.early[:2], a.early[2:]
    (ja, ma), (jb, mb) = a.late[:2], a.late[2:]
    for k, n, w in ((ka, na, "early A"), (kb, nb, "early B"), (ja, ma, "late A"), (jb, mb, "late B")):
        need_frac(k, n, w)
    lv = lvl(a.level)
    for name, k1, n1, k2, n2 in (("early", ka, na, kb, nb), ("late", ja, ma, jb, mb), ("both", ka + ja, na + ma, kb + jb, nb + mb)):
        lo, hi = newcombe(k1, n1, k2, n2, a.level)
        rel = f", relative {100 * ((k2 / n2) / (k1 / n1) - 1):+.1f}%" if k1 else ""
        print(f"{name:5}  A {pct(k1 / n1)}  B {pct(k2 / n2)}  B-A {pp(k2 / n2 - k1 / n1)} ({lv} CI {pp(lo)} to {pp(hi)}){rel}")
    d1, d2 = kb / nb - ka / na, jb / mb - ja / ma
    se = math.sqrt(sum(k / n * (1 - k / n) / n for k, n in ((ka, na), (kb, nb), (ja, ma), (jb, mb))))
    z = N01.inv_cdf((1 + a.level) / 2)
    gap = d2 - d1
    pv = math.erfc(abs(gap) / se / math.sqrt(2)) if se else 1.0
    print(f"change of the effect, late minus early   {pp(gap)} ({lv} CI {pp(gap - z * se)} to {pp(gap + z * se)}), p = {pv:.4f}")
    if pv < 1 - a.level:
        print("  The effect is not the same in both parts. Do not extrapolate the total: expect the late part after launch, and find out what the early part was.")
        print("  If the cut was chosen after seeing the days, this p is too small: say so, and call the fade suspected until the next days repeat it.")
        print("  The planned reading still covers every day. Show the late part beside it, not instead of it.")
        print("  On the first screen write the counts (how many of the extra results came in the early part): they are facts. The word 'faded' is a reading.")
    else:
        print("  Not shown to differ. That is not proof of a steady effect: a split chosen after seeing the days makes this p too small, and short parts hide a fade.")
    if a.days:
        need(len(a.days) % 4 == 0 and len(a.days) >= 8, "--days takes kA nA kB nB for each day, two days or more")
        gaps = []
        for i in range(0, len(a.days), 4):
            ka, na, kb, nb = a.days[i:i + 4]
            need_frac(ka, na, f"day {i // 4 + 1} A"); need_frac(kb, nb, f"day {i // 4 + 1} B")
            pa, pb = (ka + 0.5) / (na + 1), (kb + 0.5) / (nb + 1)
            gaps.append((kb / nb - ka / na, 1 / (pa * (1 - pa) / na + pb * (1 - pb) / nb)))
        mean = sum(g * w for g, w in gaps) / sum(w for _, w in gaps)
        q = sum(w * (g - mean) ** 2 for g, w in gaps)
        print("by day  " + ", ".join(pp(g) for g, _ in gaps))
        print(f"  without choosing a cut, do the days differ?  p = {gammq((len(gaps) - 1) / 2, q / 2):.2f}. Report this beside the p of the chosen cut")
    return 0


def cmd_mde(a):
    p, n = a.p, a.n
    need_rate(p, "the base rate")
    need(n >= 2, f"the sample per arm must be 2 or more (got {n})")
    up, down = (mde_two(p, n, d, a.alpha, a.power, a.one_sided) for d in (+1, -1))
    side = "one-sided" if a.one_sided else "two-sided"
    print(f"base {pct(p)}, {n:,} per arm  (alpha {a.alpha:g} {side}, power {a.power:g})")
    print(f"MDE up          {pp(up)}  ({pct(p)} to {pct(p + up)}, relative {100 * up / p:+.1f}%)")
    print(f"MDE down        {pp(-down)}  ({pct(p)} to {pct(p - down)}, relative {-100 * down / p:+.1f}%)")
    print("  With this sample, a smaller change cannot be called 'none'. Write 'cannot judge, sample too small'.")
    return 0


def cmd_srm(a):
    counts = a.counts
    need(len(counts) >= 2, "there must be two or more groups")
    need(all(c >= 0 for c in counts) and sum(counts) > 0, "group sizes must be 0 or more and sum to 1 or more")
    try:
        ratio = [float(x) for x in a.ratio.split(":")] if a.ratio else [1.0] * len(counts)
    except ValueError:
        raise Bad(f"--ratio takes the form 1:1 or 2:1 (got {a.ratio})")
    if len(ratio) != len(counts):
        print("the number of --ratio terms differs from the number of groups")
        return 2
    need(all(r > 0 for r in ratio), "every --ratio term must be greater than 0")
    total, rs = sum(counts), sum(ratio)
    exp = [total * r / rs for r in ratio]
    chi = sum((o - e) ** 2 / e for o, e in zip(counts, exp))
    df = len(counts) - 1
    p = gammq(df / 2, chi / 2)
    for i, (o, e) in enumerate(zip(counts, exp), 1):
        print(f"group {i}         observed {o:,}  expected {e:,.1f}  ({pct(o / total)})")
    print(f"chi-square      {chi:.2f} (df {df}), p {psmall(p)}")
    if a.tolerance is not None:
        cut = a.tolerance
        need(0 < cut < 1, f"--tolerance is a p cutoff between 0 and 1 (default 0.001). Got {cut:g}")
        print(f"allowed range (p ≥ {cut:g}, for a total of {total:,})")
        for i, e in enumerate(exp, 1):
            share = e / total
            lo = hi = round(e)
            def ok(o):
                rest = total - o
                chi2 = (o - e) ** 2 / e + (rest - (total - e)) ** 2 / (total - e)
                return gammq(0.5, chi2 / 2) >= cut
            while lo > 0 and ok(lo - 1):
                lo -= 1
            while hi < total and ok(hi + 1):
                hi += 1
            print(f"  group {i}       {lo:,} ~ {hi:,}  ({pct(lo / total)} ~ {pct(hi / total)}, design {pct(share)})")
        print("  If the group sizes of a re-run fall in this range, it is not SRM. This approximation pools the other groups into one.")
    if p < 0.001:
        print("  p is below 0.001. Treat it as SRM and hold the verdict. Read other metrics only as clues to the cause, not as effects. Check assignment and logging first.")
    elif p < 0.05:
        print("  p is between 0.001 and 0.05. Do not call it a mismatch yet, but check again as the sample grows.")
    else:
        print("  There is no evidence that the sample ratio departs from the design.")
    return 0


FORMULA = re.compile(r"([\d.,\s+*/()×÷−~≈%-]+)\s(\+?)(×|[%％]\D*?|[^\W\d_]\D*?)(?:\s(\d))?")


def formula(text):
    """'210/1546-10% +%p 2' as (expression, unit, always show the sign, decimals or None)."""
    text = re.sub(r"\s+", " ", text.strip())
    need(not re.search("[₩$€£¥]", text), f"write money as a plain number and end with its code, like 5*3 EUR: {text}")
    m = FORMULA.fullmatch(text)
    glued = not m and re.fullmatch(r"([\d.,\s+*/()×÷−~≈%-]*[\d)%])([^\W\d_]\D*)", text)
    need(not glued, f"put a space before the unit: {glued and glued.group(1)} {glued and glued.group(2)}")
    need(m, f"write a formula and the unit of its result, like 210/1546-10% %p (the word number for a result without a unit): {text}")
    return m.group(1), m.group(3), bool(m.group(2)), int(m.group(4)) if m.group(4) else None


def evaluate(expr):
    """Plain arithmetic: + - * / and parentheses, 1,546 and 38.5% (0.385) as they stand in a data table. Nothing else is accepted.
    Returns the value, the numbers used as (number, is a %), and the formula as a tree for measure()."""
    need(not re.search(r"[\d)%％]\s*[~≈]", expr), f"~ marks an estimate in front of its number, so it cannot stand between two: {expr}")
    text = expr.translate(str.maketrans("×÷−", "*/-", "~≈")).strip()
    need(re.fullmatch(r"[\d.,\s+*/()%-]+", text), f"only numbers, + - * / and parentheses: {expr}")
    need(not re.search(r"\d\s+\d", text), f"a number has no space inside, like 1546 or 1,546: {expr}")
    used = []

    def number(m):
        try:
            used.append((l10n.read(m.group(1)), bool(m.group(2))))
        except ValueError as e:
            raise Bad(str(e))
        v = m.group(1).replace(",", "")
        return f"({v}@100)" if m.group(2) else v  # @ divides too, and keeps 38.5% apart from a typed 38.5/100
    code = re.sub(r"(\d[\d.,]*)\s*(%?)", number, text)
    need(len(used) > 1, f"nothing to work out in '{expr}'. A value a script printed is {{{{ref calc value}}}}, with its row in the data table")
    try:
        tree = ast.parse(code, mode="eval").body
        return worth(tree), used, tree
    except (SyntaxError, ZeroDivisionError) as e:
        raise Bad(f"cannot work out '{expr}': {e.args[0]}")


OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.MatMult: operator.truediv}


def worth(n):
    """The value of a formula tree."""
    if isinstance(n, ast.BinOp) and type(n.op) in OPS:
        return OPS[type(n.op)](worth(n.left), worth(n.right))
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
        return worth(n.operand) * (-1 if isinstance(n.op, ast.USub) else 1)
    need(isinstance(n, ast.Constant), "only numbers, + - * / and parentheses")
    return n.value


def measure(n):
    """What a formula measures: 'share' when its percentages carry their sign, 'count' for users, money or percentages typed without a sign,
    'open' when either reading holds (a ratio of two counts, a share times a number)."""
    if isinstance(n, ast.Constant):
        return "open" if n.value == 1 else "count"  # the 1 of 1 - 210/1546 is the whole
    if isinstance(n, ast.UnaryOp):
        return measure(n.operand)
    if isinstance(n.op, ast.MatMult):
        return "share"
    a, b = measure(n.left), measure(n.right)
    if isinstance(n.op, (ast.Add, ast.Sub)):
        need({a, b} != {"share", "count"}, "a percentage and a plain number cannot be added. Give every percentage its sign, like 38.5%-36%, and write a share of 0.42 as 42%")
        return "count" if "count" in (a, b) else "share" if "share" in (a, b) else "open"
    if isinstance(n.op, ast.Mult):
        return a if a == b else "open"

    if b != "count" and not isinstance(n.right, ast.Constant):  # over 1 is a ratio like any other
        return "count" if a == "count" else "open"
    if a == "share":
        need(not isinstance(n.right, ast.Constant) or float(n.right.value).is_integer(), "a percentage is divided by a number without a sign. Give every percentage its sign, like 4.42%/4.65%. "
             "A count that is not whole goes in as a fraction, (5/2) for 2.5 years")
        return a

    def terms(x):
        return terms(x.left) + terms(x.right) if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Add) else [x]
    # a mean is still what its values are: (45.2 + 43) / 2, or (0.47*200500 + 0.51*1800000) / 2000500, where the weights add up to the divisor
    weights = [[abs(worth(y)) for y in (x.left, x.right)] if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Mult) else [1] for x in terms(n.left)]
    whole = abs(worth(n.right))
    mean = 1 < len(weights) <= 12 and any(abs(sum(w) - whole) <= 0.005 * whole for w in itertools.product(*weights))
    return a if mean else "open"


def left_over(n):
    """Plain numbers a formula multiplies, less those it divides by: 0 where they cancel, as in 408/2400."""
    if isinstance(n, ast.Constant):
        return 1
    if isinstance(n, ast.UnaryOp):
        return left_over(n.operand)
    if isinstance(n.op, ast.MatMult):
        return 0
    a, b = left_over(n.left), left_over(n.right)
    return a + b if isinstance(n.op, ast.Mult) else a - b if isinstance(n.op, ast.Div) else min(a, b)


def spare_hundred(tree, share):
    """Why the 100 in a formula is one too many, or None. 100.0 is a count. share: the result is a percentage, not a number of users or money.
    In 60%*12/100 and (5%*60+3%*40)/100 the plain numbers cancel. In 4.65%*30%/100 and 60%*408/2400/100 they cancel without the 100."""
    hundred = lambda x: hundred(x.operand) if isinstance(x, ast.UnaryOp) else isinstance(x, ast.Constant) and repr(x.value) == "100"
    steps = [x for x in ast.walk(tree) if isinstance(x, ast.BinOp)]
    has = lambda op, test=lambda x: True: any(isinstance(x.op, op) and test(x) for x in steps)
    if share and has(ast.Mult, lambda x: hundred(x.left) or hundred(x.right)):
        return "the unit already multiplies by it"
    if has(ast.Div, lambda x: hundred(x.right)) and left_over(tree) < (0 if share else 1):  # 1200/12/100 % may be orders a week against 100
        return "a percentage with its sign is a hundredth already" if has(ast.MatMult) else "what it divides is a share already" if share and has(ast.Mult) else None


def t_inv(p, df):
    """Quantile of Student's t for p above 0.5. df may be fractional (Welch). With t = sqrt(df) tan(x) the density is cos(x)^(df - 1)."""
    if df > 200:
        z = N01.inv_cdf(p)
        return z + (z ** 3 + z) / (4 * df) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * df * df)
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(math.pi)
    if df < 2 and 1 - p < 2e-3:  # so far out sin(u) is u, and the integral below loses its last digits
        return math.sqrt(df) / math.tan((df * (1 - p) / c) ** (1 / df))

    def above_half(x, m=200):
        h = x / m
        return c * h / 3 * sum((1 if i in (0, m) else 4 if i % 2 else 2) * math.cos(i * h) ** (df - 1) for i in range(m + 1))
    lo, hi = 0.0, math.pi / 2
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if above_half(mid) < p - 0.5 else (lo, mid)
    return math.sqrt(df) * math.tan(lo)


def mean_ci(xs, level):
    n = len(xs)
    m = sum(xs) / n
    if n < 2:
        return m, None, None
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return m, sd, t_inv(1 - (1 - level) / 2, n - 1) * sd / math.sqrt(n)


def cmd_mean(a):
    """Mean of non-rate values such as amounts or durations. An interval needs per-user values."""
    lv = lvl(a.level)
    few = "  n is below 30. The interval expects values spread evenly around the mean. Money and time have a long tail, and then the true interval is wider."
    if a.csv:
        need(a.col, "--csv needs --col <value column>")
        import csv
        groups = {}
        with open(a.csv, newline="", encoding="utf-8-sig") as f:
            rows = csv.DictReader(f)
            need(a.col in (rows.fieldnames or []), f"no column '{a.col}'. Columns: {', '.join(rows.fieldnames or [])}")
            need(not a.by or a.by in rows.fieldnames, f"no column '{a.by}'")
            for r in rows:
                v = (r[a.col] or "").replace(",", "").strip()
                groups.setdefault(r[a.by] if a.by else "all", []).append(float(v) if v else 0.0)
        stats = {}
        for g, xs in groups.items():
            m, sd, half = mean_ci(xs, a.level)
            stats[g] = (m, sd, len(xs))
            ci = f"{lv} CI {m - half:,.2f} ~ {m + half:,.2f}" if half is not None else "no interval (1 row)"
            zero = sum(1 for x in xs if x == 0)
            print(f"{g:<12}  mean {m:,.2f}  (n {len(xs):,}, sd {sd or 0:,.2f}, zero rows {zero:,})  {ci}")
            if 1 < len(xs) < 30:
                print(few)
            top = sorted(xs, reverse=True)[:max(1, len(xs) // 100)]
            if xs and sum(xs) > 0 and sum(top) / sum(xs) > 0.3:
                print(f"  The top 1% hold {100 * sum(top) / sum(xs):.0f}% of the sum. A few people move the mean. Look at the median too.")
        if len(stats) == 2:
            (g1, (m1, s1, n1)), (g2, (m2, s2, n2)) = list(stats.items())
            if s1 is not None and s2 is not None:
                v1, v2 = s1 ** 2 / n1, s2 ** 2 / n2
                df = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1)) if v1 + v2 else n1 + n2 - 2
                half = t_inv(1 - (1 - a.level) / 2, df) * math.sqrt(v1 + v2)
                d = m2 - m1
                print(f"difference ({g2} − {g1})  {d:+,.2f}  {lv} CI {d - half:+,.2f} ~ {d + half:+,.2f}  (Welch's t, {df:.0f} degrees of freedom)" + (f", relative {100 * d / m1:+.1f}%" if m1 else ""))
                if d - half <= 0 <= d + half:
                    print("  The interval includes 0. Do not claim a direction.")
        return 0
    need(a.sum is not None and a.n, "give a --csv file, or --sum and --n")
    need(a.n > 0, "--n must be greater than 0")
    m = a.sum / a.n
    if a.sd is None:
        print(f"mean            {m:,.2f}  ({num(a.sum)} / {num(a.n)}), no interval")
        print("  A sum and a count alone give no interval. Write 'no interval' in the report and ask for per-user values.")
        return 0
    need(a.n >= 2 and a.n.is_integer(), "an interval needs two or more whole values (--n)")
    half = t_inv(1 - (1 - a.level) / 2, a.n - 1) * a.sd / math.sqrt(a.n)
    print(f"mean            {m:,.2f}  ({num(a.sum)} / {num(a.n)}), {lv} CI {m - half:,.2f} ~ {m + half:,.2f}")
    if a.n < 30:
        print(few)
    return 0


def cmd_period(a):
    """Period views at several grains. The math is in periods.py; this reads the data and prints."""
    import csv
    import json
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import periods as P
    need(a.csv and a.date, "give --csv and --date")
    need(bool(a.value) != bool(a.k or a.n), "give either --value, or both --k and --n, not both kinds")
    need(a.value or (a.k and a.n), "a rate needs both --k and --n")
    need(os.path.isfile(a.csv), f"no such file: {a.csv}")
    wh = []
    for w in a.where or []:
        col, _, val = w.partition("=")
        wh.append((col.strip(), val.strip()))
    agg = {}
    with open(a.csv, newline="", encoding="utf-8-sig") as f:
        rows = csv.DictReader(f)
        cols = rows.fieldnames or []
        for c in [a.date] + [c for c in (a.value, a.k, a.n) if c] + [c for c, _ in wh]:
            need(c in cols, f"no column '{c}'. Columns: {', '.join(cols)}")
        hint = None
        for r in rows:
            if any(r[c] != v for c, v in wh):
                continue
            d, unit = P.parse_date(r[a.date])
            hint = hint or unit
            f_ = lambda c: float((r[c] or "0").replace(",", ""))
            if a.value:
                agg[d] = agg.get(d, 0.0) + f_(a.value)
            else:
                k0, n0 = agg.get(d, (0.0, 0.0))
                agg[d] = (k0 + f_(a.k), n0 + f_(a.n))
    need(agg, "no rows match the conditions")
    days = sorted(agg)
    grain = P.grain_of(days, hint)
    span = (P.end_of(days[-1], grain) - days[0]).days + 1
    units = P.available(grain, span)
    data = [(d, agg[d]) for d in days]
    is_ratio = not a.value
    def show(v):
        if v is None:
            return "no denominator"
        return pct(v) if is_ratio else f"{v:,.0f}{a.unit}"
    if a.spec:
        pts = [{"d": d.isoformat(), "k": round(v[0]), "n": round(v[1])} if is_ratio else {"d": d.isoformat(), "v": round(v, 2)} for d, v in data]
        print(json.dumps({"label": a.label or (f"{a.k}/{a.n}" if is_ratio else a.value), "unit": "%" if is_ratio else a.unit,
                          "grain": grain, "default": units[min(1, len(units) - 1)], "points": pts}, ensure_ascii=False, separators=(",", ":")))
        return 0
    print(f"data grain      {P.NAMES[grain]} ({days[0]} ~ {P.end_of(days[-1], grain)}, {len(days)} slots)")
    print(f"grains shown    {', '.join(P.NAMES[u] for u in units)}")
    def yoy_ci(p0, p1):
        lo, hi = newcombe(round(p0["k"]), round(p0["n"]), round(p1["k"]), round(p1["n"]), a.level)
        return f"  ({pp(p1['value'] - p0['value'])}, {lvl(a.level)} CI {pp(lo)} ~ {pp(hi)})" + ("  the interval includes 0" if lo <= 0 <= hi else "")

    for u in units:
        s = P.resample(data, u, grain)
        done = [x for x in s if not x["partial"]]
        part = [x for x in s if x["partial"]]
        print(f"\n[{P.NAMES[u]}] {len(s)} groups" + (f", {len(part)} in progress or partly covered: " + ", ".join(f"{x['label']}({x['have']}/{x['need']})" for x in part[:3]) if part else ""))
        if len(done) >= 2:
            p0, p1 = done[-2], done[-1]
            line = f"  {P.COMPARE[u]}  {p0['label']} {show(p0['value'])} to {p1['label']} {show(p1['value'])}"
            if is_ratio and (p0["value"] is None or p1["value"] is None):
                line += "  (a group has no denominator, so there is no difference to compute)"
            elif is_ratio:
                lo, hi = newcombe(round(p0["k"]), round(p0["n"]), round(p1["k"]), round(p1["n"]), a.level)
                line += f"  ({pp(p1['value'] - p0['value'])}, {lvl(a.level)} CI {pp(lo)} ~ {pp(hi)})"
                if lo <= 0 <= hi:
                    line += "  the interval includes 0"
            else:
                c = P.change(p0["value"], p1["value"])
                line += f"  ({c * 100:+.1f}%)" if c is not None else ""
            print(line)
        if u in ("week", "month", "quarter") and done:
            last = done[-1]
            ly = P.same_period_last_year(s, last)
            if ly and not ly["partial"]:
                head = f"  same period last year (YoY) {ly['label']} {show(ly['value'])} to {last['label']} {show(last['value'])}"
                if is_ratio:
                    ok = ly["value"] is not None and last["value"] is not None
                    print(head + (yoy_ci(ly, last) if ok else "  (a group has no denominator)"))
                else:
                    c = P.change(ly["value"], last["value"])
                    print(head + (f"  ({c * 100:+.1f}%)" if c is not None else "  (last year was 0, so no percent change)"))
            elif u != "week":
                print("  same period last year (YoY): no data for the same period a year ago, so seasonality cannot be removed")
        if u in ("month", "quarter") and len(done) >= 1:
            last = done[-1]
            ly = P.same_period_last_year(s, last)
            if ly and not ly["partial"] and grain == "day":
                m1, m0 = P.weekday_mix(last["start"], last["end"]), P.weekday_mix(ly["start"], ly["end"])
                if m1 != m0:
                    diff = ", ".join(f"{P.WEEKDAYS[i]} {m0[i]}→{m1[i]}" for i in range(7) if m0[i] != m1[i])
                    print(f"  the weekday mix differs ({diff}). For metrics with a strong weekday index, also look at weekday-matched values")
        if part and grain == "day":
            x = part[-1]
            last_day = min(days[-1], x["end"])
            if x["start"] >= days[0] and last_day == days[-1]:
                n_days = (last_day - x["start"]).days + 1
                print(f"  in progress: {x['label']} ({x['have']}/{x['need']} slots). Compare the same number of days, not against complete periods")
                prev_s = P.start_of(x["start"] - __import__("datetime").timedelta(days=1), u)
                for name, s0 in (("previous period, same days", prev_s), ("a year earlier, same dates", P.shift_year(x["start"]))):
                    if u == "year" and name.startswith("previous"):
                        continue
                    if u == "week" and name.startswith("a year"):
                        continue
                    e0 = s0 + __import__("datetime").timedelta(days=n_days - 1)
                    w0, w1 = P.window(data, s0, e0), P.window(data, x["start"], last_day)
                    if not w0 or w0[1] < n_days:
                        print(f"    {name} ({s0}~{e0}): no data")
                        continue
                    v0 = w0[0][0] / w0[0][1] if is_ratio else w0[0]
                    v1 = w1[0][0] / w1[0][1] if is_ratio else w1[0]
                    if is_ratio:
                        lo, hi = newcombe(round(w0[0][0]), round(w0[0][1]), round(w1[0][0]), round(w1[0][1]), a.level)
                        tail = f"({pp(v1 - v0)}, {lvl(a.level)} CI {pp(lo)} ~ {pp(hi)})"
                    else:
                        c = P.change(v0, v1)
                        tail = f"({c * 100:+.1f}%)" if c is not None else ""
                    print(f"    {name}  {s0}~{e0} {show(v0)} to {x['start']}~{last_day} {show(v1)}  {tail}")
        if u == "day" and grain == "day":
            vals = [v[0] / v[1] if v[1] else None for _, v in data] if is_ratio else [v for _, v in data]
            ma = P.moving_average(vals, 7)
            if len(ma) >= 14 and ma[-1] is not None and ma[-8] is not None:
                c = P.change(ma[-8], ma[-1])
                print(f"  7-day moving average  {days[-8]} {show(ma[-8])} to {days[-1]} {show(ma[-1])}" + (f"  ({c * 100:+.1f}%)" if c is not None and not is_ratio else f"  ({pp(ma[-1] - ma[-8])})" if is_ratio else ""))
            idx = P.weekday_index([(d, v) for d, v in zip(days, vals) if v is not None])
            print("  weekday index   " + "  ".join(f"{P.WEEKDAYS[k]} {v:.2f}" for k, v in idx.items() if v is not None) + "  (above 1 means a weekday above the mean)")
            out = P.outliers([(d, v) for d, v in zip(days, vals) if v is not None])
            if out:
                print(f"  outliers on {len(out)} days (robust z above 3.5 against the median of the same weekday over the previous 4 weeks): " +
                      ", ".join(f"{d} {show(v)} (expected {show(e)})" for d, v, e, _ in out[:5]) + (f" and {len(out) - 5} more days" if len(out) > 5 else ""))
            else:
                print("  no outliers (robust z cutoff 3.5 against the median of the same weekday over the previous 4 weeks)")
    if len(units) > 1:
        print("\nA larger grain raises n and narrows the interval; a smaller grain adds noise. Judge by comparing complete periods of the same length.")
    return 0


def parse_segments(s):
    out = {}
    for part in s.split(","):
        name, _, frac = part.strip().rpartition(":")
        k, _, n = frac.partition("/")
        name = name.strip()
        try:
            k, n = float(k), float(n)
        except ValueError:
            raise Bad(f"a segment takes the form 'name:numerator/denominator' (got {part.strip()})")
        need(name != "", f"a segment has no name (got {part.strip()})")
        need(name not in out, f"duplicate segment name: {name}")
        need(n > 0 and 0 <= k <= n, f"{name}: the denominator must be greater than 0, and the numerator between 0 and the denominator")
        out[name] = (k, n)
    return out


def shrunk(b, c):
    """Segments whose denominator moved apart from the others while the numerator did not: [(name, denominator ratio against the rest)]."""
    out = []
    both = [x for x in b if x in c and b[x][0] and c[x][0]]
    while len(both) > 2:  # with two segments nothing says which one is odd
        def part(x, i):
            rest = [y for y in both if y != x]
            return (c[x][i] / b[x][i]) / (sum(c[y][i] for y in rest) / sum(b[y][i] for y in rest))
        x = max(both, key=lambda y: abs(math.log(part(y, 1))))  # the one furthest off, then the others again without it
        top, low = part(x, 0), part(x, 1)
        if abs(math.log(low)) <= math.log(1.25) or abs(math.log(top)) >= abs(math.log(low)) / 3:
            break
        out.append((x, low))
        both.remove(x)
    return out


def decompose(b, c, label=None, level=0.95):
    """Prints the mix and rate split of one base against the comparison and returns its parts."""
    names = [x for x in b if x in c]
    need(names, "no segment is in both periods, so there is nothing to split")
    one_sided = [x for x in [*b, *c] if x not in names]
    if one_sided:
        # A campaign that started or stopped has no rate to compare, so its whole effect is mix: it enters with the rate it had where it ran
        b = {**b, **{x: (0.0, 0.0) for x in c if x not in b}}
        c = {**c, **{x: (0.0, 0.0) for x in b if x not in c}}
        names = [*names, *one_sided]
    nb, nc = sum(v[1] for v in b.values()), sum(v[1] for v in c.values())
    rb, rc = sum(v[0] for v in b.values()) / nb, sum(v[0] for v in c.values()) / nc
    mix = rate = 0.0
    ups = downs = 0
    per = []
    if label:
        print(f"base {label}")
    print(f"{'segment':<10} {'base rate':>10} {'share':>7}   {'comp. rate':>10} {'share':>7}   {'mix eff.':>9} {'rate eff.':>9}   segment difference ({lvl(level)} CI)")
    for name in names:
        (k0, n0), (k1, n1) = b[name], c[name]
        r0, r1 = k0 / n0 if n0 else k1 / n1, k1 / n1 if n1 else k0 / n0
        w0, w1 = n0 / nb, n1 / nc
        m = (w1 - w0) * (r0 + r1) / 2
        r = (w0 + w1) / 2 * (r1 - r0)
        mix += m
        rate += r
        ups += r1 > r0
        downs += r1 < r0
        if not n0 or not n1:
            print(f"{name:<10} {'-' if not n0 else pct(r0):>10} {pct(w0, 1):>7}   {'-' if not n1 else pct(r1):>10} {pct(w1, 1):>7}   {pp(m):>9} {'-':>9}   {'new' if not n0 else 'stopped'}, counted as mix")
            continue
        lo, hi = newcombe(round(k0), round(n0), round(k1), round(n1), level)
        per.append((name, r, r1 - r0, lo, hi))
        print(f"{name:<10} {pct(r0):>10} {pct(w0, 1):>7}   {pct(r1):>10} {pct(w1, 1):>7}   {pp(m):>9} {pp(r):>9}   {pp(r1 - r0)} ({pp(lo)} ~ {pp(hi)})")
    print(f"overall         {pct(rb)} to {pct(rc)}  ({pp(rc - rb)})")
    for name, odd in shrunk(b, c):
        print(f"  Check {name} first: against the other segments its denominator went {'down' if odd < 1 else 'up'} {100 * abs(odd - 1):.0f}% while its numerator hardly moved.")
        print("  A changed definition, a bot filter or a tracking fault looks like this, and so does added low-intent traffic. Settle which before calling its part a rate change, and compare the rest without it.")
    print(f"mix effect      {pp(mix)}  (the part from changed segment shares)")
    print(f"rate effect     {pp(rate)}  (the part from changed rates within segments)")
    total = rc - rb
    size = abs(mix) + abs(rate)
    share = abs(mix) / size if size else 0.0
    way = "point the same way" if mix * rate > 0 else "point opposite ways"
    print(f"mix effect share  {100 * share:.0f}%  (of the summed size of both effects. The two effects {way})")
    if total != 0 and (ups == len(per) and total < 0 or downs == len(per) and total > 0):
        print("  Every segment moves the same way but the overall value moves the other way (Simpson's paradox). The overall value moved because the mix changed.")
        print("  Do not judge by the overall value. Get the interval of each segment difference with diff, and if it includes 0, do not write up or down.")
    elif share >= 0.5:
        print("  Most of the change is a mix change. Write 'mix change', not 'performance change'.")
    elif share >= 0.2:
        print("  Both a mix change and a change within segments are present. Report the two parts separately.")
    else:
        print("  The mix change is a small part. Rates changed within segments (split finer to see the cause).")
    lead = max(per, key=lambda x: abs(x[1]))
    return {"label": label, "total": total, "mix": mix, "rate": rate, "share": share, "per": per, "lead": lead[0]}


def cmd_mix(a):
    if a.base:
        if len(a.segments) != 1:
            print("with --base, give only the comparison: mix --base \"<label>=<segments>\" [--base ...] \"<segments>\"")
            return 2
        bases = []
        for raw in a.base:
            label, sep, segs = raw.partition("=")
            need(sep and label.strip() and segs.strip(), f"--base takes 'label=name:k/n,name:k/n' (got {raw})")
            bases.append((label.strip(), parse_segments(segs)))
        c = parse_segments(a.segments[0])
    else:
        if len(a.segments) != 2:
            print("give the base and the comparison: mix \"<segments>\" \"<segments>\", or several labelled bases with --base")
            return 2
        bases, c = [(None, parse_segments(a.segments[0]))], parse_segments(a.segments[1])
    abnormal = {x.strip() for x in (a.abnormal or [])}
    unknown = abnormal - {lab for lab, _ in bases}
    need(not unknown, f"--abnormal names no --base label: {', '.join(sorted(unknown))}")
    rows = []
    for i, (label, b) in enumerate(bases):
        if i:
            print()
        rows.append(decompose(b, c, label, a.level))
    if len(rows) < 2 and not abnormal:
        return 0
    print()
    print("for citing (one row per base; cite the normal base in the headline and the cards):")
    print(f"{'base':<14} {'normal':<7} {'overall':>10} {'mix eff.':>10} {'rate eff.':>10}   rate effect by segment, segment difference ({lvl(a.level)} CI)")
    for r in rows:
        segs = "; ".join(f"{n} {pp(e)}, {pp(d)} ({pp(lo)} ~ {pp(hi)})" for n, e, d, lo, hi in r["per"])
        normal = "no" if r["label"] in abnormal else "yes"
        print(f"{str(r['label']):<14} {normal:<7} {pp(r['total']):>10} {pp(r['mix']):>10} {pp(r['rate']):>10}   {segs}")
    normal_rows = [r for r in rows if r["label"] not in abnormal]
    if abnormal and normal_rows:
        print(f"  The base marked abnormal ({', '.join(sorted(abnormal))}) is a sensitivity check only. Write the change, the split and any 'main driver' claim against {normal_rows[-1]['label']}.")
    elif abnormal:
        print("  Every base is marked abnormal. Find the last normal period before attributing the change, or say the change cannot be attributed.")
    leads = {r["lead"] for r in rows}
    if len(leads) > 1:
        print(f"  The segment with the largest rate effect differs by base ({', '.join(str(r['label']) + ': ' + r['lead'] for r in rows)}). A 'main driver' claim depends on the base, so name the base next to it.")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--level", type=float, default=0.95)
    common.add_argument("--comparisons", type=int, default=1, help="number of metrics or segments compared in one report. Divides alpha by that number (Bonferroni): wider intervals, a larger sample")
    common.add_argument("--alpha", type=float, default=0.05)
    common.add_argument("--power", type=float, default=None, help="default 0.8")
    common.add_argument("--one-sided", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("ratio", parents=[common]); s.add_argument("k", type=int); s.add_argument("n", type=int); s.set_defaults(fn=cmd_ratio)
    s = sub.add_parser("diff", parents=[common])
    for name in ("k1", "n1", "k2", "n2"):
        s.add_argument(name, type=int)
    s.set_defaults(fn=cmd_diff)
    s = sub.add_parser("change", parents=[common]); s.add_argument("a", type=float); s.add_argument("b", type=float); s.set_defaults(fn=cmd_change)
    s = sub.add_parser("per", parents=[common]); s.add_argument("total", type=float); s.add_argument("count", type=float)
    s.add_argument("--vs", type=float, nargs=2, metavar=("TOTAL", "COUNT"), help="sum and count of the group to compare"); s.set_defaults(fn=cmd_per)
    s = sub.add_parser("back", parents=[common]); s.add_argument("pct", type=float); s.add_argument("--k", type=int); s.add_argument("--n", type=int)
    s.add_argument("--decimals", type=int, default=1); s.set_defaults(fn=cmd_back)
    s = sub.add_parser("threshold", parents=[common]); s.add_argument("n", type=int); s.add_argument("p0", type=float, nargs="?")
    s.add_argument("--vs", type=int, nargs=2, metavar=("K", "N"), help="numerator and denominator of a base group (previous period, control) to compare instead of a threshold")
    s.add_argument("--expected", type=float, help="the rate you expect (0.05 for 5%%): prints how likely each zone is, to see whether the re-judgment can decide anything"); s.set_defaults(fn=cmd_threshold)
    s = sub.add_parser("size", parents=[common]); s.add_argument("p1", type=float); s.add_argument("p2", type=float)
    w = s.add_mutually_exclusive_group()
    w.add_argument("--weekly-total", type=int, help="total entering the experiment per week (all arms together)")
    w.add_argument("--weekly-per-arm", type=int, help="number entering one arm per week")
    s.add_argument("--arms", type=int, default=2, help="number of arms (default 2)")
    s.add_argument("--have", type=int, help="visits of the base period already in hand: how many new ones are needed to compare against them")
    s.add_argument("--observe-days", type=int, help="days each person is observed after entering (7 for 7-day reuse): adds them to the duration"); s.set_defaults(fn=cmd_size)
    s = sub.add_parser("mde", parents=[common]); s.add_argument("p", type=float); s.add_argument("n", type=int); s.set_defaults(fn=cmd_mde)
    s = sub.add_parser("cost", parents=[common]); s.add_argument("spend", type=float); s.add_argument("results", type=int)
    s.add_argument("--goal", type=float, help="the cost per result the team accepts"); s.add_argument("--from", dest="base", type=float, nargs=2, metavar=("SPEND", "RESULTS"), help="spend and results of the earlier period")
    s.add_argument("--next", type=float, help="the budget under discussion"); s.set_defaults(fn=cmd_cost)
    s = sub.add_parser("peek", parents=[common]); s.add_argument("done", type=float, help="days or sample so far"); s.add_argument("planned", type=float, help="planned days or sample")
    s.add_argument("--p", type=float, help="the p-value at this look"); s.set_defaults(fn=cmd_peek)
    s = sub.add_parser("project", parents=[common]); s.add_argument("--done", type=int, nargs=4, required=True, metavar=("kA", "nA", "kB", "nB"), help="results so far")
    s.add_argument("--left", type=int, nargs="+", required=True, metavar="n", help="sample still to come per arm"); s.add_argument("--recent", type=int, nargs=4, metavar=("kA", "nA", "kB", "nB"), help="the later days alone, when the effect moved")
    s.add_argument("--lift", type=float, help="goal as a relative lift (0.10)"); s.add_argument("--points", type=float, help="goal as a difference of the rates (0.02)"); s.set_defaults(fn=cmd_project)
    s = sub.add_parser("fade", parents=[common]); s.add_argument("--early", type=int, nargs=4, required=True, metavar=("kA", "nA", "kB", "nB"))
    s.add_argument("--late", type=int, nargs=4, required=True, metavar=("kA", "nA", "kB", "nB"))
    s.add_argument("--days", type=int, nargs="+", metavar="k n", help="kA nA kB nB for every day: tests the days without a chosen cut"); s.set_defaults(fn=cmd_fade)
    s = sub.add_parser("fpr", parents=[common]); s.add_argument("--success-rate", type=float, help="share of past experiments in this product that were real wins (0.12 for 12%%)")
    s.add_argument("--test", type=float, nargs=3, metavar=("base", "lift", "n"), help="base rate, relative lift worth finding and sample per arm: uses the power the test really had"); s.set_defaults(fn=cmd_fpr)
    s = sub.add_parser("srm", parents=[common]); s.add_argument("counts", type=int, nargs="+"); s.add_argument("--ratio")
    s.add_argument("--tolerance", type=float, nargs="?", const=0.001, help="prints the group size range that is not SRM at this p cutoff (default 0.001)"); s.set_defaults(fn=cmd_srm)
    s = sub.add_parser("mean", parents=[common]); s.add_argument("--csv"); s.add_argument("--col"); s.add_argument("--by")
    s.add_argument("--sum", type=float); s.add_argument("--n", type=float); s.add_argument("--sd", type=float); s.set_defaults(fn=cmd_mean)
    s = sub.add_parser("xmr", parents=[common]); s.add_argument("values", nargs="*"); s.add_argument("--rates")
    s.add_argument("--baseline", type=int, help="how many of the first points build the limits (default: all but the judged ones)")
    s.add_argument("--judge", type=int, default=1, help="how many of the last points are judged (default 1)")
    s.add_argument("--target", type=float, help="target, to print the assurance (a rate as 0.40)")
    s.add_argument("--lower-better", action="store_true"); s.add_argument("--neutral", action="store_true", help="the direction is neither good nor bad (a count that spend buys)")
    s.add_argument("--measure", action="store_true", help="the values are measured, not counted (days, a percent without its n)")
    s.set_defaults(fn=cmd_xmr)
    s = sub.add_parser("pace", parents=[common]); s.add_argument("values", nargs="+"); s.add_argument("--target", type=float, required=True)
    s.add_argument("--left", type=int, required=True, help="periods left until the target date"); s.add_argument("--lower-better", action="store_true"); s.set_defaults(fn=cmd_pace)
    s = sub.add_parser("mix", parents=[common]); s.add_argument("segments", nargs="+", help="base and comparison, or only the comparison with --base")
    s.add_argument("--base", action="append", help="a labelled base 'label=name:k/n,...'; repeat to split the same change against several bases")
    s.add_argument("--abnormal", action="append", help="label of a base whose period was abnormal (paused ads, outage, tracking change, holiday)"); s.set_defaults(fn=cmd_mix)
    s = sub.add_parser("period", parents=[common]); s.add_argument("--csv"); s.add_argument("--date"); s.add_argument("--value")
    s.add_argument("--k"); s.add_argument("--n"); s.add_argument("--where", action="append"); s.add_argument("--unit", default="")
    s.add_argument("--label"); s.add_argument("--spec", action="store_true"); s.set_defaults(fn=cmd_period)
    if not argv:
        print(__doc__)
        return 2
    a = ap.parse_args(argv)
    if not a.cmd:
        print(__doc__)
        return 2
    try:
        need(0 < a.level < 1, f"--level must be between 0 and 1 (0.95 for 95%). Got {a.level:g}")
        need(0 < a.alpha < 1, f"--alpha must be between 0 and 1. Got {a.alpha:g}")
        a.power_given = a.power is not None
        a.power = 0.8 if a.power is None else a.power
        need(0 < a.power < 1, f"--power must be between 0 and 1. Got {a.power:g}")
        need(a.comparisons >= 1, f"--comparisons must be 1 or more. Got {a.comparisons}")
        if a.comparisons > 1 and a.cmd in ("change", "per", "back", "xmr", "project", "srm"):
            print(f"--comparisons changes nothing here: {a.cmd} gives no confidence interval and no test of a metric.")
        elif a.comparisons > 1:
            a.level, a.alpha = 1 - (1 - a.level) / a.comparisons, a.alpha / a.comparisons
            print(f"for {a.comparisons} comparisons: every interval is {lvl(a.level)}, every test at alpha {a.alpha:.4g} (Bonferroni correction).",
                  file=sys.stderr if getattr(a, "spec", False) else sys.stdout)
        return a.fn(a)
    except Bad as e:
        print(e)
        return 2
    except (ZeroDivisionError, ValueError, OverflowError) as e:
        print(f"cannot compute with this input: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
