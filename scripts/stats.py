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
  python3 -I scripts/stats.py size 0.136 0.16 --weekly-total 1546   sample per arm for comparing two rates, and the weeks it takes
                                                          (--weekly-total is the weekly inflow of all arms together, --weekly-per-arm of one arm)
  python3 -I scripts/stats.py mde 0.136 1546              smallest difference detectable with n per arm (MDE)
  python3 -I scripts/stats.py fpr --success-rate 0.12     false positive risk of a significant win, from the team's past success rate.
                                                          Without --success-rate, prints the published range of success rates, marked assumed
  python3 -I scripts/stats.py srm 5000 5200 --ratio 1:1   SRM (sample ratio mismatch) chi-square
  python3 -I scripts/stats.py srm 5000 5200 --tolerance   group size range that is not SRM for the same total (for judging a re-run)
  python3 -I scripts/stats.py mean --csv orders.csv --col revenue --by variant   mean of per-user values with a 95% confidence interval, and the difference interval for two groups
  python3 -I scripts/stats.py mean --sum 14520000 --n 10100 [--sd 3200]     with only a sum and a count, the mean only; with a standard deviation, the interval too
  python3 -I scripts/stats.py mix "ads:231/2178,other:17/184" "ads:300/1386,other:18/160"
                                                          splits the change of an overall rate into mix effect and rate effect (the first is the base)
  python3 -I scripts/stats.py period --csv daily.csv --date date --value revenue [--where channel=search]
  python3 -I scripts/stats.py period --csv daily.csv --date date --k orders --n visitors   for a rate, the numerator and denominator columns
                                                          finds the smallest grain of the data, regroups it into larger grains and prints DoD, WoW, MoM, QoQ, YoY,
                                                          the 7-day moving average, weekday index, outliers and periods in progress. --spec prints a periods chart spec
Run without arguments, it prints this help and exits with code 2 (like the other scripts).
Common options: --level 0.95 (interval), --alpha 0.05, --power 0.8, --one-sided
                --comparisons 6 (with six metrics or segments compared, widens the intervals to match. Bonferroni correction)
