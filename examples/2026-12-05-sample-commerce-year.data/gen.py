#!/usr/bin/env python3
"""Generate the synthetic example data for a fictional online shop over one year: daily rows, cohorts,
an ad holdout, customer contact tags (VOC), and for role analysis payment logs, error codes, deploys,
contact handling times and ad budgets.
These are not real company numbers. The fixed seed always produces the same files.

Usage: python3 -I examples/2026-12-05-sample-commerce-year.data/gen.py
"""
import csv
import datetime as dt
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
R = random.Random(20261205)
START, END = dt.date(2025, 11, 1), dt.date(2026, 12, 4)
CHANNELS = {"search ads": 0.25, "paid social": 0.20, "organic search": 0.25, "direct": 0.20, "referral": 0.10}
NEW_SHARE = {"search ads": 0.75, "paid social": 0.78, "organic search": 0.5, "direct": 0.25, "referral": 0.6}
MONTH = {1: 0.95, 2: 0.86, 3: 1.0, 4: 0.96, 5: 1.0, 6: 0.95, 7: 0.9, 8: 0.9, 9: 1.0, 10: 1.04, 11: 1.12, 12: 1.22}
WEEKDAY = [1.0, 0.98, 0.97, 0.99, 1.04, 1.15, 1.2]
CVR_WEEKDAY = [1.02, 1.03, 1.02, 1.01, 1.0, 0.94, 0.93]
BLACK_FRIDAY = {dt.date(2025, 11, 28), dt.date(2026, 11, 27)}
SPRING_SALE = (dt.date(2026, 3, 2), dt.date(2026, 3, 8))
OUTAGE = dt.date(2026, 7, 14)
PAY_CHANGE = dt.date(2026, 10, 15)
SOCIAL_UP = dt.date(2026, 9, 1)
PC_CAMPAIGN = (dt.date(2026, 11, 2), dt.date(2026, 12, 4))


def noisy(x, sd=0.04):
    return x * math.exp(R.gauss(0, sd))


def days():
    d = START
    while d <= END:
        yield d
        d += dt.timedelta(days=1)


def daily():
    rows = []
    for d in days():
        weeks = (d - START).days / 7
        base = 6000 * (1 + 0.0022 * weeks) * MONTH[d.month] * WEEKDAY[d.weekday()]
        if any(0 <= (d - b).days <= 3 for b in BLACK_FRIDAY):
            base *= 1.8 if d in BLACK_FRIDAY else 1.3
        if SPRING_SALE[0] <= d <= SPRING_SALE[1]:
            base *= 1.3
        share = dict(CHANNELS)
        if d >= SOCIAL_UP:
            share["paid social"] = 0.30
            share["direct"] = 0.15
            share["referral"] = 0.05
        pc_share = 0.38 if PC_CAMPAIGN[0] <= d <= PC_CAMPAIGN[1] else 0.30
        for ch, s in share.items():
            ch_vis = noisy(base * s)
            cost_per = {"search ads": 450, "paid social": 380 if d < SOCIAL_UP else 520}.get(ch, 0)
            for cust in ("new", "returning"):
                cs = NEW_SHARE[ch] if cust == "new" else 1 - NEW_SHARE[ch]
                for dev in ("mobile", "PC"):
                    ds = pc_share if dev == "PC" else 1 - pc_share
                    vis = ch_vis * cs * ds
                    pv = vis * noisy(0.62, 0.02)
                    cart = pv * noisy(0.22, 0.03)
                    chk = cart * noisy(0.65 if dev == "PC" else 0.48, 0.03)
                    pay = 0.72 if dev == "PC" else (0.49 if d >= PAY_CHANGE else 0.56)
                    pay *= CVR_WEEKDAY[d.weekday()] * (1.12 if cust == "returning" else 1.0)
                    if ch == "paid social" and d >= SOCIAL_UP:
                        pay *= 0.9
                    orders = chk * noisy(min(pay, 0.95), 0.04)
                    aov = (61000 if cust == "returning" else 52000) * (1.08 if d.month in (11, 12) else 1.0)
                    revenue = orders * noisy(aov, 0.05)
                    refund_rate = 0.09 if any(0 <= (d - b).days <= 3 for b in BLACK_FRIDAY) else 0.06
                    refund = revenue * noisy(refund_rate, 0.15)
                    recorded = vis * (0.35 if d == OUTAGE else 1.0)
                    rows.append([d.isoformat(), ch, cust, dev, round(recorded), round(pv), round(cart), round(chk), round(orders),
                                 round(revenue, -2), round(refund, -2), round(vis * cost_per, -2)])
    with open(os.path.join(HERE, "daily.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "channel", "customer", "device", "visitors", "product_views", "carts", "checkouts", "orders",
                    "revenue", "refund", "ad_cost"])
        w.writerows(rows)
    return rows


def cohort(rows):
    """Monthly cohorts of new buyers, split into paid social and other. Each month lists repeat buyers and revenue."""
    buyers = {}
    for d, ch, cust, dev, vis, pv, cart, chk, orders, rev, ref, cost in rows:
        if cust != "new":
            continue
        key = (d[:7], "paid social" if ch == "paid social" else "other")
        buyers[key] = buyers.get(key, 0) + orders
    curve = {"paid social": [1, 0.15, 0.10, 0.08, 0.07, 0.065, 0.06], "other": [1, 0.24, 0.17, 0.14, 0.12, 0.11, 0.105]}
    out = []
    last = dt.date(2026, 11, 30)
    for (m, grp), n in sorted(buyers.items()):
        y, mo = map(int, m.split("-"))
        for k in range(0, 13):
            yy, mm = y + (mo - 1 + k) // 12, (mo - 1 + k) % 12 + 1
            if dt.date(yy, mm, 1) > last:
                break
            c = curve[grp]
            share = c[k] if k < len(c) else c[-1] * (0.99 ** (k - len(c) + 1))
            active = round(n * noisy(share, 0.03)) if k else round(n)
            aov = 52000 if k == 0 else 60000
            out.append([m, grp, round(n), k, active, round(active * noisy(aov, 0.03), -2)])
    with open(os.path.join(HERE, "cohort.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cohort_month", "channel_group", "new_buyers", "months_since", "active_buyers", "revenue"])
        w.writerows(out)