"""
import argparse
import math
import sys
from statistics import NormalDist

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
    print(f"alpha {a.alpha:g} {side}, power {a.power:g}  (FPR = P(no real effect | significant win))")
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
    print("  Write it next to the p-value of a significant goal metric. It is not the chance the result is wrong in general;")
    print("  it is the share of significant wins that would be false, given how often ideas really work.")
    print("  Low power raises it (set --power to the power the test really had). A surprising or very large lift needs")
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
        print("  A before and after comparison is not an experiment. Even past the line, check the cause separately.")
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
    rule = 16 * pb * (1 - pb) / (p2 - p1) ** 2
    side = "one-sided" if a.one_sided else "two-sided"
    print(f"base {pct(p1)} to {pct(p2)} ({pp(p2 - p1)}, relative {100 * (p2 - p1) / p1:+.1f}%)")
    print(f"sample per arm  {per:,}  (alpha {a.alpha:g} {side}, power {a.power:g})")
    print(f"total sample    {per * a.arms:,}  ({a.arms} arms)")
    print(f"rule of thumb   {math.ceil(rule - 1e-9):,} per arm  (16 × p(1 − p) / δ², p is the mean of the two rates, for cross-checking)")
    base = 16 * p1 * (1 - p1) / (p2 - p1) ** 2
    print(f"base rate rule  {math.ceil(base - 1e-9):,} per arm  (the same formula with the base rate only. It drifts from the value above when the difference is large)")
    if weekly:
        weeks = per * a.arms / weekly
        given = "--weekly-total" if a.weekly_total is not None else "--weekly-per-arm"
        print(f"duration        {weeks:.1f} weeks  (total weekly inflow {weekly:,.0f}, per arm {weekly / a.arms:,.0f}, given as {given}), rounded up to whole weeks {max(1, math.ceil(weeks))}")
        print("  Run an experiment for at least one week to cover weekday effects, then extend in whole weeks.")
        print("  For metrics measured later (such as 7-day reuse), add the observation window of the last people to enter.")
    return 0


def cmd_mde(a):
    p, n = a.p, a.n
    need_rate(p, "the base rate")
    need(n >= 2, f"the sample per arm must be 2 or more (got {n})")
    def solve(direction):
        lo, hi = 1e-9, (1 - p - 1e-9) if direction > 0 else (p - 1e-9)
        for _ in range(200):
            mid = (lo + hi) / 2
            need = size_two(p, p + direction * mid, a.alpha, a.power, a.one_sided)
            if need > n:
                lo = mid
            else:
                hi = mid
        return hi
    up, down = solve(+1), solve(-1)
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


def mean_ci(xs, level):
    n = len(xs)
    m = sum(xs) / n
    if n < 2:
        return m, None, None
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return m, sd, NormalDist().inv_cdf(1 - (1 - level) / 2) * sd / math.sqrt(n)


def cmd_mean(a):
    """Mean of non-rate values such as amounts or durations. An interval needs per-user values."""
    z = N01.inv_cdf(1 - (1 - a.level) / 2)
    lv = lvl(a.level)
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
            top = sorted(xs, reverse=True)[:max(1, len(xs) // 100)]
            if xs and sum(xs) > 0 and sum(top) / sum(xs) > 0.3:
                print(f"  The top 1% hold {100 * sum(top) / sum(xs):.0f}% of the sum. A few people move the mean. Look at the median too.")
        if len(stats) == 2:
            (g1, (m1, s1, n1)), (g2, (m2, s2, n2)) = list(stats.items())
            if s1 is not None and s2 is not None:
                se = math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
                d = m2 - m1
                print(f"difference ({g2} − {g1})  {d:+,.2f}  {lv} CI {d - z * se:+,.2f} ~ {d + z * se:+,.2f}  (Welch approximation)" + (f", relative {100 * d / m1:+.1f}%" if m1 else ""))
                if (d - z * se) <= 0 <= (d + z * se):
                    print("  The interval includes 0. Do not claim a direction.")
        return 0
    need(a.sum is not None and a.n, "give a --csv file, or --sum and --n")
    need(a.n > 0, "--n must be greater than 0")
    m = a.sum / a.n
    if a.sd is None:
        print(f"mean            {m:,.2f}  ({num(a.sum)} / {num(a.n)}), no interval")
        print("  A sum and a count alone give no interval. Write 'no interval' in the report and ask for per-user values.")
        return 0
    half = z * a.sd / math.sqrt(a.n)
    print(f"mean            {m:,.2f}  ({num(a.sum)} / {num(a.n)}), {lv} CI {m - half:,.2f} ~ {m + half:,.2f}")
    if a.n < 30:
        print("  n is below 30, so the normal approximation interval may come out too narrow.")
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


def cmd_mix(a):
    b, c = parse_segments(a.before), parse_segments(a.after)
    names = [x for x in b if x in c]
    if len(names) != len(b) or len(names) != len(c):
        print("the segment names before and after must match")
        return 2
    nb, nc = sum(v[1] for v in b.values()), sum(v[1] for v in c.values())
    rb, rc = sum(v[0] for v in b.values()) / nb, sum(v[0] for v in c.values()) / nc
    mix = rate = 0.0
    ups = downs = 0
    print(f"{'segment':<10} {'base rate':>10} {'share':>7}   {'comp. rate':>10} {'share':>7}   {'mix eff.':>9} {'rate eff.':>9}")
    for name in names:
        (k0, n0), (k1, n1) = b[name], c[name]
        r0, r1, w0, w1 = k0 / n0, k1 / n1, n0 / nb, n1 / nc
        m = (w1 - w0) * (r0 + r1) / 2
        r = (w0 + w1) / 2 * (r1 - r0)
        mix += m
        rate += r
        ups += r1 > r0
        downs += r1 < r0
        print(f"{name:<10} {pct(r0):>10} {pct(w0, 1):>7}   {pct(r1):>10} {pct(w1, 1):>7}   {pp(m):>9} {pp(r):>9}")
    print(f"overall         {pct(rb)} to {pct(rc)}  ({pp(rc - rb)})")
    print(f"mix effect      {pp(mix)}  (the part from changed segment shares)")
    print(f"rate effect     {pp(rate)}  (the part from changed rates within segments)")
    total = rc - rb
    size = abs(mix) + abs(rate)
    share = abs(mix) / size if size else 0.0
    way = "point the same way" if mix * rate > 0 else "point opposite ways"
    print(f"mix effect share  {100 * share:.0f}%  (of the summed size of both effects. The two effects {way})")
    if total != 0 and (ups == len(names) and total < 0 or downs == len(names) and total > 0):
        print("  Every segment moves the same way but the overall value moves the other way (Simpson's paradox). The overall value moved because the mix changed.")
        print("  Do not judge by the overall value. Get the interval of each segment difference with diff, and if it includes 0, do not write up or down.")
    elif share >= 0.5:
        print("  Most of the change is a mix change. Write 'mix change', not 'performance change'.")
    elif share >= 0.2:
        print("  Both a mix change and a change within segments are present. Report the two parts separately.")
    else:
        print("  The mix change is a small part. Rates changed within segments (split finer to see the cause).")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--level", type=float, default=0.95)
    common.add_argument("--comparisons", type=int, default=1, help="number of metrics or segments compared in one report. Widens the intervals using alpha divided by that number (Bonferroni)")
    common.add_argument("--alpha", type=float, default=0.05)
    common.add_argument("--power", type=float, default=0.8)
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
    s.add_argument("--vs", type=int, nargs=2, metavar=("K", "N"), help="numerator and denominator of a base group (previous period, control) to compare instead of a threshold"); s.set_defaults(fn=cmd_threshold)
    s = sub.add_parser("size", parents=[common]); s.add_argument("p1", type=float); s.add_argument("p2", type=float)
    w = s.add_mutually_exclusive_group()
    w.add_argument("--weekly-total", type=int, help="total entering the experiment per week (all arms together)")
    w.add_argument("--weekly-per-arm", type=int, help="number entering one arm per week")
    s.add_argument("--arms", type=int, default=2, help="number of arms (default 2)"); s.set_defaults(fn=cmd_size)
    s = sub.add_parser("mde", parents=[common]); s.add_argument("p", type=float); s.add_argument("n", type=int); s.set_defaults(fn=cmd_mde)
    s = sub.add_parser("fpr", parents=[common]); s.add_argument("--success-rate", type=float, help="share of past experiments in this product that were real wins (0.12 for 12%)"); s.set_defaults(fn=cmd_fpr)
    s = sub.add_parser("srm", parents=[common]); s.add_argument("counts", type=int, nargs="+"); s.add_argument("--ratio")
    s.add_argument("--tolerance", type=float, nargs="?", const=0.001, help="prints the group size range that is not SRM at this p cutoff (default 0.001)"); s.set_defaults(fn=cmd_srm)
    s = sub.add_parser("mean", parents=[common]); s.add_argument("--csv"); s.add_argument("--col"); s.add_argument("--by")
    s.add_argument("--sum", type=float); s.add_argument("--n", type=float); s.add_argument("--sd", type=float); s.set_defaults(fn=cmd_mean)
    s = sub.add_parser("mix", parents=[common]); s.add_argument("before"); s.add_argument("after"); s.set_defaults(fn=cmd_mix)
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
        need(0 < a.power < 1, f"--power must be between 0 and 1. Got {a.power:g}")
        need(a.comparisons >= 1, f"--comparisons must be 1 or more. Got {a.comparisons}")
        if a.comparisons > 1:
            a.level = 1 - (1 - a.level) / a.comparisons
            print(f"raised the confidence level to {lvl(a.level)} for {a.comparisons} comparisons (Bonferroni correction).")
        return a.fn(a)
    except Bad as e:
        print(e)
        return 2
    except (ZeroDivisionError, ValueError, OverflowError) as e:
        print(f"cannot compute with this input: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