def holdout():
    """Paid social conversion lift test (2026-10-05 to 11-01). 10% of users were held out from ads. Purchases attributed by the ad platform are listed too."""
    with open(os.path.join(HERE, "holdout.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["group", "users", "purchasers", "revenue", "ad_cost", "platform_attributed_purchases", "platform_attributed_revenue"])
        w.writerow(["exposed", 1800000, 9180, 486540000, 98400000, 3950, 209350000])
        w.writerow(["holdout", 200500, 945, 49140000, 0, 0, 0])


def voc():
    """Weekly customer contact counts by tag (from the week of 2026-09-07). Payment errors rise after the mobile checkout change on Oct 15."""
    out = []
    w0 = dt.date(2026, 9, 7)
    for i in range(13):
        s = w0 + dt.timedelta(days=7 * i)
        after = s >= PAY_CHANGE - dt.timedelta(days=3)
        out.append([s.isoformat(), "payment error", round(noisy(64 if after else 18, 0.1))])
        out.append([s.isoformat(), "delivery delay", round(noisy(40, 0.15))])
        out.append([s.isoformat(), "shipping fee", round(noisy(31, 0.15))])
        out.append([s.isoformat(), "product question", round(noisy(120, 0.1))])
    with open(os.path.join(HERE, "voc.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["week_start", "tag", "tickets"])
        wr.writerows(out)
    return out


# Role analysis data uses its own seed so the first four files stay the same
R2 = random.Random(20261206)
OPS_START = dt.date(2026, 9, 1)
CODES = ["card input validation", "identity verification timeout", "payment gateway error", "other"]


def payments(rows):
    """Payment log (from 2026-09-01) per device: attempts, gateway approvals, orders counted by analytics, error events, payment API latency."""
    agg = {}
    for d, ch, cust, dev, vis, pv, cart, chk, orders, rev, ref, cost in rows:
        if d < OPS_START.isoformat():
            continue
        a = agg.setdefault((d, dev), [0, 0])
        a[0] += chk
        a[1] += orders
    out, errs = [], []
    for (d, dev), (chk, orders) in sorted(agg.items()):
        after = d >= PAY_CHANGE.isoformat()
        approved = round(orders * (1 + R2.gauss(0.011, 0.002)))
        rate = 0.031 if dev == "PC" else (0.118 if after else 0.042)
        events = round(chk * rate * math.exp(R2.gauss(0, 0.08)))
        mix = ([0.22, 0.31, 0.27, 0.20] if dev == "PC" or not after else [0.61, 0.15, 0.13, 0.11])
        left = events
        for i, (code, s) in enumerate(zip(CODES, mix)):
            c = left if i == len(CODES) - 1 else min(left, round(events * s * math.exp(R2.gauss(0, 0.1))))
            left -= c
            errs.append([d, dev, code, c])
        p50 = round(820 * math.exp(R2.gauss(0, 0.05)))
        p90 = round(2100 * math.exp(R2.gauss(0, 0.07)))
        out.append([d, dev, chk, approved, orders, events, p50, p90])
    with open(os.path.join(HERE, "payments.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "device", "attempts", "pg_approved", "analytics_orders", "error_events", "p50_ms", "p90_ms"])
        w.writerows(out)
    with open(os.path.join(HERE, "payment_errors.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "device", "code", "count"])
        w.writerows(errs)


def deploys():
    with open(os.path.join(HERE, "deploys.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "service", "change"])
        w.writerow(["2026-09-24", "web", "lazy loading for product detail images"])
        w.writerow(["2026-10-15", "mobile-checkout", "checkout merged into one page, card number field auto-split"])
        w.writerow(["2026-11-02", "web", "PC campaign banner"])
        w.writerow(["2026-11-19", "api", "order lookup cache"])


def support(voc_rows):
    """Contact handling time in hours. Adds the median and 90th percentile to the same weeks and tags as voc.csv."""
    base = {"payment error": (5.0, 20.0), "delivery delay": (9.0, 30.0), "shipping fee": (3.0, 10.0), "product question": (4.0, 14.0)}
    out = []
    for s, tag, n in voc_rows:
        med, p90 = base[tag]
        if tag == "payment error" and s >= (PAY_CHANGE - dt.timedelta(days=3)).isoformat():
            med, p90 = med * 2.3, p90 * 2.1
        out.append([s, tag, n, round(med * math.exp(R2.gauss(0, 0.08)), 1), round(p90 * math.exp(R2.gauss(0, 0.1)), 1)])
    with open(os.path.join(HERE, "support.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["week_start", "tag", "tickets", "median_hours", "p90_hours"])
        w.writerows(out)


def budget():
    """Planned monthly ad budget. Actual spend is ad_cost in daily.csv."""
    plan = {"search ads": 28000000, "paid social": 15000000}
    with open(os.path.join(HERE, "budget.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["month", "channel", "budget"])
        for m in ("2026-08", "2026-09", "2026-10", "2026-11"):
            for ch, b in plan.items():
                w.writerow([m, ch, b if not (ch == "paid social" and m >= "2026-09") else 30000000])


if __name__ == "__main__":
    rows = daily()
    cohort(rows)
    holdout()
    support(voc())
    payments(rows)
    deploys()
    budget()
    print("Wrote: daily.csv, cohort.csv, holdout.csv, voc.csv, payments.csv, payment_errors.csv, deploys.csv, support.csv, budget.csv")
