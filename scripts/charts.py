#!/usr/bin/env python3
"""Makes chart fragments (HTML and inline SVG) to paste into a report. Standard library only.

This script exists so nobody computes coordinates by hand. Give it a JSON spec and it prints a <figure class="chart"> fragment
that fits the CSS of assets/template.html. Rates carry data-k and data-n for the checker to read.
How to pick a shape and the fields of each spec are in references/visual.md section 5 and references/charts.md (charts.py help <kind>).

Usage (spec as an argument or on standard input):
  python3 -I scripts/charts.py line_ci '<json>'    rate over time: points, line and a 95% confidence band (instead of bars)
  python3 -I scripts/charts.py yoy_overlay '<json>'  the same period last year over this year (line for rates, bars for counts)
  python3 -I scripts/charts.py dumbbell '<json>'   two groups or two points in time of one metric, as two dots and a line
  python3 -I scripts/charts.py slope '<json>'      change in mix shares between two points in time
  python3 -I scripts/charts.py bars '<json>'       vertical bars of a countable amount per period, with floor and target lines
  python3 -I scripts/charts.py funnel '<json>'     horizontal bars per stage with stage conversion rates
  python3 -I scripts/charts.py interval '<json>'   rates and their 95% confidence intervals as dots and whiskers on one axis
  python3 -I scripts/charts.py delta '<json>'      difference of two groups (or two periods) and its 95% confidence interval, as dots and whiskers against 0
  python3 -I scripts/charts.py stack '<json>'      one bar split into the parts of a whole
  python3 -I scripts/charts.py spark '<json>'      small bars for a key number card (decoration; write the values as text)
  python3 -I scripts/charts.py signals '<json>'    process behaviour charts, one per metric, on one baseline window and one judged window
  python3 -I scripts/charts.py pace '<json>'       the pace needed to reach a dated target; a trend and a target-reach call only from 8 points
  python3 -I scripts/charts.py cohort '<json>'     cohort table with a call per cohort against a floor
  python3 -I scripts/charts.py campaigns '<json>'  a call per campaign set by rule; hold without spend or without the campaign's own cohort
  python3 -I scripts/charts.py tree '<json>'       a north star as a chain of inputs on one cohort, with each input's share of the change
  python3 -I scripts/charts.py portfolio '<json>'  experiments with their empty cells and the sample each needs
  python3 -I scripts/charts.py switch '<json>'     tabs over charts drawn in advance (a level such as all or one campaign)
  python3 -I scripts/charts.py step_change '<json>'  each funnel step's conversion against the previous period; colored only when the difference is clear
  python3 -I scripts/charts.py leavers '<json>'    the last state of the people who left, as one 100% bar with a row per state
  python3 -I scripts/charts.py funnel_small '<json>' one small funnel per segment on the same scale
  python3 -I scripts/charts.py step_table '<json>' step conversion by segment against the average, marked only when the interval is clear of it
  python3 -I scripts/charts.py opportunity '<json>' how many more would reach the outcome if a step converted like its best segment (simple arithmetic)

Spec examples:
  bars     {"label":"WAU","unit":"users","points":[{"x":"11/20-26","value":145},{"x":"11/27-12/3","value":214}],
            "lines":[{"label":"Floor","value":150,"kind":"floor"},{"label":"Target","value":700,"kind":"target"}]}
           To compare groups, put the group name in "x". The last bar is darker, so put the side you want to change last.
           For a rate, set "unit":"%" and give "k","n" for each point. Mark numbers back-calculated from a rate with "approx":
           "approx":"n" for the denominator, "k" for the numerator, "kn" for both (true is the same as "n"). Leave it out for received counts.
           With "k","n", "value" can be left out (it is computed from numerator/denominator). A given value is checked against them.
           A period without a value takes "value":null,"note":"sample too small".
  line_ci  {"label":"Sign-up CVR","unit":"%","points":[{"x":"11/20-26","k":244,"n":3050,"prev_k":200,"prev_n":3000}],"lines":[...]}
           Same fields as bars. prev_k, prev_n (prev for values) overlay the same period last year. For non-rates give value only
  dumbbell {"label":"Checkout completion","a_label":"Before","b_label":"After","rows":[{"name":"Mobile","a":[5130,9089],"b":[4543,9248]}]}
  slope    {"label":"Device share","unit":"users","a_label":"Oct","b_label":"Nov","parts":[{"name":"Mobile","a":157784,"b":156002}]}
  funnel   {"label":"Funnel, last 7 days","steps":[{"name":"Visit","value":1546,"unit":"devices"},{"name":"Sign-up","value":318,"unit":"users"},
            {"name":"7-day reuse","value":0,"of":141,"unit":"users","detached":true,"note":"another week's cohort"}]}
  interval {"label":"7-day reuse rate","rows":[{"name":"Signed up 11/13-19","k":7,"n":40,"unit":"users","approx":"kn"}],
            "lines":[{"label":"Floor","value":10,"kind":"floor"}],"max":40}
           Give "approx" for rows drawn from back-calculated numbers. The numbers get a leading ≈ and the row name says which side was back-calculated.
  delta    {"label":"B minus A","rows":[{"name":"Purchase CVR","a":[484,10100],"b":[551,10850],"note":"primary metric"}],"decimals":2}
           "a" is the base (control or previous period), "b" the side compared, each [numerator, denominator]. The difference is b − a.
           A practical margin (MDE) is given as "lines":[{"label":"Practical margin","value":0.5,"assumed":true}] (in percentage points; a positive value draws both ±).
           If the team did not set it and the value is assumed, set "assumed":true and the label gets an "(assumed)" mark.
  stack    {"label":"WAU mix","unit":"users","parts":[{"name":"New","value":210},{"name":"Returning","value":4}]}
  spark    {"values":[41,145,214],"line":150}
  periods  {"label":"Purchase CVR","unit":"%","grain":"day","default":"week","points":[{"d":"2026-11-30","k":336,"n":7618}],
            "events":[{"d":"2026-11-27","label":"Black Friday"}],"id":"cvr"}
           Period switch chart. points are values at the smallest grain (k, n for rates, otherwise v). stats.py period --spec makes them.
           Of the day, week, month, quarter and year tabs, only grains the data supports are enabled; periods in progress are left out of the bars and compared over the same number of days.
           Amounts can be shown divided, as in "scale":1000,"scale_unit":"k USD". Comparison sentences use the same form as the fill.py macros, so the checker recomputes them
  signals  {"x":["W1","W2"],"baseline":7,"judge":1,"rows":[{"name":"Sign-up CVR","pairs":[[240,3100],[251,3180]],"target":15},
            {"name":"Visits","values":[3100,3180],"unit":"devices","neutral":true}]}
           pairs are [k, n] per period for a rate, values are counts. "neutral":true for a count that spend buys: an increase, not an improvement
  pace     {"unit":"users","points":[{"x":"W1","value":153},{"x":"W2","value":46}],"target":700,"left":4,"target_x":"Dec 31"}
  cohort   {"ages":["D1","D7"],"key":"D7","floor":10,"rows":[{"name":"Nov 20-26","n":244,"k":[85,29]},{"name":"Nov 27-Dec 3","n":408,"k":[131,null]}]}
  campaigns {"reuse":{"label":"D7 retention","floor":10},"max_cost":25000,"rows":[{"name":"Search","k":96,"n":420,"spend":480000,"cohort":{"k":22,"n":96}}]}
  tree     {"cohort":"Nov 20-26","nodes":[{"name":"Visits","value":3050,"prev":3200},{"name":"Sign-up","k":244,"n":3050,"prev":[256,3200]}]}
  portfolio {"weekly":400,"rows":[{"name":"Onboarding","hypothesis":"...","goal":"D7 retention","rule":"...","base":14.2,"mde":3.8,"state":"planned"}]}
  switch   {"label":"Level","options":[{"name":"All","kind":"funnel","spec":{...}},{"name":"Search ads","kind":"funnel","spec":{...}}]}
  funnel   a trapezoid whose width is the count by default; "form":"bars" or "flow" draws that form instead. "forms":["bars","flow"] (or true)
           adds a view switch with the trapezoid first, bars, and a flow whose lost people fall away below.
  step_change {"a_label":"Nov 20-26","b_label":"Nov 27-Dec 3","steps":[{"name":"Visit","value":2400,"prev":3050,"unit":"devices"},
            {"name":"Sign-up","value":408,"prev":244,"unit":"users"},{"name":"Used on day 0","value":290,"prev":171,"unit":"users"}]}
           the same steps as a funnel, each with the count of the previous period in "prev"
  leavers  {"unit":"users","parts":[{"name":"Used normally on sign-up day","value":180,"kind":"ok"},{"name":"Never used","value":60,"kind":"unused"},
            {"name":"Ran out of credits","value":40,"kind":"exhausted"},{"name":"Last run failed","value":12,"kind":"failed"}]}
  funnel_small, step_table, opportunity, stage_mix share one shape:
           {"steps":[{"name":"Visit","unit":"devices"},{"name":"Sign-up","unit":"users"},{"name":"Used on day 0","unit":"users"}],
            "segment_label":"campaigns","parts":[{"name":"Search ads","values":[420,96,70]},{"name":"Social ads A","values":[380,84,40]}]}
           opportunity also takes "outcome":"Sign-up" (the step whose count would rise; the last step by default)
  Any spec takes "sub" (who, what, when), "source", "synthetic":true (made-up numbers, said on the chart) and "metric":"<id>" (ties values to the metric dictionary).
"""
import html
import re
import json
import math
import os
import pathlib
import sys

sys.dont_write_bytecode = True  # the skill folder may be shared or read-only
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stats import newcombe, wilson  # noqa: E402
import l10n  # noqa: E402

T = l10n.t


def esc(s):
    return html.escape(str(s), quote=True)


def us(unit):
    """A unit as it follows a number: a word in Latin letters takes a space before it (1,546 devices), a sign or a Korean counter does not (13%, 40명)."""
    unit = str(unit or "")
    return (" " + unit) if unit[:1].isascii() and unit[:1].isalnum() else unit


MEASURED = re.compile(  # percentages, then lengths of time, in the six report languages
    r"[%％](?:p|포인트|ポイント)?|pp|p\.p|bps?|pct|per ?cent(?:age points?)?|퍼센트(?:포인트)?|パーセント(?:ポイント)?|ポイント|prozent(?:punkte?)?|pour ?cent|por ?cento"
    r"|ms|[smhdjwy]|(?:min|sec|sek|seg|std|hr|wk|mo|yr|(?:(?:business|working) )?day|hour|minute|second|week|month|quarter|year|jour|heure|seconde|semaine|trimestre|année|an|dia|hora|minuto|segundo|semana|ano)s?"
    r"|jours ouvrés|dias úteis|mois|m[eê]s(?:es)?|(?:werk)?tage?n?|stunden?|minuten?|sekunden?|wochen?|monate?n?|quartale?n?|jahre?n?"
    r"|(?:영업)?일|시간|분|초|주|개월|달|분기|년|(?:営業)?日間?|時間|分間?|秒間?|週間?|[かカヵヶケ]?月間?|四半期|年間?", re.I)


def whole(v):
    return None if v is None else int(v)


def baseline_of(name, baseline, judge, periods, longest=None):
    """The declared baseline of one row. It names the first periods of the chart, so a row with fewer periods leaves open which ones are meant,
    and a wrong guess would lose a signal without a word. A new metric, too short for limits anyway, holds what is left of the baseline.
    Without longest, the row has a baseline of its own."""
    from stats import fits, XMR_MIN
    new = longest is not None and periods <= XMR_MIN and (baseline is None or baseline > 0)
    longest = longest or periods
    if not new and not fits(baseline, judge, longest):
        raise ValueError(f'"baseline" {baseline} and "judge" {judge} do not fit in {longest} periods')
    if baseline is not None and XMR_MIN < periods < longest:
        raise ValueError(f'{name}: "baseline" {baseline} names the first periods of the chart, but this row has {periods} periods and another has {longest}. '
                         'Give every row the same periods: null before the first value of a metric measured later, or a shorter history for the longer row')
    return None if baseline is None else baseline - (longest - periods)


def counted(r, unit):
    """Whether the whole numbers of a row count events. A percent or a length of time does not; "count" in the spec settles it."""
    return r.get("count", not MEASURED.fullmatch(str(unit or "").strip().rstrip(".")))


def num(v):
    return l10n.num(v, 0 if float(v).is_integer() else 1)


def raw(v):
    """A number for data attributes, the same in every language."""
    return f"{v:.0f}" if float(v).is_integer() else f"{v:.1f}"


def pc(v, d=1):
    return l10n.pct(v, d)


def pp(v, d=1):
    return l10n.pp(v, d)


def rng(lo, hi, unit="%", d=1, sign=False):
    return l10n.span(lo, hi, unit, d, sign)


APPROX = {"n": "approx_n", "k": "approx_k", "kn": "approx_kn"}


def approx_of(p):
    """Which side was back-calculated ("", "n", "k", "kn"), so the chart can mark numbers derived from received rates."""
    a = p.get("approx")
    if a in (None, False, ""):
        return ""
    a = "n" if a is True else str(a)
    if a not in APPROX:
        raise ValueError(f'approx is one of "n" (denominator), "k" (numerator), "kn" (both): {a}')
    return a


def frac_text(k, n, approx=""):
    """Numerator/denominator. A back-calculated side gets ≈."""
    return f'{"≈" if "k" in approx else ""}{num(k)}/{"≈" if "n" in approx else ""}{num(n)}'


def sum_text(res):
    """What a judged window adds up to, beside what chance gives for that total: stats.spc's "together"."""
    k, n, lo, hi = res["together"]
    return T("charts.sg_together", m=num(res["judge_n"]), v=frac_text(k, n) if n else num(k), lo=num(lo), hi=num(hi))


def ratio_span(k, n, d=1, with_n=True, unit="", approx=""):
    """A rate the checker recomputes from its numerator and denominator."""
    if n == 0:
        return T("charts.no_sample")
    tail = f" ({frac_text(k, n, approx)}{esc(us(unit))})" if with_n else ""
    mark = f' data-approx="{approx}"' if approx else ""
    return f'<span class="ratio" data-k="{raw(k)}" data-n="{raw(n)}"{mark}>{pc(100 * k / n, d)}{tail}</span>'


def ref_kind(kind):
    return kind if kind in ("floor", "target", "benchmark") else "benchmark"


def bar_path(x, top, w, base, r=4.0):
    h = base - top
    r = max(0.0, min(r, w / 2, h))
    return (f"M{x:.1f} {base:.1f}V{top + r:.1f}Q{x:.1f} {top:.1f} {x + r:.1f} {top:.1f}"
            f"H{x + w - r:.1f}Q{x + w:.1f} {top:.1f} {x + w:.1f} {top + r:.1f}V{base:.1f}Z")


LABEL_H = 14  # one line of chart text (px), same as .bars-body in the template
CARD_MIN = 276  # narrowest inner width of a metric card (px); .cards in the template never goes below 310px

# Glyph width as a share of the font size, measured on the macOS system font (about 1% wide)
_EM = [(" ", 0.285), ("023456789", 0.61), ("1", 0.5), (",.:;'|!/", 0.30), ("()[]", 0.385), ("~=≈+<>−", 0.635), ("-", 0.475), ("%", 0.93), ("WMmw", 0.9)]
_EM = {ch: w for chars, w in _EM for ch in chars}


def text_width(text, px=12.0, bold=False):
    """Text width estimate (px). Fonts differ by about 10%, so use it only to judge room. Bold widens digits and Latin letters only."""
    em = 0.0
    for ch in str(text):
        if ch in _EM:
            em += _EM[ch] * (1.05 if bold and ch.isdigit() else 1.0)
        elif ch.isascii() or "\u00c0" <= ch <= "\u024f":
            em += (0.68 if ch.isupper() else 0.535) * (1.05 if bold else 1.0)
        elif "\u3000" <= ch <= "\u9fff" or "\uff00" <= ch <= "\uffef":
            em += 1.0
        elif ch in "\u00a0\u202f\u2009\u2060":
            em += 0.2 if ch != "\u2060" else 0.0
        elif ch in "–×":
            em += 0.6
        else:
            em += 0.875
    return em * px


def y_ticks(lo, hi, want=4):
    """Round values for the gridlines of a value axis: three to five of them inside lo..hi, on a step of 1, 2, 2.5 or 5
    times a power of ten. Returns (values, decimals the labels need)."""
    span = hi - lo
    if not span > 0:
        return [], 0
    best = None
    e0 = math.floor(math.log10(span / want))
    for e in (e0 - 1, e0, e0 + 1):
        for m in (1, 2, 2.5, 5):
            step = m * 10.0 ** e
            first, last = math.ceil(lo / step - 1e-9), math.floor(hi / step + 1e-9)
            n = last - first + 1
            score = (0 if 3 <= n <= 5 else 1, abs(n - want), m == 2.5)
            if n >= 2 and (best is None or score < best[0]):
                best = (score, step, first, n)
    if best is None:
        return [], 0
    _, step, first, n = best
    dec = next((k for k in range(5) if abs(step * 10 ** k - round(step * 10 ** k)) < 1e-6), 4)
    return [round((first + j) * step, 10) for j in range(n)], dec


def tip_attr(lines):
    """Hover text as a title attribute, one fact per line: the period first, then the value, then where it sits against its baselines.
    The page tooltip sets the first line in bold; the browser's own tooltip keeps the line breaks."""
    return ' title="' + "&#10;".join(esc(x) for x in lines if x) + '"'


def hit_cols(tips, n, at=None, edges=None):
    """Hover and focus columns over a plot, one per period: the whole column answers, not only the dot (visual.md, "Time charts").
    tips maps a period index to its lines. One column takes the Tab stop (the latest by default) and the arrow keys move along the rest.
    edges gives (left, width) in percent per index when the periods are not equal slots."""
    if not tips:
        return ""
    at = max(tips) if at is None else at
    out = []
    for i in sorted(tips):
        left, w = edges[i] if edges else (100 * i / n, 100 / n)
        out.append(f'<span class="c-hit" tabindex="{0 if i == at else -1}" style="left:{left:.2f}%;width:{w:.2f}%"{tip_attr(tips[i])}></span>')
    return "".join(out)


def y_axis(ticks, top_of, label):
    """Tick labels of a value axis, as HTML beside the plot. Returns (spans, width in px of the widest label)."""
    texts = [label(t, i == len(ticks) - 1) for i, t in enumerate(ticks)]
    spans = "".join(f'<span class="c-yt" style="top:{top_of(t):.1f}px" data-ref="axis">{esc(x)}</span>' for t, x in zip(ticks, texts))
    return spans, (max(text_width(x) for x in texts) + 8 if texts else 0)


def bars(spec):
    """Bars and lines are SVG that stretch sideways only; text is HTML on top, so it stays 12px at any card width."""
    unit = spec.get("unit", "")
    is_pct = unit == "%"
    pts = []
    for p in spec["points"]:
        if "value" not in p:
            if not (is_pct and p.get("k") is not None and p.get("n")):
                raise ValueError(f'point "{p.get("x", "")}" has no value. For a rate give k and n; for an empty period write "value":null')
            p = dict(p, value=100 * p["k"] / p["n"])
        pts.append(p)
    d = spec.get("decimals", 1 if is_pct else 0)
    lines = spec.get("lines", [])
    show = (lambda v: pc(v, d)) if is_pct else (lambda v: l10n.num(v, d))
    show_ref = lambda v: pc(v, 0 if float(v).is_integer() else d) if is_pct else show(v)
    width, top, plot_h = 220, 22, 100
    base = top + plot_h
    has_prev = any(p.get("prev") is not None for p in pts)
    vals = [p["value"] for p in pts if p.get("value") is not None] + [ln["value"] for ln in lines] + [p["prev"] for p in pts if p.get("prev") is not None]
    prevtd = (lambda p: f'<td>{show(p["prev"])}{esc(us(unit))}</td>' if p.get("prev") is not None else "<td>-</td>") if has_prev else (lambda p: "")
    ymax = (max(vals) if vals else 1) * 1.08 or 1
    ypos = lambda v: base - plot_h * v / ymax
    slot = width / len(pts)
    bw = min(20.0, slot * 0.5)
    peak = max((p["value"] for p in pts if p.get("value") is not None), default=None)
    marks, labels, refs, xs, ns, rows, said = [], [], [], [], [], [], []

    # width of one bar on the narrowest card. If the text does not fit, label only the first and last
    ref_texts = [f'{ln["label"]} {show_ref(ln["value"])}' for ln in lines]
    gutter = max(text_width(t) for t in ref_texts) + 6 if ref_texts else 0
    room = (CARD_MIN - gutter) / len(pts)
    piece = lambda t: max(text_width(w) for w in str(t).replace("~", "~ ").split()) if str(t).strip() else 0
    fits = lambda texts, pad=4: all(piece(t) <= room - pad for t in texts)
    val_fits = all(text_width(show(p["value"]), bold=True) <= room - 2 for p in pts if p.get("value") is not None)
    label_all = len(pts) <= 4 and val_fits
    # Bars that do not all carry their number get a value axis instead: a few round gridlines, numbered in a gutter on the left
    ticks, tick_d = ([], 0) if label_all else y_ticks(0, ymax)
    yaxis, ygut = y_axis(ticks, ypos, lambda t, last_: pc(t, tick_d) if is_pct else l10n.num(t, tick_d) + (us(unit) if last_ else ""))
    if ygut:
        room = (CARD_MIN - gutter - ygut) / len(pts)
        val_fits = all(text_width(show(p["value"]), bold=True) <= room - 2 for p in pts if p.get("value") is not None)
    x_all = fits(p["x"] for p in pts)

    marks.extend(f'<line class="c-grid" x1="0" y1="{ypos(t):.1f}" x2="{width}" y2="{ypos(t):.1f}"/>' for t in ticks if t)
    marks.append(f'<line class="c-axis" x1="0" y1="{base}" x2="{width}" y2="{base}"/>')
    ref_w, tips = words("ref_tip"), {}
    prev_name = spec.get("prev_label", T("charts.last_year"))
    ref_ys, placed = [], []
    for ln in sorted(lines, key=lambda l: -l["value"]):
        y = ypos(ln["value"])
        ref_ys.append(y)
        ty = y - LABEL_H / 2
        for py in placed:
            if abs(ty - py) < LABEL_H:
                ty = py + LABEL_H
        placed.append(ty)
        kind = ref_kind(ln.get("kind", ""))
        text = f'{esc(ln["label"])} {show_ref(ln["value"])}'
        marks.append(f'<line class="c-ref {kind}" x1="0" y1="{y:.1f}" x2="{width}" y2="{y:.1f}"/>')
        refs.append(f'<span class="c-reflabel {kind}" data-ref="{kind}" style="top:{ty:.1f}px">{text}</span>')
        said.append(f'{ln["label"]} {show_ref(ln["value"])}')

    def clear(lt):
        """If a reference line crosses the text box (top lt, height LABEL_H), lift the text above it. A line through a number makes it unreadable."""
        for _ in ref_ys:
            hit = [y for y in ref_ys if lt - 2 < y < lt + LABEL_H + 2]
            if not hit:
                break
            lt = min(hit) - 3 - LABEL_H
        return max(0.0, lt)

    for i, p in enumerate(pts):
        cx = slot * (i + 0.5)
        x = cx - bw / 2
        left = 100 * cx / width
        v = p.get("value")
        last = i == len(pts) - 1
        cls = "c-bar" if last else "c-bar muted"
        attrs, ntext, approx = "", "", approx_of(p)
        labeled = v is not None and (label_all or last or i == 0 or (v == peak and val_fits))
        if is_pct and v is not None:
            if "k" in p and "n" in p:
                attrs = f' data-k="{p["k"]}" data-n="{p["n"]}"'
                ntext = f'n{"≈" if "n" in approx else "="}{num(p["n"])}'
            else:
                attrs = ' data-ref="reported"'
                ntext = T("charts.n_unknown")
        if v is None:
            note = esc(p.get("note", T("charts.no_value")))
            marks.append(f'<path class="c-none" d="M{cx - 6:.1f} {base - 4:.1f}H{cx + 6:.1f}"/>')
            labels.append(f'<span class="c-note" style="left:{left:.2f}%;top:{clear(base - 9 - LABEL_H):.1f}px">{note}</span>')
            rows.append(f'<tr><th scope="row">{esc(p["x"])}</th><td>{note}</td>{prevtd(p)}</tr>')
            tips[i] = [str(p["x"]), p.get("note", T("charts.no_value"))]
        else:
            y = ypos(v)
            # The whole column of a period answers the pointer: its value with k/n, last year's value, then each reference line
            tip = show(v) + ("" if is_pct else us(unit)) + (f' ({frac_text(p["k"], p["n"], approx)})' if "k" in p and "n" in p else "")
            if approx:
                tip += ', ' + T('charts.' + APPROX[approx])
            tips[i] = [str(p["x"]), tip]
            if p.get("prev") is not None:
                tips[i].append(f'{prev_name} {show(p["prev"])}{"" if is_pct else us(unit)}')
            tips[i] += [l10n.particles(ref_w["above" if v > ln["value"] else "below" if v < ln["value"] else "at"].format(name=ln["label"], v=show_ref(ln["value"]))) for ln in lines]
            if base - y < 2:
                marks.append(f'<rect class="{cls}" x="{x:.1f}" y="{base - 2:.1f}" width="{bw:.1f}" height="2"/>')
                y = base - 2
            else:
                marks.append(f'<path class="{cls}" d="{bar_path(x, y, bw, base)}"/>')
            if labeled:
                edge = " at-start" if left < 6 else (" at-end" if left > 94 else "")
                labels.append(f'<span class="c-val{"" if last else " muted"}{edge}"{attrs} style="left:{left:.2f}%;top:{clear(y - 3 - LABEL_H):.1f}px">{show(v)}</span>')
            said.append(f'{p["x"]} {show(v)}')
            if is_pct and "k" in p and "n" in p:
                cell = ratio_span(p["k"], p["n"], d, approx=approx)
                if approx:
                    cell += ' ' + T('charts.' + APPROX[approx])
            elif is_pct:
                cell = f'<span data-ref="reported">{show(v)}</span> {T("charts.n_unknown")}'
            else:
                cell = f'{show(v)}{esc(us(unit))}'
            rows.append(f'<tr><th scope="row">{esc(p["x"])}</th><td>{cell}</td>{prevtd(p)}</tr>')
        xs.append(esc(p["x"]).replace("~", "~<wbr>"))
        ns.append(ntext)

    if has_prev:
        pv = [(slot * (i + 0.5), p.get("prev")) for i, p in enumerate(pts)]
        for run in _runs([x for x, _ in pv], [v for _, v in pv]):
            marks.append(f'<polyline class="c-line prev" points="{" ".join(f"{x:.1f},{ypos(v):.1f}" for x, v in run)}"/>')
        for x, v in pv:
            if v is not None:
                labels.append(f'<span class="c-pt prev" style="left:{100 * x / width:.2f}%;top:{ypos(v):.1f}px"></span>')
        rows.insert(0, f'<tr><th scope="col">{T("charts.period")}</th><th scope="col">{esc(spec.get("cur_label", T("charts.this_year")))}</th><th scope="col">{esc(spec.get("prev_label", T("charts.last_year")))}</th></tr>')
    for ln in lines:
        kind = ref_kind(ln.get("kind", ""))
        rows.append(f'<tr><th scope="row">{esc(ln["label"])}</th><td><span data-ref="{kind}">{show_ref(ln["value"])}{"" if is_pct else esc(us(unit))}</span></td>{"<td></td>" if has_prev else ""}</tr>')
    aria = esc(f'{spec.get("label", T("charts.values_by_period"))}: ' + ", ".join(said))
    def cells(cls, texts, show_all):
        """Cells of one row. If they do not all fit, only the first and last get text, aligned to the outer edges."""
        if show_all or len(texts) < 3:
            return "".join(f'<span class="{cls}">{t}</span>' for t in texts)
        ends = {0: " at-start", len(texts) - 1: " at-end"}
        return "".join(f'<span class="{cls}{ends.get(i, "")}">{t.replace("<wbr>", "") if i in ends else ""}</span>' for i, t in enumerate(texts))

    side = f'\n    <div class="bars-refs">{"".join(refs)}</div>' if refs else ""
    key = (f'\n  <p class="line-key"><i class="k-bar"></i>{esc(spec.get("cur_label", T("charts.this_year")))}<i class="k-prev"></i>{esc(spec.get("prev_label", T("charts.last_year")))}</p>'
           if has_prev else "")
    below = cells("c-x", xs, x_all) + (cells("c-n", ns, fits(ns)) if is_pct else "")
    table = "\n      ".join(rows)
    return f'''<figure class="chart bars">
  <div class="bars-body" role="img" aria-label="{aria}"{f' style="--yl:{ygut:.0f}px"' if ygut else ""}>
    <div class="bars-plot" style="height:{base}px">
      <svg class="bars-marks" viewBox="0 0 {width} {base}" preserveAspectRatio="none" aria-hidden="true">{"".join(marks)}</svg>
      {yaxis}{"".join(labels)}{hit_cols(tips, len(pts))}
    </div>{side}
    <div class="bars-x" style="--n:{len(pts)}">{below}</div>
  </div>{key}
  <details class="table-view"><summary>{T("charts.table_view")}</summary>
    <div class="table-wrap"><table>
      {table}
    </table></div>
  </details>
</figure>'''


def spark(spec):
    vals = spec["values"]
    band = spec.get("band")
    if band or len(vals) >= 8:
        from stats import spc
        series = [v for v in vals if v is not None]
        if band == "auto":
            lim = spc(values=series, count=counted(spec, spec.get("unit")))
            band = None if lim["cause"] == "short" else (lim["lower"], lim["upper"])
        return spark_band(series, band).replace('class="sc-trend"', 'class="spark sc-trend"')
    bw, gap, h = 10, 5, 26
    w = len(vals) * bw + (len(vals) - 1) * gap
    top = max([v for v in vals if v is not None] + [spec.get("line") or 0]) or 1
    out = []
    for i, v in enumerate(vals):
        x = i * (bw + gap)
        cls = "c-bar" if i == len(vals) - 1 else "c-bar muted"
        if v is None:
            out.append(f'<path class="c-none" d="M{x + 1} {h - 1}H{x + bw - 1}"/>')
            continue
        bh = max(2.0, (h - 2) * v / top)
        out.append(f'<path class="{cls}" d="{bar_path(x, h - bh, bw, h, 3)}"/>')
    if spec.get("line"):
        y = h - (h - 2) * spec["line"] / top
        out.append(f'<line class="c-sparkline" x1="0" y1="{y:.1f}" x2="{w}" y2="{y:.1f}"/>')
    return f'<svg class="spark" viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true">{"".join(out)}</svg>'


def hbar(share, cls="c-bar", tip=""):
    width = max(0.0, min(100.0, share))
    title = f"<title>{esc(tip)}</title>" if tip else ""
    return (f'<svg class="hbar {cls}" style="width:{width:.2f}%" viewBox="0 0 10 10" preserveAspectRatio="none" aria-hidden="true">'
            f'<rect width="10" height="10"/>{title}</svg>')


def funnel(spec):
    """Funnel with what each step keeps of the step before it and of the first step. The trapezoid is the default form;
    "form": "bars" or "flow" draws that form instead. "forms": ["bars", "flow"] (or true) adds a view switch over the same steps,
    the trapezoid first, shown without scripts and in print."""
    if spec.get("forms"):
        return _funnel_views(spec)
    form = spec.get("form", "trapezoid")
    if form not in FUNNEL_FORMS:
        raise ValueError(f'"form" is one of {", ".join(FUNNEL_FORMS)}: {form}')
    if form != "bars":
        return (_funnel_trapezoid if form == "trapezoid" else _funnel_flow)(spec)
    steps = spec["steps"]
    top = steps[0]["value"]
    rows, prev = [], None
    worst, lost = worst_step(steps)
    for i, s in enumerate(steps):
        unit = s.get("unit", spec.get("unit", ""))
        v = s["value"]
        detached = s.get("detached")
        denom = s.get("of", prev["value"] if prev else None)
        if detached:
            ghost = 100 * s.get("of", 0) / top if top else 0
            fill = 100 * v / s["of"] if s.get("of") else 0
            bar = (f'<div class="hbar-ghost" style="width:{max(ghost, 1.5):.2f}%">'
                   + hbar(fill, "c-bar", f"{num(v)}/{num(s.get('of', 0))}") + "</div>")
        else:
            bar = hbar(100 * v / top if top else 0, "c-bar", f'{s["name"]} {num(v)}{us(unit)}')
        if i == 0:
            step_cell, top_cell = f'<span class="dim">{T("charts.start")}</span>', f'<span class="dim">{T("charts.base")}</span>'
        else:
            step_cell = (f'<span title="{esc(T("charts.funnel_tip", v=num(v), prev=num(denom), lost=num(max(denom - v, 0))))}">'
                         + ratio_span(v, denom, 1, True, "") + '</span>') if denom else ratio_span(v, denom, 1, True, "")
            top_cell = f'<span class="dim">{T("charts.other_cohort")}</span>' if detached else ratio_span(v, top, 1, True, "")
        # A step counted in another unit than the one before it (devices, then people) is not a clean conversion rate: say so on the row
        before_unit = prev.get("unit", spec.get("unit", "")) if prev else ""
        unit_change = bool(prev) and not detached and unit.strip() and before_unit.strip() and unit.strip() != before_unit.strip()
        notes = [t for t in (s.get("note"), T("charts.worst_step", n=num(lost or 0)) if i == worst else "",
                             T("charts.unit_change", a=before_unit.strip(), b=unit.strip()) if unit_change else "",
                             T("charts.step_open") if s.get("open") else "") if t]
        note = f'<span class="row-note">{esc(", ".join(notes))}</span>' if notes else ""
        count = f'{num(v)}{esc(us(unit))}' + (f' <span class="dim">/ {num(s["of"])}{esc(us(unit))}</span>' if detached else "")
        wide = " only-wide" if i == 0 else ""
        cls = " ".join(c for c in ("detached" if detached else "", "worst" if i == worst else "", "unit-change" if unit_change else "") if c)
        rows.append(f'''<tr{f' class="{cls}"' if cls else ""}{' data-unit-change="1"' if unit_change else ""}>
        <th scope="row">{esc(s["name"])}{note}</th>
        <td class="num">{count}</td>
        <td class="barcell">{bar}</td>
        <td class="num{wide}" data-label="{T("charts.vs_prev_step")}">{step_cell}</td>
        <td class="num{wide}" data-label="{T("charts.vs_first_step")}">{top_cell}</td>
      </tr>''')
        if not detached:
            prev = s
    body = "\n      ".join(rows)
    return _claim(f'''<figure class="chart funnel">
  <table class="rows" aria-label="{esc(spec.get("label", T("charts.funnel")))}">
    <thead><tr><th scope="col">{T("charts.step")}</th><th scope="col" class="num">{T("charts.count")}</th><th scope="col">{T("charts.size")}</th><th scope="col" class="num">{T("charts.vs_prev_step")}</th><th scope="col" class="num">{T("charts.vs_first_step")}</th></tr></thead>
    <tbody>
      {body}
    </tbody>
  </table>
</figure>''', _funnel_claim(spec))


def point_tip(q, shown, d):
    """Hover lines of one point: the period, the value with numerator/denominator, and the interval."""
    out = [str(q["x"]), shown + (f' ({frac_text(q["k"], q["n"], approx_of(q))})' if q.get("k") is not None and q.get("n") else "")]
    if q.get("lo") is not None:
        out.append(f'{l10n.ci_label()} {rng(q["lo"], q["hi"], "%", d)}')
    return out


PCT_TEXT = re.compile(r"[+\-\u2212]?\d+(?:[.,]\d+)?\s?(?:%p|%|pp\b)")


def mark_pct(kind, text):
    """Escaped text with each % marked as a setting or a computed result. A result typed here is one that review.py trace looks up (data-m)."""
    typed = ' data-m="ref"' if kind == "calc" else ""
    return PCT_TEXT.sub(lambda m: f'<span{typed} data-ref="{kind}">{m.group(0)}</span>', esc(text))


def decision_rule(spec):
    """The experiment's decision rule, written before the data, and the recommendation that follows from it
    (Spotify: success superior, guardrails non-inferior, no deterioration, quality checks pass; Booking.com, ExP).
    The figure carries data-derived so the checker can hold the verdict to the rule."""
    C = l10n.load()["charts"]
    D = l10n.load(l10n.DEFAULT)["charts"]
    w = lambda k: C.get(k) or D[k]
    kinds, res = w("dr_kinds"), w("dr_result")
    checks = spec["checks"]
    for c in checks:
        if c.get("kind") not in kinds:
            raise ValueError(f'each check needs "kind": one of {", ".join(kinds)}')
    state = lambda kind: [c.get("pass") for c in checks if c["kind"] == kind]
    if False in state("quality"):
        derived, key = "hold", "invalid"
    elif False in state("deterioration"):
        derived, key = "bad", "stop"
    elif spec.get("running_until"):
        derived, key = "hold", "running_failed" if False in state("guardrail") else "running"
    elif state("success") and all(x is True for x in state("success") + state("guardrail")):
        derived, key = "good", "ship"
    else:
        derived, key = "hold", "wait"
    late = not spec.get("set_on")
    if derived == "good" and late:
        derived, key = "warn", "ship_late"
    rows = []
    for c in checks:
        v = c.get("pass")
        word = res["pass"] if v is True else res["fail"] if v is False else res["unknown"]
        mark = "pass" if v is True else "fail" if v is False else "unknown"
        rows.append(f'<tr><th scope="row">{esc(kinds[c["kind"]])}</th><td>{mark_pct("param", c["name"])}</td>'
                    f'<td><span class="dr-res" data-res="{mark}">{esc(word)}</span></td><td>{mark_pct("calc", c.get("detail", ""))}</td></tr>')
    facts = [(w("dr_metric"), esc(spec.get("label") or spec.get("metric", "-"))), (w("dr_direction"), esc(w("dr_dirs").get(spec.get("direction"), spec.get("direction", "-")))),
             (w("dr_boundary"), f'<span data-ref="param">{esc(spec["boundary"])}</span>' if spec.get("boundary") else "-"),
             (w("dr_alpha"), f'<span data-ref="param">{esc(str(spec["alpha"] if spec.get("alpha") else 0.05))}</span>' + ("" if spec.get("alpha") else esc(T("charts.assumed")))),
             (w("dr_planned"), esc(str(spec.get("planned_n", "-")))),
             (w("dr_set"), esc(f'{spec["set_on"]} {spec.get("set_by", "")}'.strip()) if not late else f'<b>{esc(w("dr_late"))}</b>')]
    dl = "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in facts if b != "-")
    head = "".join(f'<th scope="col">{esc(x)}</th>' for x in w("dr_cols"))
    return f'''<figure class="chart decision-rule" data-derived="{derived}">
  <dl class="facts dr-facts">{dl}</dl>
  <div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>
  <p class="dr-out" data-status="{derived}">{esc(w("dr_outcome")[key].replace("{end}", str(spec.get("running_until", ""))))}</p>
</figure>'''


def worst_step(steps):
    """Index of the attached step that loses the most people from the step before it, by absolute decrease
    (Amplitude: "the absolute decrease, and not the percentage decrease"), and that loss."""
    best, at, prev = None, None, None
    for i, s in enumerate(steps):
        if s.get("detached"):
            continue
        if prev and prev["value"]:
            lost = prev["value"] - s["value"]
            if best is None or lost > best:
                best, at = lost, i
        prev = s
    return at, best


def stage_mix(spec):
    """Share of each segment at every funnel step. A segment whose band widens down the steps keeps more of its people."""
    parts = spec["parts"]
    if len(parts) > 5:
        raise SystemExit(T("charts.too_many_parts"))
    if any(len(p["values"]) != len(spec["steps"]) for p in parts):
        raise ValueError("each part needs one value per step")
    named = [(s["name"], s.get("unit", spec.get("unit", ""))) if isinstance(s, dict) else (str(s), spec.get("unit", "")) for s in spec["steps"]]
    steps = [n for n, _ in named]
    totals = [sum(p["values"][j] for p in parts) for j in range(len(steps))]
    rows = []
    for j, (name, unit) in enumerate(named):
        segs = []
        for i, p in enumerate(parts, 1):
            v = p["values"][j]
            tip = f'{p["name"]} {num(v)}{us(unit)}'
            segs.append(f'<svg class="seg s{i}" style="flex:{max(v, 0):g} 1 0" viewBox="0 0 10 10" preserveAspectRatio="none" aria-hidden="true">'
                        f'<rect width="10" height="10"/><title>{esc(tip)}</title></svg>')
        rows.append(f'<tr><th scope="row">{esc(name)}<span class="row-note">{num(totals[j])}{esc(us(unit))}</span></th>'
                    f'<td class="plot"><div class="stack">{"".join(segs)}</div></td></tr>')
    first, last = steps[0], steps[-1]
    body = "\n      ".join(rows)
    big = max(parts, key=lambda p: p["values"][0])
    claim = (T("charts.cl_mix", name=esc(big["name"]), first=esc(first), s1=ratio_span(big["values"][0], totals[0], 1, True, ""),
               last=esc(last), s2=ratio_span(big["values"][-1], totals[-1], 1, True, "")) if totals[0] and totals[-1] else "")
    legend = []
    for i, p in enumerate(parts, 1):
        a, b = p["values"][0], p["values"][-1]
        legend.append(f'<li><span class="sw s{i}"></span><span class="lg-name">{esc(p["name"])}</span> '
                      f'{esc(first)} {ratio_span(a, totals[0], 1, True, "")}, {esc(last)} {ratio_span(b, totals[-1], 1, True, "")}</li>')
    return _claim(f'''<figure class="chart stagemix">
  <table class="rows" aria-label="{esc(spec.get("label", T("charts.stage_mix")))}">
    <tbody>
      {body}
    </tbody>
  </table>
  <ul class="legend">
    {"".join(legend)}
  </ul>
  <p class="note">{esc(T("charts.stage_mix_read"))}{(" " + esc(T("charts.attribution", rule=spec["attribution"]))) if spec.get("attribution") else ""}</p>
</figure>''', claim)


def nice_step(span):
    raw = span / 4
    mag = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            return m * mag
    return 10 * mag


PLOT_MIN = 230  # narrowest plot width of the interval chart (px): a 320px screen minus card and row padding


def scale_rows(marks):
    """Puts reference-line labels in rows. Labels that overlap on the narrowest plot drop to the next row."""
    placed, out = [], []
    for p, text, kind in sorted(marks, key=lambda m: m[0]):
        edge = " at-start" if p < 4 else " at-end" if p > 96 else ""
        w = text_width(text) + 8
        x = PLOT_MIN * p / 100
        lo, hi = (x, x + w) if edge == " at-start" else (x - w, x) if edge else (x - w / 2, x + w / 2)
        row = 0
        while any(r == row and lo < h and l < hi for r, l, h in placed):
            row += 1
        placed.append((row, lo, hi))
        top = f";top:{row * 18}px" if row else ""
        out.append(f'<span class="iv-mark{edge}" style="left:{p:.2f}%{top}" data-ref="{kind}">{esc(text)}</span>')
    n = 1 + max([r for r, _, _ in placed] + [0])
    return "".join(out), (f' style="height:{n * 18}px"' if n > 1 else "")


def interval(spec):
    rows = spec["rows"]
    if spec.get("compare") and spec.get("sort", True):
        # Segments have no natural order, so they are ranked by value (Cleveland dot plot); "sort": false keeps the given order
        rows = sorted(rows, key=lambda r: -(r["k"] / r["n"] if r.get("n") else 0))
    lines = spec.get("lines", [])
    d = spec.get("decimals", 1)
    calc = []
    for r in rows:
        lo, hi = wilson(r["k"], r["n"])
        calc.append((100 * r["k"] / r["n"], 100 * lo, 100 * hi))
    mn = spec.get("min", 0)
    hi_all = max([c[2] for c in calc] + [ln["value"] for ln in lines])
    step = nice_step(spec.get("max", hi_all * 1.1) - mn)
    mx = spec.get("max", math.ceil(hi_all * 1.05 / step) * step)
    pos = lambda v: 100 * (min(max(v, mn), mx) - mn) / (mx - mn)
    refs = "".join(f'<line class="c-ref {ref_kind(ln.get("kind", ""))}" x1="{pos(ln["value"]):.2f}" y1="0" x2="{pos(ln["value"]):.2f}" y2="24"/>' for ln in lines)

    def at(v):
        p = pos(v)
        edge = " at-start" if p < 4 else " at-end" if p > 96 else ""
        return p, edge

    labels, tall = scale_rows([(pos(ln["value"]), f'{ln["label"]} {pc(ln["value"], 0 if float(ln["value"]).is_integer() else 1)}', ref_kind(ln.get("kind", ""))) for ln in lines])
    ticks, t = [], mn
    while t <= mx + 1e-9:
        p, edge = at(t)
        ticks.append(f'<span class="iv-mark{edge}" style="left:{p:.2f}%" data-ref="axis">{pc(t, 0 if float(step).is_integer() else 1)}</span>')
        t += step
    out = [f'''<tr class="iv-head" aria-hidden="true"><td></td><td class="plot"><div class="iv-scale"{tall}>{labels}</div></td><td></td></tr>''']
    tags, cmp_note = compare_rows(spec, rows)
    second = spec.get("second")
    for i, (r, (p, lo, hi)) in enumerate(zip(rows, calc)):
        unit = r.get("unit", spec.get("unit", ""))
        zero = r["k"] == 0
        desc = f'{r["name"]}: {pc(p, d)}, {l10n.ci_label()} {rng(lo, hi, "%", d)}' + (', ' + T('charts.' + APPROX[approx_of(r)]) if approx_of(r) else "")
        svg = (f'<svg class="iv" viewBox="0 0 100 24" preserveAspectRatio="none" role="img" aria-label="{esc(desc)}">{refs}'
               f'<line class="c-whisker" x1="{pos(lo):.2f}" y1="12" x2="{pos(hi):.2f}" y2="12"/>'
               f'<line class="c-cap" x1="{pos(lo):.2f}" y1="7" x2="{pos(lo):.2f}" y2="17"/>'
               f'<line class="c-cap" x1="{pos(hi):.2f}" y1="7" x2="{pos(hi):.2f}" y2="17"/>'
               + (f'<path class="c-dot2" d="M{pos(100 * r["k2"] / r["n"]):.2f} 12h0.01"/><path class="c-dot2-in" d="M{pos(100 * r["k2"] / r["n"]):.2f} 12h0.01"/>'
                  if second and r.get("k2") is not None else "")
               + f'<path class="c-ring" d="M{pos(p):.2f} 12h0.01"/><path class="c-dot" d="M{pos(p):.2f} 12h0.01"/></svg>')
        ci = f'{l10n.ci_label()} {rng(lo, hi, "%", d)}'
        if zero:
            ci += ", " + T("charts.rule3_upper", v=pc(300 / r["n"], d))
        approx = approx_of(r)
        notes = [t for t in (r.get("note"), APPROX.get(approx)) if t]
        note = f'<span class="row-note">{esc(", ".join(notes))}</span>' if notes else ""
        mark = f' data-approx="{approx}"' if approx else ""
        two = (f'<span class="ci iv-two">{esc(second)} {ratio_span(r["k2"], r["n"], d, True, "")}</span>'
               if second and r.get("k2") is not None else "")
        out.append(f'''<tr>
        <th scope="row">{esc(r["name"])}{note}</th>
        <td class="plot" title="{esc(desc)}">{svg}</td>
        <td class="num"><span class="ratio" data-k="{r["k"]}" data-n="{r["n"]}"{mark}><b>{pc(p, d)}</b> ({frac_text(r["k"], r["n"], approx)}{esc(us(unit))})<span class="ci">{ci}</span></span>{two}{tags[i]}</td>
      </tr>''')
    out.append(f'''<tr class="iv-axis" aria-hidden="true"><td></td><td class="plot"><div class="iv-scale">{"".join(ticks)}</div></td><td></td></tr>''')
    body = "\n      ".join(out)
    key = (f'<p class="iv-key"><span><i class="k-dot"></i>{esc(spec.get("first", spec.get("label", "")))}</span>'
           f'<span><i class="k-dot2"></i>{esc(second)}</span></p>\n  ') if second else ""
    return f'''<figure class="chart interval">
  {key}<table class="rows" aria-label="{esc(spec.get("label", T("charts.ratio_ci")))}">
    <tbody>
      {body}
    </tbody>
  </table>{cmp_note}
</figure>'''


CMP_MIN_N = 100  # rows below this many in the denominator get no comparison word, as in the dashboard that taught it
CMP_SHARE = .5   # one row holding half the numerator is a concentration risk
CMP_MIN_K = 25   # events on each side before a difference is called (Optimizely)


def compare_rows(spec, rows):
    """Compare each row with a reference: the rest of the rows ("rest") or a fixed {"k","n","label"}.
    A row's own count stays out of its reference, so a big segment is not compared with itself.
    The correction family is the rows of this chart: Bonferroni by default (a decision), Benjamini-Hochberg with
    "correction":"bh" (exploration). A row needs min_n in the denominator and min_k events on both sides (Optimizely).
    "post_hoc": true marks segments picked after seeing the data as hypotheses (Spotify).
    Returns (tag html per row, note html)."""
    from stats import ztest
    ref = spec.get("compare")
    if not ref:
        return [""] * len(rows), ""
    min_n, min_k = spec.get("min_n", CMP_MIN_N), spec.get("min_k", CMP_MIN_K)
    method = spec.get("correction", "bonferroni")
    if method not in ("bonferroni", "bh"):
        raise ValueError('"correction" is bonferroni or bh')
    K, N = sum(r["k"] for r in rows), sum(r["n"] for r in rows)
    refs = [(K - r["k"], N - r["n"]) if ref == "rest" else (ref["k"], ref["n"]) for r in rows]
    ok = [r["n"] >= min_n and n0 > 0 and min(r["k"], k0) >= min_k for r, (k0, n0) in zip(rows, refs)]
    m = max(1, sum(ok))
    level = 1 - .05 / m if method == "bonferroni" else .95
    passed = set()
    if method == "bh":
        ps = sorted((ztest(k0, n0, r["k"], r["n"])[1], i) for i, (r, (k0, n0), good) in enumerate(zip(rows, refs, ok)) if good)
        cut = max([j for j, (pv, _) in enumerate(ps, 1) if pv <= .05 * j / m] or [0])
        passed = {i for _, i in ps[:cut]}
    words, tags = (l10n.load()["charts"].get("cmp") or l10n.load(l10n.DEFAULT)["charts"]["cmp"]), []
    for i, (r, (k0, n0), good) in enumerate(zip(rows, refs, ok)):
        if not good:
            kind = "small"
        else:
            lo, hi = newcombe(k0, n0, r["k"], r["n"], level)
            sure = (lo > 0 or hi < 0) if method == "bonferroni" else i in passed
            kind = ("up" if r["k"] / r["n"] > k0 / n0 else "down") if sure else "unclear"
        tip = (T("charts.cmp_tip_small", n=num(r["n"]), m=num(min_n), k=num(min(r["k"], k0)), mk=num(min_k)) if kind == "small" else
               T("charts.cmp_tip", ref=f'{num(k0)}/{num(n0)} ({pc(100 * k0 / n0)})', ci=rng(100 * lo, 100 * hi, "%p"), lv=pc(100 * level)))
        tags.append(f'<span class="iv-cmp" data-cmp="{kind}" title="{esc(tip)}">{esc(words[kind])}</span>')
    what = words["rest"] if ref == "rest" else ref.get("label", "")
    note = T("charts.cmp_note_" + method, what=what, n=min_n, k=min_k, m=m)
    top = max(rows, key=lambda r: r["k"])
    if ref == "rest" and K and top["k"] / K >= CMP_SHARE:
        note += " " + T("charts.cmp_share", name=top["name"], share=ratio_span(top["k"], K, 1, True, ""))
    if spec.get("post_hoc"):
        note += " " + T("charts.cmp_post_hoc")
    return tags, f'\n  <p class="note iv-cmp-note">{note}</p>'


def detectable(k1, n1, k2, n2):
    """Smallest difference (in points) this pair of samples could detect. Unequal arms count as their harmonic mean. The upward one is the larger, so it holds both ways."""
    from stats import mde_two
    p1 = min(max(k1 / n1, 0.5 / n1), 1 - 0.5 / n1)
    return 100 * mde_two(p1, 2 / (1 / n1 + 1 / n2), 1 if p1 <= .5 else -1)


def power_note(k1, n1, k2, n2, lo, hi, d=1):
    """What a difference chart row adds so 'no difference' is not read as 'no effect' (Dirty Dozen):
    with the interval containing 0, the smallest difference this sample could detect (80% power, 5% two-sided);
    with a borderline p between 0.01 and 0.05, a re-run (ExP: "When in doubt, we re-run")."""
    from stats import ztest
    if lo <= 0 <= hi:
        m = detectable(k1, n1, k2, n2)
        return (f', {T("charts.mde_note", v=f"<span data-ref=" + chr(34) + "calc" + chr(34) + ">" + pp(m, d).replace("+", "±") + "</span>")}',
                f', {T("charts.mde_note", v=pp(m, d).replace("+", "±"))}')
    pv = ztest(k1, n1, k2, n2)[1]
    if .01 < pv < .05:
        t = T("charts.borderline", p=f"{pv:.3f}")
        return f', {esc(t)}', f', {t}'
    return "", ""


def delta(spec):
    rows = spec["rows"]
    d = spec.get("decimals", 1)
    calc = []
    for r in rows:
        (k1, n1), (k2, n2) = r["a"], r["b"]
        lo, hi = newcombe(k1, n1, k2, n2)
        calc.append((100 * k1 / n1, 100 * k2 / n2, 100 * lo, 100 * hi))
    lines = spec.get("lines", [])
    edge_v = [abs(float(x["value"])) for x in lines] + [abs(float(r[k])) for r in rows for k in ("limit", "goal") if r.get(k)]
    reach = max([max(abs(c[2]), abs(c[3])) for c in calc] + edge_v)
    step = nice_step(2 * spec.get("max", reach * 1.1)) if reach or spec.get("max") else 1
    bound = spec.get("max", math.ceil(reach * 1.05 / step) * step) or step
    pos = lambda v: 100 * (min(max(v, -bound), bound) + bound) / (2 * bound)
    td = 0 if float(step).is_integer() else 1

    def mark(v, text, kind):
        p = pos(v)
        edge = " at-start" if p < 4 else " at-end" if p > 96 else ""
        return f'<span class="iv-mark{edge}" style="left:{p:.2f}%" data-ref="{kind}">{text}</span>'

    ticks, t = [], -bound
    while t <= bound + 1e-9:
        ticks.append(mark(t, "0" if abs(t) < 1e-9 else pp(t, td), "axis"))
        t += step
    zero = f'<line class="c-ref target" x1="{pos(0):.2f}" y1="0" x2="{pos(0):.2f}" y2="24"/>'
    heads = [(pos(0), T("charts.no_diff"), "axis")]
    for x in lines:
        v = abs(float(x["value"]))
        name = x.get("label", T("charts.practical")) + (T("charts.assumed") if x.get("assumed") else "")
        for s in (1, -1):
            zero += f'<line class="c-ref floor" x1="{pos(s * v):.2f}" y1="0" x2="{pos(s * v):.2f}" y2="24"/>'
        heads.append((pos(v), f"{name} {pp(v, d)}".replace("+", "±"), "param"))
    heads, tall = scale_rows(heads)
    mde = abs(float(lines[0]["value"])) if lines else None
    out = [f'''<tr class="iv-head" aria-hidden="true"><td></td><td class="plot"><div class="iv-scale"{tall}>{heads}</div></td><td></td></tr>''']
    # The same sentence on every undecided row is noise: the rows keep their numbers and one note under the chart says it once
    unclear = [detectable(*r["a"], *r["b"]) for r, c in zip(rows, calc) if c[2] <= 0 <= c[3]]
    once = len(unclear) > 1
    short = len(unclear) > 3
    many = len(rows) > 5  # days or segments: the pattern is the message, so a row says where its interval lies and nothing about re-runs
    for r, (pa, pb, lo, hi) in zip(rows, calc):
        diff = pb - pa
        plain = where = T("charts.all_above") if lo > 0 else T("charts.all_below") if hi < 0 else T("charts.includes_zero")
        own = zero
        if r.get("limit") or r.get("goal"):  # each metric against its own line: a guardrail its limit, the goal metric the smallest difference worth it
            m = float(r.get("limit") or r["goal"])
            own = f'<line class="c-ref target" x1="{pos(0):.2f}" y1="0" x2="{pos(0):.2f}" y2="24"/><line class="c-ref floor" x1="{pos(m):.2f}" y1="0" x2="{pos(m):.2f}" y2="24"/>'
            a, b = (lo, hi) if m > 0 else (-hi, -lo)
            where += ((T("charts.limit_over") if a > abs(m) else T("charts.limit_inside") if b <= abs(m) else T("charts.limit_spans")) if r.get("limit") else
                      (T("charts.beyond_practical") if a > abs(m) else T("charts.within_practical") if b < abs(m) else T("charts.goal_spans")))
        elif mde is not None:
            where += (T("charts.beyond_practical") if lo > mde or hi < -mde else
                      T("charts.within_practical") if -mde < lo and hi < mde else T("charts.practical_unknown"))
        (k1, n1), (k2, n2) = r["a"], r["b"]
        extra, extra_t = power_note(k1, n1, k2, n2, lo, hi, d)
        if many or (once or r.get("goal")) and lo <= 0 <= hi:  # beside its goal the interval already says what the sample can tell; the tooltip keeps the MDE
            extra = ""
        shown = plain if not (r.get("limit") or r.get("goal")) and (many or short and lo <= 0 <= hi) else where
        desc = f'{r["name"]}: {T("charts.diff")} {pp(diff, d)}, {l10n.ci_label()} {rng(lo, hi, "%p", d, True)}, {where}{extra_t}'
        svg = (f'<svg class="iv" viewBox="0 0 100 24" preserveAspectRatio="none" role="img" aria-label="{esc(desc)}">{own}'
               f'<line class="c-whisker" x1="{pos(lo):.2f}" y1="12" x2="{pos(hi):.2f}" y2="12"/>'
               f'<line class="c-cap" x1="{pos(lo):.2f}" y1="7" x2="{pos(lo):.2f}" y2="17"/>'
               f'<line class="c-cap" x1="{pos(hi):.2f}" y1="7" x2="{pos(hi):.2f}" y2="17"/>'
               f'<path class="c-ring" d="M{pos(diff):.2f} 12h0.01"/><path class="c-dot" d="M{pos(diff):.2f} 12h0.01"/></svg>')
        note = f'<span class="row-note">{esc(r["note"])}</span>' if r.get("note") else ""
        if spec.get("sides"):  # both levels beside their difference, so no second table is needed
            sa, sb = spec["sides"]
            note += (f'<span class="row-note sides">{esc(sa)} {ratio_span(k1, n1, d, True, r.get("unit", spec.get("unit", "")))}</span>'
                     f'<span class="row-note sides">{esc(sb)} {ratio_span(k2, n2, d, True, r.get("unit", spec.get("unit", "")))}</span>')
        for k, word in (("limit", "limit_name"), ("goal", "goal_name")):
            if r.get(k):
                note += f'<span class="row-note">{esc(T("charts." + word))} <span data-ref="param">{pp(float(r[k]), d)}</span></span>'
        out.append(f'''<tr{' class="iv-unclear"' if lo <= 0 <= hi else ""}>
        <th scope="row">{esc(r["name"])}{note}</th>
        <td class="plot" title="{esc(desc)}">{svg}</td>
        <td class="num"><span class="delta" data-from="{pa:.6g}" data-to="{pb:.6g}"><b>{pp(diff, d)}</b></span><span class="ci"><span data-ref="ci">{l10n.ci_label()} {rng(lo, hi, "%p", d, True)}</span>, {shown}{extra}</span></td>
      </tr>''')
    out.append(f'''<tr class="iv-axis" aria-hidden="true"><td></td><td class="plot"><div class="iv-scale">{"".join(ticks)}</div></td><td></td></tr>''')
    body = "\n      ".join(out)
    over = " over-time" if spec.get("design") == "periods" else ""
    note = ""
    if once:
        at = lambda v: f'<span data-ref="calc">{pp(v, d).replace("+", "±")}</span>'
        note = f'\n  <figcaption class="note">{T("charts.mde_once", n=num(len(unclear)), lo=at(min(unclear)), hi=at(max(unclear)))}</figcaption>'
    return f'''<figure class="chart interval diffs{over}">
  <table class="rows" aria-label="{esc(spec.get("label", T("charts.diff_ci")))}">
    <tbody>
      {body}
    </tbody>
  </table>{note}
</figure>'''


def stack(spec):
    parts = spec["parts"]
    if len(parts) > 5:
        raise SystemExit(T("charts.too_many_parts"))
    unit = spec.get("unit", "")
    total = spec.get("total", sum(p["value"] for p in parts))
    segs, legend = [], []
    for i, p in enumerate(parts, 1):
        v = p["value"]
        share = 100 * v / total if total else 0
        tip = f'{p["name"]} {num(v)}{unit} ({pc(share)})'
        segs.append(f'<svg class="seg s{i}" style="flex:{max(v, 0):g} 1 0" viewBox="0 0 10 10" preserveAspectRatio="none" aria-hidden="true">'
                    f'<rect width="10" height="10"/><title>{esc(tip)}</title></svg>')
        legend.append(f'<li><span class="sw s{i}"></span><span class="lg-name">{esc(p["name"])}</span> '
                      f'<b>{num(v)}{esc(us(unit))}</b> {ratio_span(v, total, 1, True, "")}</li>')
    return f'''<figure class="chart stackchart">
  <div class="stack" role="img" aria-label="{esc(spec.get("label", T("charts.parts")))}">{"".join(segs)}</div>
  <ul class="legend">
    {"".join(legend)}
  </ul>
</figure>'''


def periods(spec):
    """Time-grain tabs with one pre-drawn panel per grain. periods.py computes; the small script in the template switches tabs."""
    import datetime as dt
    import periods as P
    from fill import expand
    unit = spec.get("unit", "")
    is_pct = unit == "%"
    scale = float(spec.get("scale", 1))
    sunit = spec.get("scale_unit", unit)
    dec = spec.get("decimals", 2)
    data = []
    for p in spec["points"]:
        d, _ = P.parse_date(p["d"])
        data.append((d, (p["k"], p["n"]) if is_pct else p["v"]))
    data.sort(key=lambda x: x[0])
    grain = spec.get("grain") or P.grain_of([d for d, _ in data])
    span = (P.end_of(data[-1][0], grain) - data[0][0]).days + 1
    units = P.available(grain, span)
    default = spec.get("default", units[min(1, len(units) - 1)])
    if default not in units:
        raise ValueError(f'default "{default}" cannot be built from this data. Possible grains: {", ".join(units)}')
    uid = "p-" + ("".join(ch for ch in spec.get("id", "") if ch.isalnum() or ch == "-") or str(__import__("zlib").crc32(spec.get("label", "").encode()) % 10 ** 6))
    # a report-wide event block (fill.py) gives each event its number "no", shared by every chart
    events = {P.parse_date(e["d"])[0]: (e.get("no"), e["label"]) for e in spec.get("events", [])}
    def won(v):
        """Money in the report language's short form (KRW, or 원 in older specs)."""
        return l10n.money(v, unit)
    gap = "" if l10n.lang() in ("ko", "ja", "zh") or not sunit or sunit.startswith("%") else "\u00a0"
    fmt = (lambda v: f'<span data-ref="calc">{pc(100 * v, dec)}</span>') if is_pct else (won if unit in ("원", "KRW") else (lambda v: f"{l10n.num(v / scale, 0)}{gap}{sunit}"))

    def show(x):
        """One period's value. A rate carries the numerator and denominator the checker recomputes."""
        return ratio_span(round(x["k"]), round(x["n"]), dec) if is_pct else fmt(x["value"])

    def frac(x):
        return f'{x["k"]:.0f}/{x["n"]:.0f}'

    def d_macro(x0, x1):
        if is_pct:
            return expand("d", f"{frac(x0)}>{frac(x1)} %p {dec}", None) + "(" + expand("dci", f"{frac(x0)}>{frac(x1)} {dec}", None) + ")"
        return expand("d", f"{x0['value']:.0f}>{x1['value']:.0f} %", None)

    def window_item(s, e):
        w = P.window(data, s, e)
        if not w:
            return None, 0
        v = w[0]
        return ({"k": v[0], "n": v[1], "value": v[0] / v[1]} if is_pct else {"value": v}), w[1]

    tabs, panels = [], []
    for u in P.UNITS:
        on = u in units
        sel = u == default
        why = "" if on else f' title="{esc(T("charts.cannot", grain=T("periods.names." + grain)))}"'
        tabs.append(f'<button class="period-tab" type="button" role="tab" id="{uid}-t-{u}" data-unit="{u}" aria-controls="{uid}-{u}" '
                    f'aria-selected="{"true" if sel else "false"}" tabindex="{0 if sel else -1}"{"" if on else " disabled"}{why}>{T("periods.tab." + u)}</button>')
        if not on:
            continue
        s = P.resample(data, u, grain)
        done = [x for x in s if not x["partial"]]
        part = [x for x in s if x["partial"]]
        reads = []
        if u == "day":
            tick = None if is_pct or unit in ("원", "KRW") else (lambda t, td: f"{l10n.num(t, td)}{gap}{sunit}")
            body = day_line(data, is_pct, fmt, events, spec.get("label", ""), dec, spec.get("min_n", MIN_N), spec.get("solid_n", SOLID_N), scale=scale, tick=tick)
            vals = [v[0] / v[1] if is_pct else v for _, v in data]
            days_ = [d for d, _ in data]
            idx = P.weekday_index(list(zip(days_, vals)))
            hi_d = max(idx, key=lambda k: idx[k] or 0)
            lo_d = min(idx, key=lambda k: idx[k] if idx[k] is not None else 9)
            wd = l10n.load()["dates"]["weekdays"]
            reads.append(T("charts.weekday_idx", hi=wd[hi_d], hv=l10n.num(idx[hi_d], 2), lo=wd[lo_d], lv=l10n.num(idx[lo_d], 2)))
            out = P.outliers(list(zip(days_, vals)))
            if out:
                top = sorted(out, key=lambda o: -abs(o[3]))[:3]
                reads.append(T("charts.outliers", n=len(out), list=", ".join(
                    T("charts.paren", a=f"{l10n.month_day(o[0])} {fmt(o[1])}", b=T("charts.expected", v=fmt(o[2])) + (", " + events[o[0]][1] if o[0] in events else "")) for o in top)))
        else:
            pts = []
            keep = 26  # keeps each bar at least 5px wide on a narrow screen
            if len(done) > keep:
                reads.append(T("charts.keep_recent", what=T("charts.what_chart") if is_pct else T("charts.what_bars"), n=keep,
                               unit=T("charts.unit_weeks") if u == "week" else T("charts.unit_cells"), total=len(done)))
            for x in done[-keep:]:
                pt = {"x": x["short"]}
                ly = P.same_period_last_year(s, x) if u in ("month", "quarter") else None
                ly = ly if ly and not ly["partial"] else None
                if is_pct:
                    pt.update(k=round(x["k"]), n=round(x["n"]))
                    if ly:
                        pt.update(prev_k=round(ly["k"]), prev_n=round(ly["n"]))
                else:
                    pt["value"] = round(x["value"] / scale)
                    if ly:
                        pt["prev"] = round(ly["value"] / scale)
                pts.append(pt)
            if pts and not is_pct and sunit:
                reads.append(T("charts.bar_unit", u=esc(sunit)))
            if any("prev" in p or "prev_k" in p for p in pts):
                reads.append(T("charts.prev_dots"))
            name = T("charts.grain_name", label=spec.get("label", ""), unit=T("periods.names." + u))
            if pts and is_pct:
                # rates use points, a line and an interval band instead of bars from zero (U53, U57, U58)
                body = line_ci({"label": name, "unit": "%", "points": pts, "decimals": dec})
            elif pts:
                body = bars({"label": name, "unit": sunit, "points": pts, "decimals": 0})
            else:
                body = f'<p class="note">{T("charts.no_complete")}</p>'
        if u == "day" and len(data) >= 14:
            end = data[-1][0]
            cur, _ = window_item(end - dt.timedelta(days=6), end)
            for nm, back in ((T("charts.prev7"), 7), (T("charts.yago7"), 364)):
                old, cnt = window_item(end - dt.timedelta(days=6 + back), end - dt.timedelta(days=back))
                if old and cnt == 7:
                    reads.append(T("charts.last7", cur=show(cur), name=nm, old=show(old), d=d_macro(old, cur)))
        elif len(done) >= 2:
            x0, x1 = done[-2], done[-1]
            name = P.COMPARE[u] if u != "year" else T("charts.yoy_name")
            reads.append(T("charts.cmp_line", name=name, a=x0["label"], av=show(x0), b=x1["label"], bv=show(x1), d=d_macro(x0, x1)))
        if u in ("week", "month", "quarter") and done:
            ly = P.same_period_last_year(s, done[-1])
            if ly and not ly["partial"]:
                reads.append(T("charts.yoy_line", a=ly["label"], av=show(ly), d=d_macro(ly, done[-1])))
                if grain == "day" and P.weekday_mix(ly["start"], ly["end"]) != P.weekday_mix(done[-1]["start"], done[-1]["end"]):
                    reads.append(T("charts.mix_month") if u == "month" else T("charts.mix_period"))
            elif u != "week":
                reads.append(T("charts.no_yago"))
        drop = T("charts.drop_chart") if is_pct else T("charts.drop_bars")
        last_day = data[-1][0]
        for x in part:
            if x["end"] < last_day:
                reads.append(T("charts.short_data", label=x["label"], have=x["have"], need=x["need"], what=drop))
                continue
            n_days = (last_day - x["start"]).days + 1
            text = T("charts.in_progress", label=x["label"], have=x["have"], need=x["need"], what=drop)
            if grain == "day" and x["start"] >= data[0][0]:
                cur, _ = window_item(x["start"], last_day)
                prev_s = P.start_of(x["start"] - dt.timedelta(days=1), u)
                cmp = []
                for key, s0 in (("prev", prev_s), ("yago", P.shift_year(x["start"]) if u in ("month", "quarter", "year") else x["start"] - dt.timedelta(days=364))):
                    nm = T("charts.prev_period") if key == "prev" else T("charts.year_ago")
                    if (u == "year" and key == "prev") or (u == "week" and key == "yago"):
                        continue
                    old, cnt = window_item(s0, s0 + dt.timedelta(days=n_days - 1))
                    if old and cnt == n_days:
                        cmp.append(T("charts.cmp_same_days", name=nm, md=l10n.month_day(s0), n=n_days, old=show(old), d=d_macro(old, cur)))
                if cmp:
                    text += T("charts.same_days") + " ".join(c + "." for c in cmp)
                else:
                    text += T("charts.no_same_days")
            reads.append(text)
        panels.append(f'<div class="period-panel" id="{uid}-{u}" role="tabpanel" aria-labelledby="{uid}-t-{u}" data-unit="{u}"{"" if sel else " hidden"}>\n'
                      f'    {body}\n    <p class="period-read">{" ".join(reads)}</p>\n  </div>')
    first, last = data[0][0], data[-1][0]
    return (f'<figure class="chart periods" data-grain="{grain}" data-default="{default}" data-units="{" ".join(units)}">\n'
            f'  <div class="period-tabs" role="tablist" aria-label="{esc(T("charts.tabs_aria"))}">{"".join(tabs)}'
            f'<span class="period-span">{T("charts.span", grain=T("periods.names." + grain), a=first.isoformat(), b=last.isoformat())}</span></div>\n'
            f'  {"".join(panels)}\n</figure>')


MIN_N, SOLID_N = 20, 50  # a daily rate below MIN_N is left out of the daily line; up to SOLID_N it is a hollow dot
DAY_MIN = 250            # narrowest plot width of the daily line (px): a phone minus the value axis


def day_line(data, is_pct, fmt, events, label, dec=2, min_n=MIN_N, solid_n=SOLID_N, scale=1.0, tick=None):
    """Daily data has too many bars, so it is a line: daily values faint, the 7-day moving average strong, a dotted vertical line on event dates.
    A daily rate needs a denominator: days under min_n leave the daily line (they still count in the 7-day value), and on short spans
    each day is a dot, hollow while its denominator is under solid_n.
    The value axis is numbered on the left (tick(value / scale, decimals) writes a label; money and rates need none) and months are ticked below."""
    import periods as P
    width, top, plot_h = 400, 16, 136
    base = top + plot_h
    dates = [d for d, _ in data]
    raw = [(v[0] / v[1] if v[1] else None) if is_pct else v for _, v in data]
    small = [i for i, (_, v) in enumerate(data) if is_pct and v[1] < min_n]
    for i in small:
        raw[i] = None
    if is_pct:
        ks, ns = [v[0] for _, v in data], [v[1] for _, v in data]
        ma = [(sum(ks[i - 6:i + 1]) / sum(ns[i - 6:i + 1])) if i >= 6 else None for i in range(len(data))]
    else:
        ma = P.moving_average(raw, 7)
    vals = sorted(v for v in raw + ma if v is not None)
    lo, hi = vals[0], vals[-1]
    cap = max([v for v in ma if v is not None] + [vals[int(0.995 * (len(vals) - 1))]])
    clipped = [i for i, v in enumerate(raw) if v is not None and v > cap * 1.02]
    if clipped:
        hi = cap  # one spike (a tracking outage, say) must not flatten the axis
        shown_raw = [min(v, hi) if v is not None else None for v in raw]
    else:
        shown_raw = raw
    if not is_pct:
        lo = 0
    rng = (hi - lo) * 1.06 or 1
    xs = lambda i: width * i / max(1, len(data) - 1)
    ys = lambda v: base - plot_h * (v - lo) / rng
    pts = lambda vs: " ".join(f"{xs(i):.1f},{ys(v):.1f}" for i, v in enumerate(vs) if v is not None)
    # value axis: round gridlines in the unit the reader sees (percent for a rate, the scaled unit for an amount)
    ax = 100.0 if is_pct else 1.0 / scale
    ticks, tick_d = y_ticks(lo * ax, hi * ax)
    tick = tick or ((lambda t, td: pc(t, td)) if is_pct else (lambda t, td: re.sub(r"<[^>]+>", "", fmt(t / ax))))
    yaxis, ygut = y_axis(ticks, lambda t: ys(t / ax), lambda t, last_: tick(t, tick_d) if t or is_pct else l10n.num(0))
    marks = [f'<line class="c-grid" x1="0" y1="{ys(t / ax):.1f}" x2="{width}" y2="{ys(t / ax):.1f}"/>' for t in ticks if not (t == 0 and lo == 0)]
    # time axis: a tick at each month start on a long span, labeled so that at most six fit a phone
    starts = [i for i, d in enumerate(dates) if d.day == 1 and 0 < i < len(dates) - 1] if len(dates) > 62 else []
    name_w = max([text_width(P.label_of(dates[i], "month", True)) for i in starts] + [0])
    every = max(1, math.ceil((1.5 * name_w + 8) / (DAY_MIN * 30.4 / len(dates))))
    marks += [f'<line class="c-xtick" x1="{xs(i):.1f}" y1="{base}" x2="{xs(i):.1f}" y2="{base + 4}"/>' for i in starts]
    at = lambda i: 100 * i / max(1, len(data) - 1)
    months = "".join(f'<span{" class=" + chr(34) + "at-end" + chr(34) if at(i) > 94 else " class=" + chr(34) + "at-start" + chr(34) if at(i) < 6 else ""} '
                     f'style="left:{at(i):.2f}%">{esc(P.label_of(dates[i], "month", True))}</span>' for i in starts[(len(starts) - 1) % every::every])
    marks += [f'<line class="c-axis" x1="0" y1="{base}" x2="{width}" y2="{base}"/>',
              f'<polyline class="c-line muted" points="{pts(shown_raw)}"/>', f'<polyline class="c-line" points="{pts(ma)}"/>']
    for i in small:  # a day left out still leaves a trace on the axis, so the gap is not read as zero or normal
        marks.append(f'<path class="c-gap" d="M{xs(i):.1f} {base:.1f}h0.01"/>')
    hollow = False
    if is_pct and len(data) <= 92:
        for i, v in enumerate(shown_raw):
            if v is None:
                continue
            weak = data[i][1][1] < solid_n
            hollow = hollow or weak
            # zero-length round-capped paths stay round when the plot stretches (preserveAspectRatio="none")
            dot = f'M{xs(i):.1f} {ys(v):.1f}h0.01'
            marks.append(f'<path class="c-day" d="{dot}"/>' + (f'<path class="c-day-hole" d="{dot}"/>' if weak else ""))
    labels, legend = [], []
    inside = sorted((d, no, n) for d, (no, n) in events.items() if d in dates)
    for k, (d, no, name) in enumerate(inside, 1):
        no = no or k
        i = dates.index(d)
        left = 100 * i / max(1, len(data) - 1)
        marks.append(f'<line class="c-event" x1="{xs(i):.1f}" y1="{top}" x2="{xs(i):.1f}" y2="{base}"/>')
        labels.append(f'<span class="c-evlabel" style="left:{left:.2f}%">{no}</span>')
        legend.append(f'<span><b>{no}</b> {l10n.month_day(d)} {esc(name)}</span>')
    last_ma = next((v for v in reversed(ma) if v is not None), None)
    strip = lambda h: re.sub(r"<[^>]+>", "", h)
    ev_of = {d: (no or k, name) for k, (d, no, name) in enumerate(inside, 1)}
    # Every day is a hover and focus column, like the period lines, so a dot, the lines and an event line all answer
    step = 100 / max(1, len(data) - 1)
    wd = l10n.load()["dates"]["weekdays"]
    many_years = dates[0].year != dates[-1].year
    tips, edges = {}, {}
    for i, d in enumerate(dates):
        if is_pct:
            day = strip(ratio_span(ks[i], ns[i], dec)) if ns[i] else "-"
            avg = strip(ratio_span(sum(ks[i - 6:i + 1]), sum(ns[i - 6:i + 1]), dec)) if i >= 6 else "-"
        else:
            day = strip(fmt(raw[i])) if raw[i] is not None else "-"
            avg = strip(fmt(ma[i])) if ma[i] is not None else "-"
        tips[i] = [T("charts.paren", a=d.isoformat() if many_years else l10n.month_day(d), b=wd[d.weekday()]),
                   f'{T("charts.daily")} {day}', f'{T("charts.ma7")} {avg}']
        if i in small:
            tips[i].append(T("charts.weak_point", m=l10n.num(min_n, 0)))
        elif is_pct and ns[i] < solid_n:
            tips[i].append(T("charts.weak_day", a=l10n.num(min_n, 0), b=l10n.num(solid_n - 1, 0)))
        if d in ev_of:
            tips[i].append(f'{ev_of[d][0]} {ev_of[d][1]}')
        left = max(0.0, step * (i - 0.5))
        edges[i] = (left, min(100.0, step * (i + 0.5)) - left)
    floor_note = (f'      <p class="c-axisnote">{T("charts.axis_from", v=f"<span data-ref={chr(34)}axis{chr(34)}>{pc(100 * lo, dec)}</span>")}</p>\n'
                  if is_pct and lo > 0 else "")

    def cell(i, avg):
        if not is_pct:
            v = ma[i] if avg else raw[i]
            return fmt(v) if v is not None else "-"
        if avg:
            return ratio_span(sum(ks[i - 6:i + 1]), sum(ns[i - 6:i + 1]), dec) if i >= 6 else "-"
        return ratio_span(ks[i], ns[i], dec)
    rows = [f'<tr><th scope="row">{dates[i].isoformat()}</th><td>{cell(i, False)}</td><td>{cell(i, True)}</td></tr>'
            for i in range(len(data) - 1, max(-1, len(data) - 15), -1)]
    plain = (lambda v: pc(100 * v, dec)) if is_pct else fmt
    aria = esc(T("charts.daily_aria", label=label, a=dates[0], b=dates[-1], v=re.sub(r"<[^>]+>", "", plain(last_ma)) if last_ma is not None else "-"))
    d0, d1 = dates[0], dates[-1]
    ends = (lambda d: "") if months else (lambda d: f'<span>{d.year}.{d.month}.{d.day}</span>')
    key_of = lambda cls, text: f'<span class="k"><i class="{cls}"></i>{text}</span>'
    return (f'<div class="line-body" role="img" aria-label="{aria}"{f" style={chr(34)}--yl:{ygut:.0f}px{chr(34)}" if ygut else ""}>\n'
            f'      <div class="line-plot" style="height:{base}px">\n'
            f'        <svg class="line-marks" viewBox="0 0 {width} {base}" preserveAspectRatio="none" aria-hidden="true">{"".join(marks)}</svg>\n'
            f'        {yaxis}{"".join(labels)}{hit_cols(tips, len(data), edges=edges)}\n      </div>\n'
            + (f'      <div class="line-months" aria-hidden="true">{months}</div>\n' if months else "")
            + f'      <div class="line-x">{ends(d0)}'
            f'<span class="line-key">{key_of("k-ma", T("charts.ma7"))} {key_of("k-raw", T("charts.daily"))}'
            + (" " + key_of("k-weak", T("charts.weak_day", a=l10n.num(min_n, 0), b=l10n.num(solid_n - 1, 0))) if hollow else "")
            + (" " + key_of("k-event", T("charts.event_key")) if legend else "") + '</span>'
            f'{ends(d1)}</div>\n'
            + (f'      <div class="line-events">{"".join(legend)}</div>\n' if legend else "")
            + floor_note
            + (f'      <p class="note">{T("charts.clipped", list=", ".join(f"{l10n.month_day(dates[i])} " + (ratio_span(ks[i], ns[i], dec) if is_pct else fmt(raw[i])) for i in clipped[:5]) + (T("charts.more") if len(clipped) > 5 else ""))}.</p>\n' if clipped else "")
            + (f'      <p class="note">{T("charts.small_days", n=l10n.num(len(small), 0), m=l10n.num(min_n, 0), list=", ".join(l10n.month_day(dates[i]) for i in small[:5]) + (T("charts.more") if len(small) > 5 else ""))}</p>\n' if small else "") + '    </div>\n'
            f'    <details class="table-view"><summary>{T("charts.table_14")}</summary>\n'
            f'      <div class="table-wrap"><table><tr><th scope="col">{T("charts.date")}</th><th scope="col">{T("charts.day_value")}</th><th scope="col">{T("charts.ma7")}</th></tr>\n        '
            + "\n        ".join(rows) + '\n      </table></div>\n    </details>')


def _cells(cls, texts, show_all):
    """Cells of one row. If they do not all fit, only the first and last get text, aligned to the outer edges."""
    if show_all or len(texts) < 3:
        return "".join(f'<span class="{cls}">{t}</span>' for t in texts)
    ends = {0: " at-start", len(texts) - 1: " at-end"}
    return "".join(f'<span class="{cls}{ends.get(i, "")}">{t.replace("<wbr>", "") if i in ends else ""}</span>' for i, t in enumerate(texts))


def _runs(xs, ys):
    """Runs of (x, y) split at empty values."""
    out, cur = [], []
    for x, y in zip(xs, ys):
        if y is None:
            if cur:
                out.append(cur)
            cur = []
        else:
            cur.append((x, y))
    if cur:
        out.append(cur)
    return out


def line_ci(spec):
    """A rate over time: points and a line inside a 95% interval band, showing small changes and uncertainty together (U53, U57, U58).
    Unlike bars the axis does not start at zero, so the lower end is stated in text. A non-rate average (CAC) with value only is drawn without a band.
    prev_k and prev_n (rate) or prev (value) on a point overlay the same period last year as a grey dotted line."""
    unit = spec.get("unit", "")
    is_pct = unit == "%"
    d = spec.get("decimals", 1 if is_pct else 0)
    lines = spec.get("lines", [])
    show = (lambda v: pc(v, d)) if is_pct else (lambda v: l10n.num(v, d))
    show_ref = lambda v: pc(v, 0 if float(v).is_integer() else d) if is_pct else show(v)
    pts = []
    for p in spec["points"]:
        q = dict(p)
        if is_pct and q.get("k") is not None and q.get("n"):
            lo, hi = wilson(q["k"], q["n"])
            q.update(value=100 * q["k"] / q["n"], lo=100 * lo, hi=100 * hi)
        elif is_pct and q.get("value") is not None:
            q["reported"] = True
        elif "value" not in q:
            raise ValueError(f'point "{q.get("x", "")}" has no value. Give k and n for a rate, value otherwise, or "value":null for an empty period')
        if is_pct and q.get("prev_k") is not None and q.get("prev_n"):
            q["prev"] = 100 * q["prev_k"] / q["prev_n"]
        pts.append(q)
    from stats import MIN_N
    min_n = spec.get("min_n", MIN_N)
    for q in pts:
        # A rate on a small sample is drawn hollow and kept out of the line, the band and the scale, so three people cannot set the axis
        q["weak"] = bool(is_pct and q.get("k") is not None and q.get("n") and q["n"] < min_n)
    if all(q["weak"] or q.get("value") is None for q in pts):
        for q in pts:
            q["weak_all"] = q["weak"]
    solid = lambda q: q.get("value") is not None and (not q["weak"] or q.get("weak_all"))
    has_prev = any(q.get("prev") is not None for q in pts)
    vals = [v for q in pts if solid(q) or q.get("value") is None for v in (q.get("value"), q.get("lo"), q.get("hi"), q.get("prev")) if v is not None] + [ln["value"] for ln in lines]
    lo_v, hi_v = min(vals), max(vals)
    pad = (hi_v - lo_v) * 0.12 or abs(hi_v) * 0.05 or 1
    ymin, ymax = lo_v - pad, hi_v + pad
    if is_pct or lo_v >= 0:
        ymin = max(0.0, ymin)
    width, top, plot_h = 220, 22, 128
    base = top + plot_h
    ypos = lambda v: base - plot_h * (v - ymin) / (ymax - ymin)
    slot = width / len(pts)
    cxs = [slot * (i + 0.5) for i in range(len(pts))]
    marks, labels, refs, xs, ns, rows, said, ref_ys, placed = [], [], [], [], [], [], [], [], []
    # The axis does not start at zero, so it is numbered: a few round gridlines with their values in a gutter on the left
    ticks, tick_d = y_ticks(ymin, ymax)
    yaxis, ygut = y_axis(ticks, ypos, lambda t, last_: pc(t, tick_d) if is_pct else l10n.num(t, tick_d) + (us(unit) if last_ else ""))
    marks.extend(f'<line class="c-grid" x1="0" y1="{ypos(t):.1f}" x2="{width}" y2="{ypos(t):.1f}"/>' for t in ticks)

    ref_texts = [f'{ln["label"]} {show_ref(ln["value"])}' for ln in lines]
    gutter = max(text_width(t) for t in ref_texts) + 6 if ref_texts else 0
    room = (CARD_MIN - gutter - ygut) / len(pts)
    piece = lambda t: max(text_width(w) for w in str(t).replace("~", "~ ").split()) if str(t).strip() else 0
    fits = lambda texts, pad=4: all(piece(t) <= room - pad for t in texts)
    x_all = fits(p["x"] for p in pts)

    for ln in sorted(lines, key=lambda l: -l["value"]):
        y = ypos(ln["value"])
        ref_ys.append(y)
        ty = y - LABEL_H / 2
        for py in placed:
            if abs(ty - py) < LABEL_H:
                ty = py + LABEL_H
        placed.append(ty)
        kind = ref_kind(ln.get("kind", ""))
        marks.append(f'<line class="c-ref {kind}" x1="0" y1="{y:.1f}" x2="{width}" y2="{y:.1f}"/>')
        refs.append(f'<span class="c-reflabel {kind}" data-ref="{kind}" style="top:{ty:.1f}px">{esc(ln["label"])} {show_ref(ln["value"])}</span>')
        said.append(f'{ln["label"]} {show_ref(ln["value"])}')

    for run in _runs(cxs, [(q.get("lo"), q.get("hi")) if q.get("lo") is not None and solid(q) and not q.get("weak_all") else None for q in pts]):
        if len(run) == 1:
            x, (a, b) = run[0]
            marks.append(f'<line class="c-bandcap" x1="{x:.1f}" y1="{ypos(a):.1f}" x2="{x:.1f}" y2="{ypos(b):.1f}"/>')
            continue
        up = " ".join(f"{x:.1f},{ypos(b):.1f}" for x, (a, b) in run)
        down = " ".join(f"{x:.1f},{ypos(a):.1f}" for x, (a, b) in reversed(run))
        marks.append(f'<polygon class="c-band" points="{up} {down}"/>')
    if has_prev:
        for run in _runs(cxs, [q.get("prev") for q in pts]):
            marks.append(f'<polyline class="c-line prev" points="{" ".join(f"{x:.1f},{ypos(v):.1f}" for x, v in run)}"/>')
    line_runs = _runs(cxs, [q.get("value") if solid(q) and not q.get("weak_all") else None for q in pts])
    bridged = False
    for a, b in zip(line_runs, line_runs[1:]):
        # A line across periods with no usable value is dashed: it joins two measurements, it does not claim the ones between
        marks.append(f'<line class="c-line gap" x1="{a[-1][0]:.1f}" y1="{ypos(a[-1][1]):.1f}" x2="{b[0][0]:.1f}" y2="{ypos(b[0][1]):.1f}"/>')
        bridged = True
    for run in line_runs:
        marks.append(f'<polyline class="c-line" points="{" ".join(f"{x:.1f},{ypos(v):.1f}" for x, v in run)}"/>')
    clampy = lambda v: min(max(ypos(v), 0.0), float(base))
    tips, ref_w = words("lc_tip"), words("ref_tip")

    prev_name = spec.get("prev_label", T("charts.last_year"))

    def read_tip(q):
        """Hover lines of a point: period, value with k/n, interval, last year, then where the interval (or the value) sits against each baseline."""
        if q.get("value") is None:
            return [str(q["x"]), q.get("note", T("charts.no_value"))]
        out = point_tip(q, show(q["value"]) + ("" if is_pct else us(unit)), d)
        if q.get("prev") is not None:
            out.append(f'{prev_name} {show(q["prev"])}{"" if is_pct else us(unit)}')
        if q["weak"]:
            return out + [T("charts.weak_point", m=num(min_n))]
        for ln in lines:
            if q.get("lo") is not None:
                side = "above" if q["lo"] > ln["value"] else "below" if q["hi"] < ln["value"] else "cross"
                out.append(tips[side].format(name=ln["label"], v=show_ref(ln["value"])))
            else:
                side = "above" if q["value"] > ln["value"] else "below" if q["value"] < ln["value"] else "at"
                out.append(l10n.particles(ref_w[side].format(name=ln["label"], v=show_ref(ln["value"]))))
        return out

    def clear(lt):
        for _ in ref_ys:
            hit = [y for y in ref_ys if lt - 2 < y < lt + LABEL_H + 2]
            if not hit:
                break
            lt = min(hit) - 3 - LABEL_H
        return max(0.0, lt)

    shown = [q["value"] for q in pts if solid(q)]
    peak = max(shown) if shown else None
    last_i = max([i for i, q in enumerate(pts) if solid(q)] or [len(pts) - 1])
    first_i = min([i for i, q in enumerate(pts) if solid(q)] or [0])
    weak_names, hits = [], {}
    for i, q in enumerate(pts):
        hits[i] = read_tip(q)  # the whole column of a period is its hover and focus target, with a guide line down the column
        v, left, last = q.get("value"), 100 * cxs[i] / width, i == last_i
        approx = approx_of(q)
        if v is None:
            note = esc(q.get("note", T("charts.no_value")))
            labels.append(f'<span class="c-note" style="left:{left:.2f}%;top:{clear(base - 9 - LABEL_H):.1f}px">{note}</span>')
            rows.append(f'<tr><th scope="row">{esc(q["x"])}</th><td>{note}</td><td></td>{"<td></td>" if has_prev else ""}</tr>')
            xs.append(esc(q["x"]).replace("~", "~<wbr>"))
            ns.append("")
            continue
        y = clampy(v)
        weak = q["weak"] and not q.get("weak_all")
        if q["weak"]:
            weak_names.append(str(q["x"]))
        if q.get("prev") is not None:
            labels.append(f'<span class="c-pt prev" style="left:{left:.2f}%;top:{ypos(q["prev"]):.1f}px"></span>')
        labels.append(f'<span class="c-pt{" weak" if q["weak"] else " last" if last else ""}" style="left:{left:.2f}%;top:{y:.1f}px"></span>')
        attrs = ""
        if is_pct and not q.get("reported"):
            attrs = f' data-k="{q["k"]}" data-n="{q["n"]}"'
        elif is_pct:
            attrs = ' data-ref="reported"'
        if not weak and (i == first_i or last or (v == peak and len(pts) <= 8)):
            ly = clear(min(y, ypos(q["hi"]) if q.get("hi") is not None else y) - 3 - LABEL_H)
            edge = " at-start" if left < 12 else (" at-end" if left > 88 else "")  # keeps end labels inside the plot
            labels.append(f'<span class="c-val{"" if last else " muted"}{edge}"{attrs} style="left:{left:.2f}%;top:{ly:.1f}px">{show(v)}</span>')
        said.append(f'{q["x"]} {show(v)}' + (f' ({l10n.ci_label()} {rng(q["lo"], q["hi"], "%", d)})' if q.get("lo") is not None else ""))
        if is_pct and not q.get("reported"):
            cell = ratio_span(q["k"], q["n"], d, approx=approx) + (' ' + T('charts.' + APPROX[approx]) if approx else "")
            ci = f'<span data-ref="ci">{rng(q["lo"], q["hi"], "%", d)}</span>'
            ntext = f'n{"≈" if "n" in approx else "="}{num(q["n"])}'
        elif is_pct:
            cell, ci, ntext = f'<span data-ref="reported">{show(v)}</span> {T("charts.n_unknown")}', "", T("charts.n_unknown")
        else:
            cell, ci, ntext = f'{show(v)}{esc(us(unit))}', "", ""
        prev = ""
        if has_prev:
            if q.get("prev_k") is not None:
                prev = f'<td>{ratio_span(q["prev_k"], q["prev_n"], d)}</td>'
            elif q.get("prev") is not None:
                prev = f'<td>{show(q["prev"])}{"" if is_pct else esc(us(unit))}</td>'
            else:
                prev = "<td>-</td>"
        if q["weak"]:
            cell += f' <span class="dim">{esc(T("charts.weak_point", m=num(min_n)))}</span>'
        rows.append(f'<tr><th scope="row">{esc(q["x"])}</th><td>{cell}</td><td>{ci}</td>{prev}</tr>')
        xs.append(esc(q["x"]).replace("~", "~<wbr>"))
        ns.append(ntext)
    for ln in lines:
        kind = ref_kind(ln.get("kind", ""))
        rows.append(f'<tr><th scope="row">{esc(ln["label"])}</th><td><span data-ref="{kind}">{show_ref(ln["value"])}{"" if is_pct else esc(us(unit))}</span></td><td></td>{"<td></td>" if has_prev else ""}</tr>')
    cur_name = spec.get("cur_label", T("charts.this_year"))
    head = (f'<tr><th scope="col">{T("charts.period")}</th><th scope="col">{T("charts.value")}</th><th scope="col">{l10n.ci_label()}</th>'
            + (f'<th scope="col">{esc(prev_name)}</th>' if has_prev else "") + "</tr>")
    key = ""
    if has_prev or is_pct:
        key_of = lambda cls, text: f'<span class="k"><i class="{cls}"></i>{text}</span>'
        key = ('<p class="line-key">' + key_of("k-ma", esc(cur_name) if has_prev else T("charts.value"))
               + (key_of("k-band", l10n.ci_label()) if any(q.get("lo") is not None for q in pts) else "")
               + (key_of("k-prev", esc(prev_name)) if has_prev else "")
               + (key_of("k-gap", esc(T("charts.lc_gap"))) if bridged else "") + "</p>")
    weak_note = (f'<p class="c-axisnote">{esc(T("charts.lc_weak", n=num(len(weak_names)), m=num(min_n), list=", ".join(weak_names)))}</p>'
                 if weak_names and not any(q.get("weak_all") for q in pts) else "")
    axis_lo = f'<span data-ref="axis">{show(ymin)}{"" if is_pct else esc(us(unit))}</span>'
    floor_note = f'<p class="c-axisnote">{T("charts.axis_from", v=axis_lo)}</p>' if ymin > 0 else ""
    aria = esc(f'{spec.get("label", T("charts.values_by_period"))}: ' + ", ".join(said))
    side = f'\n    <div class="bars-refs">{"".join(refs)}</div>' if refs else ""
    below = _cells("c-x", xs, x_all) + (_cells("c-n", ns, fits(ns)) if is_pct else "")
    table = "\n      ".join([head] + rows)
    return f'''<figure class="chart bars line-ci">
  <div class="bars-body" role="img" aria-label="{aria}"{f' style="--yl:{ygut:.0f}px"' if ygut else ""}>
    <div class="bars-plot" style="height:{base}px">
      <svg class="bars-marks" viewBox="0 0 {width} {base}" preserveAspectRatio="none" aria-hidden="true">{"".join(marks)}</svg>
      {yaxis}{"".join(labels)}{hit_cols(hits, len(pts), at=last_i)}
    </div>{side}
    <div class="bars-x" style="--n:{len(pts)}">{below}</div>
  </div>
  {key}{floor_note}{weak_note}
  <details class="table-view"><summary>{T("charts.table_view")}</summary>
    <div class="table-wrap"><table>
      {table}
    </table></div>
  </details>
</figure>'''


def yoy_overlay(spec):
    """Same period last year. Overlays last year as a grey dotted line on this year: a line and band for rates, a line over bars for counts."""
    if spec.get("unit") == "%":
        return line_ci(spec)
    return bars(spec)


def dumbbell(spec):
    """One metric for two groups or two points in time: two dots joined by a line, with both values and the 95% interval of the difference on the right."""
    rows = spec["rows"]
    d = spec.get("decimals", 1)
    a_name, b_name = spec.get("a_label", T("charts.before")), spec.get("b_label", T("charts.after"))
    calc = []
    for r in rows:
        (k1, n1), (k2, n2) = r["a"], r["b"]
        lo, hi = newcombe(k1, n1, k2, n2)
        calc.append((100 * k1 / n1, 100 * k2 / n2, 100 * lo, 100 * hi))
    vals = [c[0] for c in calc] + [c[1] for c in calc]
    span = (max(vals) - min(vals)) or max(vals) * 0.1 or 1
    step = nice_step(span * 1.6)
    mn = max(0.0, math.floor((min(vals) - span * 0.15) / step) * step)
    mx = math.ceil((max(vals) + span * 0.15) / step) * step
    pos = lambda v: 100 * (v - mn) / (mx - mn)
    td = 0 if float(step).is_integer() else 1

    def mark(v):
        p = pos(v)
        edge = " at-start" if p < 4 else " at-end" if p > 96 else ""
        return f'<span class="iv-mark{edge}" style="left:{p:.2f}%" data-ref="axis">{pc(v, td)}</span>'

    ticks, t = [], mn
    while t <= mx + 1e-9:
        ticks.append(mark(t))
        t += step
    key = f'<span class="db-key"><i class="db-a"></i>{esc(a_name)} <i class="db-b"></i>{esc(b_name)}</span>'
    out = [f'<tr class="iv-head" aria-hidden="true"><td></td><td class="plot"><div class="iv-scale">{key}</div></td><td></td></tr>']
    for r, (pa, pb, lo, hi) in zip(rows, calc):
        diff = pb - pa
        where = T("charts.all_above") if lo > 0 else T("charts.all_below") if hi < 0 else T("charts.includes_zero")
        desc = f'{r["name"]}: {a_name} {pc(pa, d)}, {b_name} {pc(pb, d)}, {T("charts.diff")} {pp(diff, d)}, {l10n.ci_label()} {rng(lo, hi, "%p", d, True)}'
        svg = (f'<svg class="iv" viewBox="0 0 100 24" preserveAspectRatio="none" role="img" aria-label="{esc(desc)}">'
               f'<line class="c-link" x1="{pos(pa):.2f}" y1="12" x2="{pos(pb):.2f}" y2="12"/>'
               f'<path class="c-ring" d="M{pos(pa):.2f} 12h0.01"/><path class="c-dot prev" d="M{pos(pa):.2f} 12h0.01"/>'
               f'<path class="c-ring" d="M{pos(pb):.2f} 12h0.01"/><path class="c-dot" d="M{pos(pb):.2f} 12h0.01"/></svg>')
        note = f'<span class="row-note">{esc(r["note"])}</span>' if r.get("note") else ""
        (k1, n1), (k2, n2) = r["a"], r["b"]
        out.append(f'''<tr>
        <th scope="row">{esc(r["name"])}{note}</th>
        <td class="plot" title="{esc(desc)}">{svg}</td>
        <td class="num">{T("charts.from_to", a=ratio_span(k1, n1, d), b=ratio_span(k2, n2, d))}<span class="ci"><span class="delta" data-from="{pa:.6g}" data-to="{pb:.6g}"><b>{pp(diff, d)}</b></span>, <span data-ref="ci">{l10n.ci_label()} {rng(lo, hi, "%p", d, True)}</span>, {where}</span></td>
      </tr>''')
    out.append(f'<tr class="iv-axis" aria-hidden="true"><td></td><td class="plot"><div class="iv-scale">{"".join(ticks)}</div></td><td></td></tr>')
    body = "\n      ".join(out)
    return f'''<figure class="chart interval dumbbell">
  <table class="rows" aria-label="{esc(spec.get("label", T("charts.compare_two")))}">
    <tbody>
      {body}
    </tbody>
  </table>
</figure>'''


def slope(spec):
    """How shares changed between two points in time: shares at the left and right ends joined by lines. Up to 5 parts."""
    parts = spec["parts"]
    if len(parts) > 5:
        raise SystemExit(T("charts.too_many_parts"))
    d = spec.get("decimals", 1)
    unit = spec.get("unit", "")
    a_name, b_name = spec.get("a_label", T("charts.before")), spec.get("b_label", T("charts.after"))
    ta, tb = sum(p["a"] for p in parts), sum(p["b"] for p in parts)
    sh = [(p, 100 * p["a"] / ta, 100 * p["b"] / tb) for p in parts]
    allv = [s for _, a, b in sh for s in (a, b)]
    lo, hi = min(allv), max(allv)
    pad = (hi - lo) * 0.1 or 1
    lo, hi = max(0.0, lo - pad), min(100.0, hi + pad)
    H, top = 150, 8
    plot = H - 2 * top
    ypos = lambda v: top + plot * (1 - (v - lo) / (hi - lo))

    def spread(ys):
        """Pushes labels up or down so they do not overlap."""
        order = sorted(range(len(ys)), key=lambda i: ys[i])
        out = list(ys)
        for j in range(1, len(order)):
            a, b = order[j - 1], order[j]
            if out[b] - out[a] < LABEL_H + 2:
                out[b] = out[a] + LABEL_H + 2
        return out

    ya = spread([ypos(a) - LABEL_H / 2 for _, a, _ in sh])
    yb = spread([ypos(b) - LABEL_H / 2 for _, _, b in sh])
    left, right, lines, rows, said = [], [], [], [], []
    wl = wr = 0.0
    for i, ((p, a, b), la, lb) in enumerate(zip(sh, ya, yb), 1):
        lines.append(f'<line class="c-line s{i}" x1="0" y1="{ypos(a):.1f}" x2="100" y2="{ypos(b):.1f}"/>')
        # each end label says the count behind its share on hover
        tip_a = tip_attr([f'{p["name"]}, {a_name}', f'{pc(a, d)} ({frac_text(p["a"], ta)}{us(unit)})'])
        tip_b = tip_attr([f'{p["name"]}, {b_name}', f'{pc(b, d)} ({frac_text(p["b"], tb)}{us(unit)})'])
        left.append(f'<span style="top:{la:.1f}px"{tip_a}>{esc(p["name"])} {ratio_span(p["a"], ta, d, with_n=False)}</span>')
        right.append(f'<span style="top:{lb:.1f}px"{tip_b}>{ratio_span(p["b"], tb, d, with_n=False)} {esc(p["name"])}</span>')
        wl = max(wl, text_width(f'{p["name"]} {pc(a, d)}'))
        wr = max(wr, text_width(f'{pc(b, d)} {p["name"]}'))
        rows.append(f'<tr><th scope="row">{esc(p["name"])}</th><td>{ratio_span(p["a"], ta, d, unit=unit)}</td><td>{ratio_span(p["b"], tb, d, unit=unit)}</td></tr>')
        said.append(f'{p["name"]} ' + T("charts.from_to", a=pc(a, d), b=pc(b, d)))
    hmax = max(ya + yb) + LABEL_H
    aria = esc(f'{spec.get("label", T("charts.parts_change"))}: ' + ", ".join(said))
    return f'''<figure class="chart slope">
  <div class="slope-body" role="img" aria-label="{aria}">
    <span class="slope-h left">{esc(a_name)}</span><span></span><span class="slope-h">{esc(b_name)}</span>
    <div class="slope-side left" style="width:{wl + 4:.0f}px;height:{max(H, hmax):.0f}px">{"".join(left)}</div>
    <div class="slope-plot" style="height:{H}px"><svg viewBox="0 0 100 {H}" preserveAspectRatio="none" aria-hidden="true">{"".join(lines)}</svg></div>
    <div class="slope-side" style="width:{wr + 4:.0f}px;height:{max(H, hmax):.0f}px">{"".join(right)}</div>
  </div>
  <details class="table-view"><summary>{T("charts.table_view")}</summary>
    <div class="table-wrap"><table>
      <tr><th scope="col">{T("charts.part")}</th><th scope="col">{esc(a_name)}</th><th scope="col">{esc(b_name)}</th></tr>
      {"".join(rows)}
    </table></div>
  </details>
</figure>'''


SC_MIN_N = 30        # a rate on fewer than this many is "can't tell"
SC_PCT_BASE = 100    # a count change is shown as a percent only from this base up (46 to 369 is not "+702%")


def scorecard(spec):
    """OKR scorecard in the expert form: two separate questions per key result (frameworks.md section 6).
    Signal: is the latest value outside its natural process limits (Wheeler XmR for counts, Laney p' for rates),
    computed from the periods before it; too little history says so instead of guessing.
    Against target: a bullet graph (Few) with floor and target bands, the previous period tick, and one word.
    Red only for the bad side, always with a glyph and a word. Rows carry a role (north star, input, guardrail,
    context) and the OKR type (committed or aspirational) changes how progress reads."""
    from stats import spc
    periods = spec["periods"]
    spc_w = words("spc")
    sigs, windows = {}, {}
    C = l10n.load()["charts"]
    D = l10n.load(l10n.DEFAULT)["charts"]
    word = lambda key: C.get(key) or D[key]
    sig_w, tgt_w, role_w, okr_w = word("sc_sig"), word("sc_tgt"), word("sc_role"), word("sc_okr")
    min_n = spec.get("min_n", SC_MIN_N)
    counts = {"need": 0, "bad": 0, "hold": 0, "missed": 0, "rare": 0}
    base_i = spec.get("base")
    if base_i is not None and (not isinstance(base_i, int) or not 0 <= base_i < len(periods) - 1):
        raise ValueError(f'"base" is the index of an earlier period (0 to {len(periods) - 2}), the declared base the change column compares with')
    width = len(periods) + 5
    longest = max((len(r.get("history", r["values"])) for g in spec["groups"] for r in g["rows"] if "baseline" not in r), default=0)
    main_rows, context_rows = [], []

    def val(v):
        if v is None:
            return None, None
        if isinstance(v, dict):
            if v["n"] <= 0 or v["k"] < 0 or v["k"] > v["n"]:
                raise ValueError(f"a rate needs 0 <= k <= n and n > 0: {v}")
            return 100 * v["k"] / v["n"], v
        return float(v), None

    for g in spec["groups"]:
        group_rows = []
        for r in g["rows"]:
            code = r.get("code", r["name"])
            if len(r["values"]) != len(periods):
                raise ValueError(f'{code}: "values" needs one value per period ({len(periods)})')
            if r.get("status"):
                raise ValueError(f'{code}: the scorecard sets no hand-made status any more. Put the explanation in "why"')
            role = r.get("role")
            if role and role not in role_w:
                raise ValueError(f'{code}: "role" is one of {", ".join(role_w)}')
            okr = r.get("okr")
            if okr and okr not in okr_w:
                raise ValueError(f'{code}: "okr" is committed or aspirational')
            vals = [val(v) for v in r["values"]]
            hist = [val(v) for v in r.get("history", r["values"])]
            if hist and r.get("history") and hist[-1][0] != vals[-1][0]:
                raise ValueError(f'{code}: "history" must end with the latest value of "values"')
            higher = r.get("higher", True)
            unit = r.get("unit") or ""
            is_rate = any(kn for _, kn in vals + hist)  # weeks without a value yet, as D30 has them, do not make it a count
            d = r.get("decimals", 1)
            cur, cur_kn = vals[-1]
            prev, prev_kn = vals[-2] if len(vals) > 1 else (None, None)
            row_base = r.get("base", base_i)  # the declared base of the report, when the previous period is abnormal (stats-checklist section 15)
            if row_base is not None:
                if not isinstance(row_base, int) or not 0 <= row_base < len(vals) - 1:
                    raise ValueError(f'{r["name"]}: "base" is the index of an earlier period (0 to {len(vals) - 2})')
                prev, prev_kn = vals[row_base]
            floor, target = r.get("floor"), r.get("target")
            fmt = (lambda x: f"{num(round(x, d))}%") if is_rate else (lambda x: f"{num(round(x, d))}{us(unit)}")

            def show(v, kn):
                if v is None:
                    return f'<span class="sc-none">{C["sc_none"]}</span>'
                if kn:
                    return ratio_span(kn["k"], kn["n"], d, with_n=False, approx=approx_of(kn)) + f'<span class="sc-n">n{"≈" if "n" in approx_of(kn) else "="}{num(kn["n"])}</span>'
                return pc(v, d) if is_rate else f'{num(v)}{esc(us(unit))}'

            def tip_val(v, kn):
                if v is None or not kn:
                    return ""
                a, b = wilson(kn["k"], kn["n"])
                return T("charts.sc_tip_val", k=num(kn["k"]), n=num(kn["n"]), ci=rng(100 * a, 100 * b, "%", d))

            # change against the previous period, with its own evidence on hover
            change, change_tip = "-", ""
            if cur is not None and prev is not None:
                if is_rate and cur_kn and prev_kn:
                    lo_, hi_ = newcombe(prev_kn["k"], prev_kn["n"], cur_kn["k"], cur_kn["n"])
                    change = f'<span data-ref="calc">{pp(cur - prev, d)}</span>'
                    change_tip = T("charts.sc_tip_diff" if lo_ <= 0 <= hi_ else "charts.sc_tip_diff_out", ci=rng(100 * lo_, 100 * hi_, "%p", d))
                elif is_rate or l10n.PERCENT.fullmatch(unit.strip()):  # 43% to 45% without their n: +2.0 pp, for +2% reads as a fiftieth
                    change = f'<span data-ref="calc">{pp(cur - prev, d)}</span>'
                else:
                    change = f'{l10n.num(cur - prev, 0 if float(cur - prev).is_integer() else 1, True)}{esc(us(unit))}'
                    if prev >= SC_PCT_BASE:
                        change += f' <span class="sc-rel" data-ref="calc">({l10n.num(100 * (cur - prev) / prev, 0, True)}%)</span>'
            # signal: one rule for the whole report (stats.spc). Limits from the baseline window, judged on the judged window;
            # by default the periods before the latest build the limits and the latest is judged
            pts = [x for x in hist if x[0] is not None]
            is_pairs = is_rate and all(kn for _, kn in pts)
            direction = None if r.get("neutral") else higher
            judge = int(r.get("judge", spec.get("judge", 1)))
            declared = whole(r.get("baseline", spec.get("baseline")))
            win = dict(baseline=baseline_of(code, declared, judge, len(hist), None if "baseline" in r else longest), judge=judge, higher=direction, min_n=min_n)
            if is_pairs:
                res = spc(pairs=[kn and (kn["k"], kn["n"]) for _, kn in hist], target=None if target is None else target / 100, **win)
                series = [100 * kn["k"] / kn["n"] for _, kn in pts]
                scale = 100
            else:
                res = spc(values=[None if kn and kn["n"] < min_n else v for v, kn in hist], target=target, count=counted(r, "%" if is_rate else unit), **win)
                series = [v for v, _ in pts]
                scale = 1
            kind = res["kind"]
            lim = None if res["cause"] == "short" else res
            alert = False
            small = cur_kn is not None and cur_kn["n"] < min_n
            behind = "last" if cur is None else "last_small" if small else None  # the signal is then read on an earlier period
            if lim is None:
                sig = f'<span class="sc-sig" data-sig="short">{esc(sig_w["short"].format(n=num(res["base_n"])))}</span>'
                sig_tip = T("charts.sc_tip_short", n=num(res["base_n"]))
                signal = None
            else:
                signal = res["side"]
                key = res["key"]
                counts["rare"] += kind == "Fisher exact"
                glyph = {"above": "▲ ", "below": "▼ "}.get(res["side"], "")
                text = spc_w["common"] if res["cause"] == "common" else glyph + spc_w[res["sense"]]
                alert = res["sense"] == "concern" and role != "context"
                prov = "" if lim["firm"] else f'<span class="sc-n">{esc(sig_w["prov"].format(n=num(lim["base_n"])))}</span>'
                if key.startswith("run_"):
                    prov += f'<span class="sc-n">{esc(sig_w[key].format(n=num(res["run_n"])).lstrip("▲▼ "))}</span>'
                if res["together"]:
                    prov += f'<span class="sc-n">{esc(sum_text(res))}</span>'
                if behind:
                    prov += f'<span class="sc-n">{esc(sig_w[behind].format(m=num(min_n)))}</span>'
                sig = f'<span class="sc-sig{" sc-alert" if alert else ""}" data-sig="{key}" data-sense="{res["sense"] or "common"}">{esc(text)}</span>{prov}'
                sig_tip = T("charts.sc_tip_sig" if declared is None else "charts.sc_tip_base", kind=kind, lo=fmt(lim["lower"] * scale), hi=fmt(lim["upper"] * scale), n=num(lim["base_n"]))
                if judge > 1:
                    sig_tip += "\n" + T("charts.sc_judged", judge=num(judge))
            sigs[str(r.get("metric") or code)], windows[str(r.get("metric") or code)] = res["key"], ["auto" if declared is None else declared, judge, len(hist)]
            # against target: one word plus a bullet graph
            below = floor is not None and cur is not None and not small and ((cur < floor) if higher else (cur > floor))
            at_floor = False
            if below and cur_kn:
                # a rate is below the floor only when its whole interval is; an interval across the floor is at the floor (one rule for cards and the scorecard)
                lo_f, hi_f = (100 * x for x in wilson(cur_kn["k"], cur_kn["n"]))
                below = (hi_f < floor) if higher else (lo_f > floor)
                at_floor = not below
            met = target is not None and cur is not None and not small and ((cur >= target) if higher else (cur <= target))
            missed = spans = False
            if target is not None and cur is not None and not small and not met:
                # a target is missed, as a floor is, only when the whole interval falls short of it
                a, b = (100 * x for x in wilson(cur_kn["k"], cur_kn["n"])) if cur_kn else (cur, cur)
                spans = b >= target if higher else a <= target
                missed = not spans
            if cur is None:
                tkey, status = "none", "hold"
            elif small:
                tkey, status = "hold", "hold"
            elif at_floor:
                tkey, status = "at_floor", "hold"
            elif below:
                tkey, status = "below", "bad"
            elif met:
                tkey, status = "met", "warn" if alert else "good"
            elif floor is None and target is not None:  # the target is the only line to judge against
                tkey, status = ("at_target", "warn" if alert else "hold") if spans else ("short", "warn")
            else:
                tkey, status = ("between" if target is not None else "above_floor" if floor is not None else "open"), ("warn" if alert else "good")
            need = ((bool(signal) and res["sense"] not in ("increase", "decrease")) or status == "bad") and role != "context"
            if role != "context":
                counts["hold"] += status == "hold" and tkey != "none"
                counts["bad"] += status == "bad"
                counts["missed"] += missed
                counts["need"] += need
            tgt = f'<span class="sc-tgt{" sc-alert" if status == "bad" and role != "context" else ""}" data-tgt="{tkey}">{esc(tgt_w[tkey].format(n=num(cur_kn["n"]) if cur_kn else ""))}</span>'
            if lim is not None and res["assurance"] and not small and cur is not None:
                tgt += f'<span class="sc-n sc-assure" data-assure="{res["assurance"]}">{esc(spc_w[res["assurance"]])}</span>'
            # progress reads by the OKR type: committed needs 1.0, aspirational is healthy around 0.6 to 0.7 (re:Work)
            first_ok = next((i for i, (v, kn) in enumerate(vals) if v is not None and (not kn or kn["n"] >= min_n)), None)
            start = r.get("start", vals[first_ok][0] if first_ok is not None else None)
            score = ""
            if okr and target is not None and start is not None and cur is not None and target != start and not small:
                sc_ = max(0.0, min(1.0, (cur - start) / (target - start)))
                score = f' <span class="sc-score" data-ref="calc" title="{esc(T("charts.sc_tip_progress", cur=num(round(cur, d)), start=num(round(start, d)), target=num(target), p=periods[first_ok] if first_ok is not None else ""))}">{esc(T("charts.sc_score", s=f"{sc_:.2f}", okr=okr_w[okr]))}</span>'
            temp = "" if r.get("target_basis") or target is None else f' <span class="sc-temp">{esc(word("sc_temp"))}</span>'
            bounds = (" / ".join(x for x in (
                (f'{esc(word("sc_floor"))} <span data-ref="floor">{fmt(floor)}</span>' if floor is not None else ""),
                (f'{esc(word("sc_goal"))} <span data-ref="target">{fmt(target)}</span>' if target is not None else "")) if x))
            bullet = bullet_svg(cur, prev, floor, target, higher, scale_max=r.get("max"))
            tgt_tip = T("charts.sc_tip_target", basis=r.get("target_basis") or word("sc_temp"))
            # trend: up to 12 periods, a grey band for the natural limits, the latest point marked (Tufte). Each period is a hover column
            # that names the period, gives the value with k/n and says whether it sits inside its own limits
            keep_n = min(SC_TREND, len(pts))
            trend = series[-keep_n:]
            lim_at = {j: (lo * scale, hi * scale, side) for j, (lo, hi), side in zip(res["idx"], res["limits_i"], res["side_i"])} if lim else {}
            at_hist = [j for j, x in enumerate(hist) if x[0] is not None][-keep_n:]
            limits = [lim_at.get(j) for j in at_hist]
            pt_tips = {}
            say = (lambda x: pc(x, d)) if is_rate else fmt  # a rate keeps its decimals in hover text, as in the cells
            for j, (h_i, v, lm) in enumerate(zip(at_hist, trend, limits)):
                back = len(hist) - 1 - h_i
                kn = hist[h_i][1]
                lines = [periods[len(periods) - 1 - back] if back < len(periods) else T("charts.sc_pt_ago", n=num(back)),
                         say(v) + (f' ({frac_text(kn["k"], kn["n"], approx_of(kn))})' if kn else "")]
                if lm:
                    lines.append(T("charts.paren", a=T("charts.sc_pt_" + (lm[2] or "in")), b=f'{say(lm[0])}{l10n.load()["number"]["range"]}{say(lm[1])}'))
                elif kn and kn["n"] < min_n:
                    lines.append(T("charts.weak_point", m=num(min_n)))
                pt_tips[j] = lines
            svg = spark_band(trend, None, SC_TREND_W, SC_TREND_H, limits if lim else None)
            if svg:
                svg = f'<span class="sc-trendbox" style="width:{SC_TREND_W}px;height:{SC_TREND_H}px">{svg}{hit_cols(pt_tips, len(trend))}</span>'
            trend_tip = (T("charts.sc_trend_tip", n=num(len(trend)), lo=say(lim["lower"] * scale), hi=say(lim["upper"] * scale)) if lim
                         else T("charts.sc_trend_tip_nolim", n=num(len(trend))))
            # data-label names each cell when a narrow card turns the row into a block and the column heads are gone
            cells = "".join(f'<td class="num{" sc-cur" if i == len(vals) - 1 else ""}" data-label="{esc(periods[i])}"{(" title=" + chr(34) + esc(tip_val(v, kn)) + chr(34)) if tip_val(v, kn) else ""}>{show(v, kn)}</td>' for i, (v, kn) in enumerate(vals))
            role_tag = f'<span class="sc-role" data-role="{role}">{esc(role_w[role])}</span>' if role else ""
            name = (f'<span class="sc-code">{esc(r["code"])}</span> ' if r.get("code") else "") + esc(r["name"]) + role_tag
            why = (f'<span class="sc-why" data-ref="param">{esc(r["why"])}</span>' if r.get("why")
                   else f'<span class="sc-why sc-need">{esc(word("sc_need"))}</span>' if need else "")
            html_row = (f'<tr data-status="{status}"{" class=" + chr(34) + "sc-context" + chr(34) if role == "context" else ""}><th scope="row">{name}</th>{cells}'
                        f'<td class="num" data-label="{esc(C["sc_change"])}"{(" title=" + chr(34) + esc(change_tip) + chr(34)) if change_tip else ""}>{change}</td>'
                        f'<td class="sc-signal" data-label="{esc(word("sc_signal"))}" title="{esc(sig_tip)}">{sig}{why}</td>'
                        f'<td class="sc-target" data-label="{esc(word("sc_vs_target"))}" title="{esc(tgt_tip)}">{bullet}<span class="sc-bounds">{bounds}{temp}</span>{tgt}{score}</td>'
                        f'<td class="sc-trendcell" data-label="{esc(word("sc_trend"))}" title="{esc(trend_tip)}">{svg}</td></tr>')
            (context_rows if role == "context" else group_rows).append((0 if status == "bad" else 1 if need or missed else 2, html_row))
        if group_rows:
            main_rows.append(f'<tr class="sc-group"><th colspan="{width}" scope="colgroup">{esc(g["name"])}</th></tr>')
            # Worst first inside an objective: below the floor, then a signal to explain or a missed target, then the rest (the sort keeps the given order otherwise)
            main_rows.extend(row for _, row in sorted(group_rows, key=lambda x: x[0]))
    if context_rows:
        main_rows.append(f'<tr class="sc-group sc-context"><th colspan="{width}" scope="colgroup">{esc(word("sc_context_group"))}</th></tr>')
        main_rows.extend(row for _, row in context_rows)
    head = (f'<th scope="col">{C["sc_metric"]}</th>' + "".join(f'<th scope="col" class="num{" sc-cur" if i == len(periods) - 1 else ""}">{esc(p)}</th>' for i, p in enumerate(periods))
            + f'<th scope="col" class="num">{C["sc_change"]}</th>'
            + "".join(f'<th scope="col">{esc(word(k))}</th>' for k in ("sc_signal", "sc_vs_target", "sc_trend")))
    tally = T("charts.sc_counts", need=num(counts["need"]), bad=num(counts["bad"]), hold=num(counts["hold"]))
    if counts["missed"]:
        tally += T("charts.sc_counts_short", n=num(counts["missed"]))
    body = "\n      ".join(main_rows)
    sig_blob, win_blob = (esc(json.dumps(x, ensure_ascii=False, separators=(",", ":"))) for x in (sigs, windows))
    judge_n = int(spec.get("judge", 1))
    windows_note = (" " + T("charts.sc_judged", judge=num(judge_n)) if judge_n > 1 else "") + ("" if spec.get("baseline") is None else " " + T("charts.sc_limits", base=T("charts.sg_base", n=num(int(spec["baseline"])))))
    return f'''<figure class="chart scorecard" data-base="{"auto" if spec.get("baseline") is None else int(spec["baseline"])}" data-judge="{judge_n}" data-sigs="{sig_blob}" data-windows="{win_blob}">
  <p class="sc-tally">{tally}</p>
  <div class="table-wrap"><table class="scorecard" aria-label="{esc(spec.get("label", C["sc_label"]))}">
    <thead><tr>{head}</tr></thead>
    <tbody>
      {body}
    </tbody>
  </table></div>
  <figcaption class="note" data-ref="param">{T("charts.sc_rule", m=num(min_n))}{windows_note}{" " + T("charts.rare_note") if counts["rare"] else ""}{(" " + T("charts.sc_base", p=esc(periods[base_i]))) if base_i is not None else ""}</figcaption>
</figure>'''


def bullet_svg(cur, prev, floor, target, higher=True, scale_max=None):
    """Few's bullet graph, small: one hue in three intensities (poor, fair, good), the value as a dark bar,
    the target as a tall tick, the previous period as a short grey tick. Lower-is-better reverses the bands."""
    if cur is None or (floor is None and target is None):
        return ""
    top = scale_max or max(x for x in (cur, prev, floor, target) if x is not None) * 1.15 or 1
    x = lambda v: 100 * max(0.0, min(v, top)) / top
    bands = []
    marks = sorted(v for v in (floor, target) if v is not None)
    edges = [0.0] + marks + [top]
    shades = (["b-poor", "b-fair", "b-good"] if higher else ["b-good", "b-fair", "b-poor"])
    if len(marks) == 1:
        shades = (["b-poor", "b-good"] if (higher and floor is not None) or (not higher and target is not None) else ["b-good", "b-poor"])
    for (a, b), cls in zip(zip(edges, edges[1:]), shades):
        bands.append(f'<rect class="{cls}" x="{x(a):.2f}" y="0" width="{max(x(b) - x(a), 0):.2f}" height="12"/>')
    tick = f'<rect class="b-target" x="{x(target) - 0.6:.2f}" y="1" width="1.2" height="10"/>' if target is not None else ""
    ptick = f'<rect class="b-prev" x="{x(prev) - 0.5:.2f}" y="3.5" width="1" height="5"/>' if prev is not None else ""
    bar = f'<rect class="b-value" x="0" y="4.5" width="{x(cur):.2f}" height="3"/>'
    return f'<svg class="sc-bullet" viewBox="0 0 100 12" preserveAspectRatio="none" aria-hidden="true">{"".join(bands)}{bar}{tick}{ptick}</svg>'


SC_TREND = 12                     # periods in a scorecard trend
SC_TREND_W, SC_TREND_H = 132, 36  # its size (px): each of 12 periods keeps an 11px hover column


def spark_band(series, band=None, w=100, h=20, limits=None):
    """A word-sized line: grey band for the natural limits, the latest value as a dot (Tufte).
    band is one (lower, upper) for the whole line. limits gives (lower, upper, side) per point (None for a point left out of the limits):
    the band then follows each point's own limits and a point outside them, one with a side, gets a dot of its own.
    Each point sits in the middle of an equal slot, so hover columns laid over the line match its points."""
    if len(series) < 2:
        return ""
    lims = [(i, lm) for i, lm in enumerate(limits or []) if lm]
    edge = [x for _, lm in lims for x in lm[:2]] + (list(band) if band else [])
    lo_all, hi_all = min(series + edge), max(series + edge)
    span_ = (hi_all - lo_all) or 1
    pad = 3.0 if h > 24 else 2.0
    y = lambda v: h - pad - (h - 2 * pad) * (v - lo_all) / span_
    x = lambda i: w * (i + .5) / len(series)
    xy = [(x(i), y(v)) for i, v in enumerate(series)]
    line = " ".join(f"{a:.1f},{b:.1f}" for a, b in xy)
    shade = ""
    if lims:
        up = [(0.0, y(lims[0][1][1]))] + [(x(i), y(lm[1])) for i, lm in lims] + [(float(w), y(lims[-1][1][1]))]
        down = [(0.0, y(lims[0][1][0]))] + [(x(i), y(lm[0])) for i, lm in lims] + [(float(w), y(lims[-1][1][0]))]
        shade = f'<polygon class="sc-band" points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in up + down[::-1])}"/>'
    elif band:
        shade = f'<rect class="sc-band" x="0" y="{y(band[1]):.1f}" width="{w}" height="{max(y(band[0]) - y(band[1]), 0.5):.1f}"/>'
    out = "".join(f'<path class="sc-trend-out" d="M{xy[i][0]:.1f} {xy[i][1]:.1f}h0.01"/>' for i, lm in lims if lm[2] and i != len(series) - 1)
    return (f'<svg class="sc-trend" viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true">{shade}<polyline points="{line}"/>{out}'
            f'<path class="sc-trend-end" d="M{xy[-1][0]:.1f} {xy[-1][1]:.1f}h0.01"/></svg>')


# ---- Forms that answer one menu question each: signals, pace, cohort, campaigns, portfolio, tree, switch (visual.md section 15) ----

def words(key):
    """A word table of the report language, English when the language has none."""
    return l10n.load()["charts"].get(key) or l10n.load(l10n.DEFAULT)["charts"][key]


def _stop():
    """What ends one sentence and starts the next in the report language."""
    return "。" if l10n.lang().split("-")[0] in ("ja", "zh") else ". "


def _mark(x, y, cls):
    """A round dot that stays round when the SVG stretches: a zero-length line with round caps."""
    return f'<path class="{cls}" d="M{x:.2f} {y:.2f}h0.01"/>'


SG_BIG = 200  # plot height (px) of a metric with a judged special cause, drawn on a row of its own
SG_MID = 160  # plot height (px) of every other metric, two to a row
SG_MIN = 160  # narrowest plot width (px): a phone minus the value axis on the left and the labels on the right


def _spread(ys, gap, lo, hi):
    """Label centers (px, ascending) moved apart so that neighbors keep `gap`, inside lo..hi."""
    out = list(ys)
    for i in range(len(out)):
        out[i] = max(out[i], lo if i == 0 else out[i - 1] + gap)
    for i in range(len(out) - 1, -1, -1):
        out[i] = min(out[i], hi if i == len(out) - 1 else out[i + 1] - gap)
    return out


def _signal_one(r, xs, baseline, judge, min_n, W):
    """One process behaviour chart of the signals grid. Returns (sort key, card html, table row html, tally key, metric key, signal key)."""
    from stats import spc
    higher = None if r.get("neutral") or r.get("changed") else r.get("higher", True)
    is_rate = r.get("pairs") is not None
    d = r.get("decimals", 1)
    unit = r.get("unit", "")
    pts = r["pairs"] if is_rate else r["values"]
    if xs and len(pts) != len(xs):
        raise ValueError(f'{r["name"]}: give one value per "x" label ({len(xs)}), got {len(pts)}')
    tgt = r.get("target")
    if is_rate:
        pairs = [tuple(p) if p else None for p in pts]
        res = spc(pairs=pairs, baseline=baseline, judge=judge, higher=higher, target=None if tgt is None else tgt / 100, min_n=min_n)
        vals = [100 * p[0] / p[1] if p and p[1] else None for p in pairs]
        scale = 100.0
        show = lambda v: pc(v, d)
    else:
        res = spc(values=pts, baseline=baseline, judge=judge, higher=higher, target=tgt, min_n=min_n, count=counted(r, unit))
        vals = [None if v is None else float(v) for v in pts]
        scale = 1.0
        show = lambda v: f"{num(round(v, d))}{us(unit)}"
    idx = res["idx"]
    none_ok = not idx
    if none_ok:
        # No period reaches min_n: the card keeps its hollow dots and says there is nothing to judge, instead of a rate on six people
        idx = [i for i, v in enumerate(vals) if v is not None]
        if not idx:
            raise ValueError(f'{r["name"]}: every value is empty')
    usable = set() if none_ok else set(idx)
    judged = idx[-res["judge_n"]:] if res["judge_n"] else []
    last = idx[-1]
    lim = res["limits_i"]
    seen = [vals[i] for i in idx] + ([x * scale for pair in lim for x in pair] if lim else [])
    lo_v, hi_v = min(seen), max(seen)
    span_ = (hi_v - lo_v) or abs(hi_v) or 1.0
    lo_v, hi_v = lo_v - span_ * .08, hi_v + span_ * .08
    n_pts = len(vals)
    X = lambda i: 100 * (i + .5) / n_pts
    Y = lambda v: 38 - 36 * (min(max(v, lo_v), hi_v) - lo_v) / (hi_v - lo_v)
    marks = []
    # a plain value scale on the left: three to five round gridlines, so the height of a dot reads as a number
    ticks, tick_d = y_ticks(lo_v, hi_v)
    for t in ticks:
        marks.append(f'<line class="sg-tick" x1="0" y1="{Y(t):.2f}" x2="100" y2="{Y(t):.2f}"/>')
    x0 = None
    if judged:
        # the judged window covers the columns of the judged points only: an empty period after them stays plain
        x0, x1 = max(0.0, X(judged[0]) - 50 / n_pts), min(100.0, X(judged[-1]) + 50 / n_pts)
        marks.append(f'<rect class="sg-judge" x="{x0:.2f}" y="0" width="{x1 - x0:.2f}" height="40"/>')
    if lim:
        # the band runs to both edges of the plot at the limits of its first and last point, as limits on a control chart do
        edge = lambda k: [(0.0, lim[0][k])] + [(X(i), ab[k]) for i, ab in zip(idx, lim)] + [(100.0, lim[-1][k])]
        marks.append(f'<polygon class="sg-band" points="{" ".join(f"{x:.2f},{Y(v * scale):.2f}" for x, v in edge(1) + edge(0)[::-1])}"/>')
        marks.append(f'<line class="sg-center" x1="0" y1="{Y(res["center"] * scale):.2f}" x2="100" y2="{Y(res["center"] * scale):.2f}"/>')
    if not none_ok:
        marks.append(f'<polyline class="sg-line" points="{" ".join(f"{X(i):.2f},{Y(vals[i]):.2f}" for i in idx)}"/>')
    near = (lambda v: show(round(v) if not is_rate and abs(v) >= 100 else v))  # a count limit of 3,388.2 reads as 3,388 beside the plot
    name_of = lambda i: str(xs[i] if xs else i + 1)
    spell = lambda i: show(vals[i]) + (f' ({frac_text(pts[i][0], pts[i][1])})' if is_rate else "")
    tips = {i: [name_of(i), T("charts.no_value")] for i, v in enumerate(vals) if v is None}
    for j, i in enumerate([] if none_ok else idx):
        v = vals[i]
        tips[i] = [name_of(i), spell(i)]
        cls = "sg-dot"
        if lim:
            (a, b), side = lim[j], res["side_i"][j]
            tips[i].append(T("charts.paren", a=T("charts.sc_pt_" + (side or "in")), b=f'{near(a * scale)}{l10n.load()["number"]["range"]}{near(b * scale)}'))
            if i in judged and side:
                cls += " out"
        if i in judged:
            tips[i].append(T("charts.sg_judge_tag"))
        if i == last:
            cls += " last"
        marks.append(_mark(X(i), Y(v), cls))
    for i, v in enumerate(vals):
        if v is not None and i not in usable:
            tips[i] = [name_of(i), spell(i), T("charts.weak_point", m=num(min_n))]
            marks.append(_mark(X(i), Y(v), "sg-dot weak"))
            marks.append(_mark(X(i), Y(v), "sg-dot weak-in"))
    when = f' <span class="dim">{esc(xs[last])}</span>' if xs else ""
    value = (ratio_span(pts[last][0], pts[last][1], d, True, unit) if is_rate else f"<b>{show(vals[last])}</b>") + when
    if none_ok:
        value = f'<span class="dim">{esc(T("charts.sg_none", m=num(min_n)))}</span>'
    glyph = {"above": "▲ ", "below": "▼ "}.get(res["side"], "")
    if res["cause"] == "short":
        cause, detail, tkey, order = W["short"], T("charts.sg_short", n=num(res["base_n"])), "short", 4
    elif res["cause"] == "common":
        cause, detail, tkey, order = W["common"], T("charts.sg_in", m=num(res["judge_n"])), "common", 3
    else:
        out_n = res["out_above"] + res["out_below"]
        cause = W["changed"] if r.get("changed") else glyph + W[res["sense"]]
        detail = r["changed"] + _stop() if r.get("changed") else (T("charts.sg_out", m=num(res["judge_n"]), n=num(out_n)) if out_n
                                                                      else sum_text(res) if res["together"]
                                                                      else T("charts.sg_run", n=num(res["run_n"])))
        if higher is None and not r.get("changed"):
            detail = detail.rstrip("。.") + _stop() + T("charts.sg_neutral")
        tkey = res["sense"] if res["sense"] in ("concern", "improvement") else "neutral"
        order = {"concern": 0, "improvement": 1, "neutral": 2}[tkey]
    if lim and last < n_pts - judge:  # no period of the judged window counts, so an earlier one was judged: say so, as the scorecard does
        detail = detail.rstrip("。.") + _stop() + words("sc_sig")["last" if vals[-1] is None else "last_small"].format(m=num(min_n))
    sense = res["sense"] or res["cause"]
    limits = ""
    lim_text = ""
    if lim:
        lo_s, hi_s, c_s = show(res["lower"] * scale), show(res["upper"] * scale), show(res["center"] * scale)
        wrap_ = (lambda t: f'<span data-ref="calc">{t}</span>') if is_rate else (lambda t: t)
        lim_text = T("charts.sg_limits", lo=wrap_(lo_s), hi=wrap_(hi_s), c=wrap_(c_s))
        limits = f'<p class="sg-lim">{lim_text}' + ("" if res["firm"] else " " + esc(W["prov"].format(n=num(res["base_n"])))) + "</p>"
    assure, assure_cell = "", ""
    if res["assurance"]:
        tshow = f'<span data-ref="target">{pc(tgt, 0 if float(tgt).is_integer() else d) if is_rate else show(tgt)}</span>'
        assure_cell = f'<span class="sg-assure" data-assure="{res["assurance"]}">{esc(W[res["assurance"]])}</span> ({T("charts.sc_goal")} {tshow})'
        assure = f'<p class="sg-lim">{assure_cell}</p>'
    weak_n = sum(1 for p in pts if p and p[1] < min_n) if is_rate else 0
    left_out = f'<p class="sg-lim">{esc(T("charts.sg_dropped", n=num(weak_n), m=num(min_n)))}</p>' if weak_n else ""
    said = f'{r["name"]}: {cause}{_stop()}{detail}'
    axis = ""
    if xs:
        # Period names under their own columns: the first judged one, then the last, then the first. On the narrowest plot a name that
        # would run into one already placed is dropped; every name is still in the hover text of its column
        box = lambda i: ((0.0, text_width(xs[i])) if i == 0 else (SG_MIN - text_width(xs[i]), float(SG_MIN)) if i == n_pts - 1
                         else (SG_MIN * X(i) / 100 - text_width(xs[i]) / 2, SG_MIN * X(i) / 100 + text_width(xs[i]) / 2))
        show_x = []
        for i in ([judged[0]] if judged else []) + [n_pts - 1, 0]:
            if i not in show_x and all(box(i)[1] + 8 <= box(j)[0] or box(j)[1] + 8 <= box(i)[0] for j in show_x):
                show_x.append(i)
        cells_ = []
        for i in sorted(show_x):
            a, b = box(i)
            cls_ = ' class="at-start"' if i == 0 or a < 0 else ' class="at-end"' if i == n_pts - 1 or b > SG_MIN else ""
            cells_.append(f'<span{cls_} style="left:{0 if "start" in cls_ else 100 if "end" in cls_ else X(i):.2f}%">{esc(xs[i])}</span>')
        axis = f'<div class="sg-x">{"".join(cells_)}</div>'
    key = str(r.get("metric") or r["name"])
    # A metric with a judged special cause gets a row of its own and a taller plot; the rest share a two-column grid.
    # The limits, the center and the latest value are written beside the plot at their own height, so the picture reads without the text above it.
    size = "big" if tkey in ("concern", "improvement") else "mid"
    H = SG_BIG if size == "big" else SG_MID
    ylab = []
    if lim:
        ylab += [(Y(res["upper"] * scale), T("charts.sg_y_up", v=near(res["upper"] * scale)), ""),
                 (Y(res["center"] * scale), T("charts.sg_y_center", v=near(res["center"] * scale)), ""),
                 (Y(res["lower"] * scale), T("charts.sg_y_low", v=near(res["lower"] * scale)), "")]
    if not none_ok:
        ylab.append((Y(vals[last]), T("charts.sg_y_last", v=show(vals[last])), "last"))
    ylab.sort(key=lambda t: t[0])
    tops = _spread([y / 40 * H for y, _, _ in ylab], 18, 9, H - 9)
    ymarks = "".join(f'<span{f" class={chr(34)}{c}{chr(34)}" if c else ""} style="top:{t - 9:.0f}px" data-ref="axis">{esc(text)}</span>' for t, (_, text, c) in zip(tops, ylab))
    yw = max([text_width(text, 12, c == "last") for _, text, c in ylab] + [40]) + 6
    # a rate carries its sign on every tick; a count leaves its unit to the labels on the right, which keeps the plot wide on a phone
    tshow_ = (lambda v: pc(v, tick_d)) if is_rate else (lambda v: l10n.num(v, tick_d))
    tick_lab = [(Y(t) / 40 * H, tshow_(t)) for t in ticks]
    yl = max([text_width(tx, 12) for _, tx in tick_lab] + [16]) + 4
    left = "".join(f'<span style="top:{y - 9:.0f}px" data-ref="axis">{esc(tx)}</span>' for y, tx in tick_lab)
    # each period's whole column answers the pointer and the keyboard, not only the 9px dot
    hits = hit_cols(tips, n_pts, at=last)
    tag = ""
    if x0 is not None:
        # the name of the judged window starts with the window when it fits there, and ends with it when it does not
        tag_text = T("charts.sg_judge_tag")
        fits_ = SG_MIN * (x1 - x0) / 100 >= text_width(tag_text) + 8
        tag = f'<span class="sg-judge-tag" style="{f"left:{x0:.2f}%" if fits_ else f"right:{100 - x1:.2f}%"}">{esc(tag_text)}</span>'
    fig = (f'<div class="sg-fig" style="--h:{H}px;--yw:{yw:.0f}px;--yl:{yl:.0f}px"><div class="sg-yl" aria-hidden="true">{left}</div><div class="sg-plotbox">'
           f'<svg class="sg-plot" viewBox="0 0 100 40" preserveAspectRatio="none" role="img" aria-label="{esc(said)}">{"".join(marks)}</svg>{tag}{hits}</div>'
           f'<div class="sg-y" aria-hidden="true">{ymarks}</div>{axis}</div>')
    card = (f'<div class="sg sg-{size}" data-metric="{esc(key)}" data-sig="{res["key"]}" data-sense="{sense}" data-plot-h="{H}">'
            f'<div class="sg-head"><p class="sg-name">{esc(r["name"])}</p><p class="sg-value">{value}</p>'
            f'<p class="sg-cause"><b>{esc(cause)}</b> {esc(detail)}</p>{limits}{assure}{left_out}</div>{fig}</div>')
    row = (f'<tr><th scope="row">{esc(r["name"])}</th><td class="num">{value}</td><td>{lim_text or "-"}</td>'
           f'<td>{esc(cause)}{_stop()}{esc(detail)}</td><td>{assure_cell or "-"}</td></tr>')
    return order, card, row, tkey, key, res["key"], r["name"], bool(lim), any(v is not None and i not in usable for i, v in enumerate(vals)), res["kind"]


def signals(spec):
    """Small multiples of process behaviour charts, one per metric, all on one baseline window and one judged window
    (Wheeler; NHS Making Data Count words: common cause, special cause of improvement or concern, and assurance against the target).
    A count that spend buys ("neutral": true) is named an increase or decrease and is never counted as an improvement.
    Cards are ordered worst first. Rates on fewer than min_n are drawn hollow and left out of the line, the scale and the limits.
    A judged special cause (concern, improvement) takes the full width with a 200px plot; a change in volume shares a two-column grid at 160px;
    metrics inside their limits fold under one line when any signal is shown ("fold": false keeps them open)."""
    from stats import MIN_N
    W = words("spc")
    judge = int(spec.get("judge", 1))
    baseline = whole(spec.get("baseline"))
    min_n = spec.get("min_n", MIN_N)
    xs = spec.get("x") or []
    own = next((r["name"] for r in spec["rows"] if "baseline" in r or "judge" in r), None)
    if own is not None:
        raise ValueError(f'{own}: "baseline" and "judge" stand beside "rows" and hold for every metric of a signals chart. Move them there, or give this metric a signals chart of its own')
    sizes = [len(r["values"] if r.get("pairs") is None else r["pairs"]) for r in spec["rows"]]
    made = [_signal_one(r, xs, baseline_of(r["name"], baseline, judge, n, max(sizes)), judge, min_n, W) for r, n in zip(spec["rows"], sizes)]
    tally = {k: sum(1 for m in made if m[3] == k) for k in ("concern", "improvement", "neutral", "common", "short")}
    made_sorted = sorted(enumerate(made), key=lambda t: (t[1][0], t[0]))
    ordered = [m for _, m in made_sorted]
    big = [m for m in ordered if m[3] in ("concern", "improvement")]
    mid = [m for m in ordered if m[3] == "neutral"]
    quiet = [m for m in ordered if m[3] in ("common", "short")]
    fold = bool(spec.get("fold", True) and quiet and (big or mid))
    if not fold:
        mid, quiet = mid + quiet, []
    blocks = []
    if big:
        blocks.append('<div class="sg-list">\n    ' + "\n    ".join(m[1] for m in big) + "\n  </div>")
    if mid:
        blocks.append('<div class="sg-grid">\n    ' + "\n    ".join(m[1] for m in mid) + "\n  </div>")
    if quiet:
        blocks.append(f'<details class="sg-quiet"><summary>{esc(T("charts.sg_quiet", n=num(len(quiet)), names=", ".join(m[6] for m in quiet)))}</summary>'
                      '<div class="sg-grid">\n    ' + "\n    ".join(m[1] for m in quiet) + "\n  </div></details>")
    cards = "\n  ".join(blocks)
    # One key for every plot of the grid, above the first: small multiples share their marks, so the marks are named once
    K = words("sg_k")
    key_items = ([("band", K["band"]), ("center", K["center"])] if any(m[7] for m in made) else []) + [("judge", K["judge"])]
    if any(m[8] for m in made):
        key_items.append(("weak", K["weak"].format(m=num(min_n))))
    key = ('<p class="sg-key">' + "".join(f'<span><i class="k-{k}"></i>{esc(t)}</span>' for k, t in key_items)
           + f'<span class="sg-key-how">{esc(K["hover"])}</span></p>')
    rows = "\n      ".join(m[2] for m in ordered)
    base = "auto" if baseline is None else int(baseline)
    sigs, windows = (esc(json.dumps(x, ensure_ascii=False, separators=(",", ":"))) for x in ({m[4]: m[5] for m in made}, {m[4]: [base, judge, n] for m, n in zip(made, sizes)}))
    base_text = T("charts.sg_base_auto") if baseline is None else T("charts.sg_base", n=num(baseline))
    head = "".join(f'<th scope="col"{" class=" + chr(34) + "num" + chr(34) if i == 1 else ""}>{esc(t)}</th>' for i, t in enumerate(words("sg_cols")))
    return f'''<figure class="chart signals" data-base="{base}" data-judge="{judge}" data-sigs="{sigs}" data-windows="{windows}">
  <p class="sc-tally">{T("charts.sg_tally", concern=num(tally["concern"]), improvement=num(tally["improvement"]), neutral=num(tally["neutral"]), common=num(tally["common"]), short=num(tally["short"]))}</p>
  {key}
  {cards}
  <details class="table-view"><summary>{T("charts.table_view")}</summary>
    <div class="table-wrap"><table>
      <thead><tr>{head}</tr></thead>
      <tbody>
      {rows}
      </tbody>
    </table></div>
  </details>
  <figcaption class="note" data-ref="param">{T("charts.sg_rule", base=base_text, judge=num(judge), m=num(min_n))}{" " + T("charts.rare_note") if any(m[7] and m[9] == "Fisher exact" for m in made) else ""}</figcaption>
</figure>'''


PACE_MIN = 200  # narrowest plot width of the pace chart (px): a phone minus the value axis on the left and the labels on the right


def pace(spec):
    """Progress to a dated target. It always shows the pace needed per period from the latest value (dashed path).
    A trend line and a target-reach call appear only from 8 points up; under that the call is 'hold' (Wheeler, NHS Making Data Count)."""
    from stats import pace as pace_calc, TREND_MIN
    pts = spec["points"]
    unit = spec.get("unit", "")
    is_pct = unit == "%"
    d = spec.get("decimals", 1 if is_pct else 0)
    higher = spec.get("higher", True)
    target, left = spec["target"], int(spec["left"])
    vals = []
    for p in pts:
        if is_pct and p.get("k") is not None and p.get("n"):
            vals.append(100 * p["k"] / p["n"])
        else:
            vals.append(p.get("value"))
    r = pace_calc(vals, target, left, higher)
    show = (lambda v: pc(v, d)) if is_pct else (lambda v: f"{l10n.num(v, d)}{us(unit)}")
    show_t = lambda v: (pc(v, 0) if is_pct else f"{l10n.num(v, 0)}{us(unit)}") if float(v).is_integer() else show(v)
    step = (lambda v: pp(v, d)) if is_pct else (lambda v: f"{l10n.num(v, d, True)}{us(unit)}")
    ref = lambda kind, t: f'<span data-ref="{kind}">{t}</span>' if is_pct else t
    W = words("pace_call")
    n_all = len(pts) + left
    have = [v for v in vals if v is not None]
    seen = have + [target] + ([r["lower"], r["upper"]] if r["forecast"] is not None else [])
    lo_v, hi_v = min(seen), max(seen)
    padv = (hi_v - lo_v) * .12 or abs(hi_v) * .05 or 1
    lo_v, hi_v = (max(0.0, lo_v - padv) if min(seen) >= 0 else lo_v - padv), hi_v + padv
    width, top, plot_h = 300, 20, 132
    base = top + plot_h
    X = lambda i: width * (i + .5) / n_all
    Y = lambda v: base - plot_h * (v - lo_v) / (hi_v - lo_v)
    P = lambda i: 100 * (i + .5) / n_all
    last_i = max(i for i, v in enumerate(vals) if v is not None)
    lv = vals[last_i]
    # value axis: a few round gridlines numbered on the left; the target and the forecast are named on the right at their own height
    ticks, tick_d = y_ticks(lo_v, hi_v)
    yaxis, ygut = y_axis(ticks, Y, lambda t, last_: pc(t, tick_d) if is_pct else l10n.num(t, tick_d))  # the unit is on the target label
    marks = [f'<line class="c-grid" x1="0" y1="{Y(t):.1f}" x2="{width}" y2="{Y(t):.1f}"/>' for t in ticks]
    marks.append(f'<line class="c-ref target" x1="0" y1="{Y(target):.1f}" x2="{width}" y2="{Y(target):.1f}"/>')
    runs = _runs([X(i) for i in range(len(vals))], vals)
    for a, b in zip(runs, runs[1:]):
        # periods without a value: a dotted bridge joins the two measurements beside them and claims nothing in between
        marks.append(f'<line class="c-line gap" x1="{a[-1][0]:.1f}" y1="{Y(a[-1][1]):.1f}" x2="{b[0][0]:.1f}" y2="{Y(b[0][1]):.1f}"/>')
    for run in runs:
        marks.append(f'<polyline class="c-line" points="{" ".join(f"{x:.1f},{Y(v):.1f}" for x, v in run)}"/>')
    if r["call"] != "met":
        marks.append(f'<line class="c-line need" x1="{X(last_i):.1f}" y1="{Y(lv):.1f}" x2="{X(n_all - 1):.1f}" y2="{Y(target):.1f}"/>')
    labels, tips = [], {}
    tip_w = words("pace_tip")
    gap_text = (lambda v: l10n.pp(abs(v), d, False)) if is_pct else (lambda v: f"{l10n.num(abs(v), d)}{us(unit)}")
    vs_target = lambda v: l10n.particles(tip_w["above" if v > target else "below" if v < target else "at"].format(t=show_t(target), d=gap_text(v - target)))
    empty = len(runs) > 1
    for i, v in enumerate(vals):
        p = pts[i]
        if v is None:
            tips[i] = [str(p["x"]), p.get("note", T("charts.no_value"))]  # an empty period says why in its column
            continue
        kn = f' ({frac_text(p["k"], p["n"], approx_of(p))})' if is_pct and p.get("k") is not None and p.get("n") else ""
        tips[i] = [str(p["x"]), show(v) + kn, vs_target(v)]
        labels.append(f'<span class="c-pt{" last" if i == last_i else ""}" style="left:{P(i):.2f}%;top:{Y(v):.1f}px"></span>')
    # the periods still to come answer too: what the dashed path asks of each, and at the target date the target and the forecast
    for i in range(last_i + 1, n_all):
        if i < len(vals):
            continue
        k = i - len(vals) + 1
        tips[i] = [spec["target_x"] if i == n_all - 1 and spec.get("target_x") else T("charts.pace_tip_left", i=num(k), n=num(left))]
        if i == n_all - 1:
            tips[i].append(f'{T("charts.sc_goal")} {show_t(target)}')
        elif r["call"] != "met":
            tips[i].append(T("charts.pace_tip_need", v=show(lv + (target - lv) * (i - last_i) / (n_all - 1 - last_i))))
    edge = lambda p: " at-start" if p < 12 else (" at-end" if p > 88 else "")
    # The path needed leaves the latest point upward (or downward), so its value label sits on the other side of the point
    below = (target >= lv) and Y(lv) + 6 + LABEL_H <= base
    # when the path falls away to the right, the label starts at the point, clear of the line that arrives from the upper left
    lab_edge = " at-start" if target < lv and P(last_i) <= 88 else edge(P(last_i))
    labels.append(f'<span class="c-val{lab_edge}" style="left:{P(last_i):.2f}%;top:{(Y(lv) + 6) if below else max(0.0, Y(lv) - 3 - LABEL_H):.1f}px">{ref("calc", show(lv))}</span>')
    side = [(Y(target), f'{esc(T("charts.sc_goal"))} {ref("target", show_t(target))}', f'{T("charts.sc_goal")} {show_t(target)}', "target")]
    if r["forecast"] is not None:
        xf = X(n_all - 1)
        clamp = lambda v: min(max(Y(v), 0.0), float(base))
        marks.append(f'<line class="c-bandcap" x1="{xf:.1f}" y1="{clamp(r["lower"]):.1f}" x2="{xf:.1f}" y2="{clamp(r["upper"]):.1f}"/>')
        labels.append(f'<span class="c-pt prev" style="left:{P(n_all - 1):.2f}%;top:{Y(r["forecast"]):.1f}px"></span>')
        tips[n_all - 1].append(T("charts.pace_fc_tip", v=show(r["forecast"]), lo=show(r["lower"]), hi=show(r["upper"])))
        fc_text = T("charts.pace_y_fc", v=show(r["forecast"]))
        side.append((Y(r["forecast"]), T("charts.pace_y_fc", v=ref("calc", show(r["forecast"]))), fc_text, "fc"))
    side.sort(key=lambda t: t[0])
    tops = _spread([y for y, _, _, _ in side], LABEL_H + 2, LABEL_H / 2, base - LABEL_H / 2)
    refs = "".join(f'<span class="c-reflabel {cls}" style="top:{t - LABEL_H / 2:.1f}px">{html_}</span>' for t, (_, html_, _, cls) in zip(tops, side))
    ref_gut = max(text_width(plain) for _, _, plain, _ in side) + 6
    call = r["call"]
    if call == "hold":
        call_text, why = W["hold"].format(n=num(r["points"])), T("charts.pace_hold", m=num(TREND_MIN))
    elif call == "met":
        call_text, why = W["met"], ""
    else:
        call_text = W[call]
        why = T("charts.pace_fc", v=ref("calc", show(r["forecast"])), lo=ref("calc", show(r["lower"])), hi=ref("calc", show(r["upper"])), x=esc(spec.get("target_x", "")),
                lv=f'<span data-ref="level">{pc(95, 0)}</span>')
    facts = []
    if call != "met":
        facts.append((T("charts.pace_need"), T("charts.pace_need_v", v=ref("calc", step(r["need"])), n=num(left))))
        if r["seen"]:
            facts.append((T("charts.pace_seen"), ref("calc", f'{step(r["seen"][0])} {l10n.load()["number"].get("range_signed", "~").strip() or "~"} {step(r["seen"][1])}')))
    facts.append((T("charts.sc_goal"), f'{ref("target", show_t(target))}' + (f', {esc(spec["target_x"])}' if spec.get("target_x") else "") + (f' ({esc(spec["target_basis"])})' if spec.get("target_basis") else f' ({esc(T("charts.pace_assumed"))})')))
    dl = "".join(f"<dt>{esc(a)}</dt><dd>{b}</dd>" for a, b in facts)
    rows = "".join(f'<tr><th scope="row">{esc(p["x"])}</th><td class="num">{"-" if v is None else ref("calc", show(v))}</td></tr>' for p, v in zip(pts, vals))
    said = f'{spec.get("label", "")}: ' + ", ".join(f'{p["x"]} {show(v)}' for p, v in zip(pts, vals) if v is not None) + f', {T("charts.sc_goal")} {show(target)}. {call_text}'
    # every mark of the plot is named once under it; an entry never breaks away from its swatch
    key_of = lambda cls, text: f'<span class="k"><i class="{cls}"></i>{text}</span>'
    key = ('<p class="line-key">' + key_of("k-ma", esc(T("charts.value")))
           + (key_of("k-need", esc(T("charts.pace_path"))) if call != "met" else "")
           + (key_of("k-gap", esc(T("charts.pace_gap_key"))) if empty else "")
           + (key_of("k-prev", esc(T("charts.pace_fc_key")))
              + key_of("k-fcband", T("charts.pace_fc_band", lv=f'<span data-ref="level">{pc(95, 0)}</span>')) if r["forecast"] is not None else "")
           + "</p>")
    floor_note = f'<p class="c-axisnote">{T("charts.axis_from", v=f"<span data-ref={chr(34)}axis{chr(34)}>{show(lo_v)}</span>")}</p>' if lo_v > 0 else ""
    metric = f' data-metric="{esc(spec["metric"])}"' if spec.get("metric") else ""
    # On the narrowest plot the name of the target date can run into the name of the latest period: it then takes a row of its own.
    # The name of the first period shows only when it stays clear of the latest one
    x_two = bool(spec.get("target_x")) and PACE_MIN * P(last_i) / 100 + text_width(pts[last_i]["x"]) / 2 + 8 > PACE_MIN - text_width(spec["target_x"])
    x_first = bool(last_i) and P(last_i) >= 12 and text_width(pts[0]["x"]) + 8 <= PACE_MIN * P(last_i) / 100 - text_width(pts[last_i]["x"]) / 2
    return f'''<figure class="chart pace" data-pace="{call}" data-points="{r["points"]}"{metric}>
  <p class="pace-call" data-call="{call}"><b>{esc(call_text)}</b> {why}</p>
  <div class="bars-body pace-body" role="img" aria-label="{esc(said)}" style="--yl:{ygut:.0f}px">
    <div class="bars-plot" style="height:{base}px">
      <svg class="bars-marks" viewBox="0 0 {width} {base}" preserveAspectRatio="none" aria-hidden="true">{"".join(marks)}</svg>
      {yaxis}{"".join(labels)}{hit_cols(tips, n_all, at=last_i)}
    </div>
    <div class="bars-refs" style="min-width:{ref_gut:.0f}px">{refs}</div>
    <div class="pace-x"{' style="height:36px"' if x_two else ""}>{f'<span class="at-start" style="left:0">{esc(pts[0]["x"])}</span>' if x_first else ""}<span{' class="at-start"' if P(last_i) < 12 else ""} style="left:{P(last_i):.2f}%">{esc(pts[last_i]["x"])}</span><span class="at-end" style="left:100%{";top:21px" if x_two else ""}">{esc(spec.get("target_x", ""))}</span></div>
  </div>
  {key}{floor_note}
  <dl class="facts pace-facts">{dl}</dl>
  <details class="table-view"><summary>{T("charts.table_view")}</summary>
    <div class="table-wrap"><table>
      <tr><th scope="col">{T("charts.period")}</th><th scope="col" class="num">{T("charts.value")}</th></tr>
      {rows}
    </table></div>
  </details>
</figure>'''


def cohort(spec):
    """Cohort table: one row per cohort, one column per age (D1, D7, week 2). A cell is k of the cohort's n.
    A cell whose window has not closed is left empty and says so; a cohort under min_n keeps its numbers but gets no tint and no call.
    With "key" and "floor", the last column judges that age against the floor by where the whole interval sits."""
    from stats import MIN_N
    ages, rows = spec["ages"], spec["rows"]
    min_n = spec.get("min_n", MIN_N)
    d = spec.get("decimals", 1)
    unit = spec.get("unit", "")
    floor, key = spec.get("floor"), spec.get("key")
    if key is not None and key not in ages:
        raise ValueError(f'"key" must be one of "ages": {key}')
    W = words("co_call")
    top = spec.get("max") or max([100 * k / r["n"] for r in rows if r["n"] >= min_n for k in r["k"] if k is not None] + [floor or 0, 1e-9])
    body = []
    for r in rows:
        if len(r["k"]) != len(ages):
            raise ValueError(f'{r["name"]}: "k" needs one count per age ({len(ages)}); use null for an age whose window is still open')
        if r["n"] <= 0 or any(k is not None and not 0 <= k <= r["n"] for k in r["k"]):
            raise ValueError(f'{r["name"]}: each count must be between 0 and the cohort size n')
        small = r["n"] < min_n
        cells = []
        for a, k in zip(ages, r["k"]):
            if k is None:
                cells.append(f'<td class="num co-open" data-label="{esc(a)}" title="{esc(T("charts.co_open_tip"))}"><span class="dim">{esc(T("charts.co_open"))}</span></td>')
                continue
            lo, hi = wilson(k, r["n"])
            p = 100 * k / r["n"]
            tip = T("charts.sc_tip_val", k=num(k), n=num(r["n"]), ci=rng(100 * lo, 100 * hi, "%", d))
            tint = "" if small else f' style="--v:{min(1.0, p / top):.3f}"'
            cells.append(f'<td class="num co-cell{" weak" if small else ""}" data-label="{esc(a)}"{tint} title="{esc(tip)}">{ratio_span(k, r["n"], d, False)}</td>')
        call = ""
        if key is not None and floor is not None:
            k = r["k"][ages.index(key)]
            if k is None:
                ck = "open"
            elif small:
                ck = "small"
            else:
                lo, hi = wilson(k, r["n"])
                ck = "below" if 100 * hi < floor else "above" if 100 * lo >= floor else "unclear"
            call = f'<td data-label="{esc(T("charts.co_vs_floor", a=key))}"><span class="co-call" data-call="{ck}">{esc(W[ck].format(n=num(r["n"]), m=num(min_n)))}</span></td>'
        note = f'<span class="row-note">{esc(r["note"])}</span>' if r.get("note") else ""
        body.append(f'<tr><th scope="row">{esc(r["name"])}{note}</th><td class="num" data-label="{esc(T("charts.co_size"))}">{num(r["n"])}{esc(us(unit))}</td>{"".join(cells)}{call}</tr>')
    head = (f'<th scope="col">{esc(spec.get("cohort_label", T("charts.co_cohort")))}</th><th scope="col" class="num">{esc(T("charts.co_size"))}</th>'
            + "".join(f'<th scope="col" class="num">{esc(a)}</th>' for a in ages)
            + (f'<th scope="col">{T("charts.co_vs_floor", a=esc(key))} <span data-ref="floor">{pc(floor, 0 if float(floor).is_integer() else d)}</span></th>' if key is not None and floor is not None else ""))
    metric = f' data-metric="{esc(spec["metric"])}"' if spec.get("metric") else ""
    rows_html = "\n      ".join(body)
    return f'''<figure class="chart cohort"{metric}>
  <div class="table-wrap"><table class="cohort-table" aria-label="{esc(spec.get("label", T("charts.co_label")))}">
    <thead><tr>{head}</tr></thead>
    <tbody>
      {rows_html}
    </tbody>
  </table></div>
  <figcaption class="note" data-ref="param">{T("charts.co_rule", m=num(min_n))}</figcaption>
</figure>'''


def campaigns(spec):
    """One row per campaign: the first-stage rate with its interval, reuse of that campaign's own sign-up cohort,
    spend, cost per result and cost per retained user, and a call set by rule, never by hand.
    The rule keeps two holds: without spend there is no scale-up or cut call, and without a per-campaign cohort the reuse cell stays empty with the reason."""
    from stats import MIN_N, poisson_ci
    rows = spec["rows"]
    d = spec.get("decimals", 1)
    unit, den_unit = spec.get("unit", ""), spec.get("den_unit", "")
    result = spec.get("result") or {}  # the result the goal is set on, when it is not the first stage
    goal = result.get("goal")
    reuse = spec.get("reuse") or {}
    bar = "floor" if reuse.get("floor") is not None or reuse.get("goal") is None else "goal"
    floor, min_n = reuse.get(bar), spec.get("min_n", MIN_N)
    cap = spec.get("max_cost")
    cur = spec.get("currency", "")
    W, Y_ = words("cp_call"), words("cp_why")
    unit_c = spec.get("currency_unit", (" " + cur) if cur else "")
    money = lambda v: f"{num(round(v))}{esc(unit_c)}"  # exact amounts: a short form such as "20k" would hide the difference the call rests on
    if spec.get("sort", True):
        # With a cost goal the order is the cheapest result first; rows without spend or results come last
        by_cost = lambda r: r["spend"] / r["results"] if r.get("spend") is not None and r.get("results") else math.inf
        rows = sorted(rows, key=by_cost if result else lambda r: -(r["k"] / r["n"] if r.get("n") else 0))
    calc = [tuple(100 * x for x in (r["k"] / r["n"],) + wilson(r["k"], r["n"])) for r in rows]
    mx = spec.get("max") or max(c[2] for c in calc) * 1.08
    pos = lambda v: 100 * min(max(v, 0), mx) / mx
    tags, cmp_note = compare_rows(dict(spec, compare=spec.get("compare", "rest")), rows)
    spend_n = sum(1 for r in rows if r.get("spend") is not None)
    coh_n = sum(1 for r in rows if r.get("cohort"))
    body, calls = [], {}
    for i, (r, (p, lo, hi)) in enumerate(zip(rows, calc)):
        desc = f'{r["name"]}: {pc(p, d)}, {l10n.ci_label()} {rng(lo, hi, "%", d)}'
        svg = (f'<svg class="iv" viewBox="0 0 100 24" preserveAspectRatio="none" role="img" aria-label="{esc(desc)}">'
               f'<line class="c-whisker" x1="{pos(lo):.2f}" y1="12" x2="{pos(hi):.2f}" y2="12"/>'
               f'<path class="c-ring" d="M{pos(p):.2f} 12h0.01"/><path class="c-dot" d="M{pos(p):.2f} 12h0.01"/></svg>')
        rate = (f'<span class="ratio" data-k="{r["k"]}" data-n="{r["n"]}"><b>{pc(p, d)}</b> ({num(r["k"])}{esc(us(unit))}/{num(r["n"])}{esc(us(den_unit))})'
                f'<span class="ci">{l10n.ci_label()} {rng(lo, hi, "%", d)}</span></span>{tags[i]}')
        co, spend = r.get("cohort"), r.get("spend")
        why_n = ""
        if co:
            if co["n"] <= 0 or not 0 <= co["k"] <= co["n"]:
                raise ValueError(f'{r["name"]}: the cohort needs 0 <= k <= n and n > 0')
            clo, chi = (100 * x for x in wilson(co["k"], co["n"]))
            reuse_cell = (ratio_span(co["k"], co["n"], d, True, unit) + f'<span class="ci" data-ref="ci">{l10n.ci_label()} {rng(clo, chi, "%", d)}'
                          + (", " + T("charts.rule3_upper", v=pc(300 / co["n"], d)) if co["k"] == 0 else "") + "</span>")
        else:
            reuse_cell = f'<span class="cp-none">{esc(T("charts.cp_no_cohort"))}</span>'
        spend_cell = money(spend) if spend is not None else f'<span class="cp-none">{esc(T("charts.cp_no_spend"))}</span>'
        res_n = r.get("results", r["k"]) if result else r["k"]
        cpa = money(spend / res_n) if spend is not None and res_n else "-"
        cost_lo = cost_hi = None
        if result and spend is not None:
            few, many = poisson_ci(res_n)
            cost_lo, cost_hi = spend / many, spend / few if res_n else math.inf
            span_t = esc(rng(cost_lo, cost_hi, unit_c, 0)) if res_n else T("charts.cp_at_least", v=money(cost_lo))
            cpa = f'<b>{cpa}</b><span class="ci" data-ref="ci">{(l10n.ci_label() + " ") if res_n else ""}{span_t}</span>'
        # Cost per retained user needs spend and people of the same weeks, and the newest spend never has a closed cohort. With the cohort's
        # own spend it is that spend over the retained; without it, today's cost per result divided by the cohort's rate (the same value when the weeks match)
        kept_cost = None
        if co and co["k"]:
            if co.get("spend") is not None:
                kept_cost = co["spend"] / co["k"]
            elif spend is not None and res_n:
                kept_cost = spend / res_n * co["n"] / co["k"]
        cpr = money(kept_cost) if kept_cost is not None else "-"
        if spend is None:
            call, why = "hold", "no_spend"
        elif goal and cost_lo > goal:
            call, why = "cut", "cost_over"  # decided by cost alone, so it does not wait for the cohort
        elif not co:
            call, why = "hold", "no_cohort"
        elif co["n"] < min_n:
            call, why, why_n = "hold", "small", num(co["n"])
        elif floor is None:
            call, why = "hold", "no_floor"
        elif chi < floor:
            call, why = "cut", "below"
        elif clo >= floor:
            if goal and cost_hi > goal:
                call, why = "keep", "cost_span"
            elif goal and cap is None:
                call, why = "scale", "cost_ok"
            elif cap is None:
                call, why = "keep", "no_cap"
            elif kept_cost is not None and kept_cost <= cap:
                call, why = "scale", "ok"
            else:
                call, why = "keep", "over_cap"
        else:
            call, why = "keep", "straddle"
        calls[call] = calls.get(call, 0) + 1
        coh_n += why == "cost_over" and not co  # already called on cost, so nothing waits for its cohort
        body.append(f'''<tr data-call="{call}"{f' data-why="{why}"' if why.startswith("cost") else ""}>
        <th scope="row">{esc(r["name"])}{f'<span class="row-note">{esc(r["note"])}</span>' if r.get("note") else ""}</th>
        <td class="plot" title="{esc(desc)}">{svg}</td>
        <td class="num">{rate}</td>
        <td class="num">{reuse_cell}</td>
        <td class="num">{spend_cell}</td>
        <td class="num">{cpa}</td>
        <td class="num">{cpr}</td>
        <td><span class="cp-call" data-call="{call}">{esc(W[call])}</span><span class="row-note">{esc(Y_[why].format(n=why_n, m=num(min_n)))}</span></td>
      </tr>''')
    cols = words("cp_cols")
    stage = spec.get("stage", cols[1])
    reuse_h = esc(reuse.get("label", cols[2])) + (f' ({esc(T("charts.sc_floor" if bar == "floor" else "charts.sc_goal"))} <span data-ref="{"floor" if bar == "floor" else "target"}">{pc(floor, 0 if float(floor).is_integer() else d)}</span>)' if floor is not None else "")
    head = (f'<th scope="col">{esc(cols[0])}</th><th scope="col">{esc(stage)}</th><th scope="col" class="num"></th><th scope="col" class="num">{reuse_h}</th>'
            + "".join(f'<th scope="col" class="num">{c}</th>' for c in (esc(cols[3]), esc(result.get("label", cols[4])) + (f' ({esc(T("charts.sc_goal"))} <span data-ref="target">{money(goal)}</span>)' if goal else ""), esc(cols[5]))) + f'<th scope="col">{esc(cols[6])}</th>')
    state = lambda n: "none" if n == 0 else "all" if n == len(rows) else "some"
    holds = []
    if spend_n < len(rows):
        holds.append(T("charts.cp_hold_spend", n=num(len(rows) - spend_n)))
    if coh_n < len(rows):
        holds.append(T("charts.cp_hold_cohort", n=num(len(rows) - coh_n)))
    hold_p = f'\n  <p class="cp-holds"><b>{esc(T("charts.cp_holds"))}</b> {" ".join(esc(h) for h in holds)}</p>' if holds else ""
    cap_text = money(cap) if cap is not None else T("charts.cp_no_cap")
    tally = T("charts.cp_tally", scale=num(calls.get("scale", 0)), keep=num(calls.get("keep", 0)), cut=num(calls.get("cut", 0)), hold=num(calls.get("hold", 0)))
    body_html = "\n      ".join(body)
    return f'''<figure class="chart campaigns" data-spend="{state(spend_n)}" data-cohort="{state(coh_n)}">
  <p class="sc-tally">{tally}</p>{hold_p}
  <div class="table-wrap"><table class="campaign-table" aria-label="{esc(spec.get("label", T("charts.cp_label")))}">
    <thead><tr>{head}</tr></thead>
    <tbody>
      {body_html}
    </tbody>
  </table></div>
  <details><summary>{esc(T("charts.cp_rule_title"))}</summary>{cmp_note}<p data-ref="param">{T("charts.cp_rule", m=num(min_n), cap=esc(cap_text))}{(" " + T("charts.cp_rule_goal")) if goal else ""}</p></details>
</figure>'''


def portfolio(spec):
    """Experiment portfolio: one row per experiment with its hypothesis, goal metric, pass rule, the sample it needs and its state.
    A cell that was never written says so, and the count of empty cells and overdue calls heads the table (Kohavi: the rule comes before the data)."""
    from stats import size_two
    W, S = words("pf_cols"), words("pf_state")
    weekly_all = spec.get("weekly")
    body, missing, overdue = [], 0, 0
    miss = f'<span class="pf-miss">{esc(T("charts.pf_missing"))}</span>'
    for r in spec["rows"]:
        cells = []
        for key in ("hypothesis", "goal", "rule"):
            if r.get(key):
                cells.append(f"<td>{esc(r[key])}</td>")
            else:
                missing += 1
                cells.append(f"<td>{miss}</td>")
        need_cell = miss
        base, mde = r.get("base"), r.get("mde")
        if base is not None and mde:
            p1 = base / 100
            n_arm = math.ceil(size_two(p1, min(.999, p1 + mde / 100)))
            weekly = r.get("weekly", weekly_all)
            weeks = f', {T("charts.pf_weeks", n=num(math.ceil(2 * n_arm / weekly)))}' if weekly else ""
            need_cell = (f'{T("charts.pf_per_arm", n=num(n_arm))}{weeks}<span class="row-note">'
                         f'{T("charts.pf_from", base=f"<span data-ref=" + chr(34) + "param" + chr(34) + ">" + pc(base, 1) + "</span>", mde=f"<span data-ref=" + chr(34) + "param" + chr(34) + ">" + pp(mde, 1) + "</span>")}</span>')
        else:
            missing += 1
        state = r.get("state", "planned")
        if state not in S:
            raise ValueError(f'{r["name"]}: "state" is one of {", ".join(S)}')
        overdue += state == "overdue"
        when = f' <span class="dim">{esc(r["due"])}</span>' if r.get("due") else ""
        result = f'<span class="row-note">{esc(r["result"])}</span>' if r.get("result") else ""
        body.append(f'<tr data-state="{state}"><th scope="row">{esc(r["name"])}</th>{"".join(cells)}<td>{need_cell}</td>'
                    f'<td><span class="pf-state" data-state="{state}">{esc(S[state])}</span>{when}{result}</td></tr>')
    head = "".join(f'<th scope="col">{esc(c)}</th>' for c in W)
    body_html = "\n      ".join(body)
    return f'''<figure class="chart portfolio" data-missing="{missing}" data-overdue="{overdue}">
  <p class="sc-tally">{T("charts.pf_tally", n=num(len(spec["rows"])), missing=num(missing), overdue=num(overdue))}</p>
  <div class="table-wrap"><table class="portfolio-table" aria-label="{esc(spec.get("label", T("charts.pf_label")))}">
    <thead><tr>{head}</tr></thead>
    <tbody>
      {body_html}
    </tbody>
  </table></div>
  <figcaption class="note" data-ref="param">{T("charts.pf_rule")}</figcaption>
</figure>'''


def tree(spec):
    """Metric tree as a chain on one cohort: a start count, then each input as a rate of the step before it.
    Every node is compared with the previous cohort, with the difference interval, and with all values above zero the change of the outcome
    is split into each input's share (log shares, which add up). Nodes from another cohort are refused unless "detached": true says so."""
    nodes = spec["nodes"]
    d = spec.get("decimals", 1)
    rows, prev_node, logs, weakest = [], None, [], None
    for i, nd in enumerate(nodes):
        is_rate = nd.get("k") is not None and nd.get("n") is not None
        if is_rate and prev_node is not None and not nd.get("detached"):
            before = prev_node.get("k", prev_node.get("value"))
            if before is not None and before != nd["n"]:
                raise ValueError(f'{nd["name"]}: its denominator {nd["n"]} is not the count of the step before it ({before}). '
                                 f'A tree multiplies inputs of one cohort; mark another cohort with "detached": true')
        unit = nd.get("unit", "")
        prev = nd.get("prev")
        change, share = "-", None
        if is_rate:
            cur_html = ratio_span(nd["k"], nd["n"], d, True, unit)
            cur_v = nd["k"] / nd["n"]
            if isinstance(prev, (list, tuple)) and len(prev) == 2 and prev[1]:
                lo, hi = newcombe(prev[0], prev[1], nd["k"], nd["n"])
                prev_html = ratio_span(prev[0], prev[1], d, True, unit)
                unclear = lo <= 0 <= hi
                change = (f'<span class="delta" data-from="{100 * prev[0] / prev[1]:.6g}" data-to="{100 * cur_v:.6g}">{pp(100 * cur_v - 100 * prev[0] / prev[1], d)}</span>'
                          f'<span class="ci" data-ref="ci" data-dci="{prev[0]}/{prev[1]}>{nd["k"]}/{nd["n"]}">{rng(100 * lo, 100 * hi, "%p", d, True)}</span>'
                          f'<span class="iv-cmp" data-cmp="{"unclear" if unclear else "up" if lo > 0 else "down"}">{esc(words("cmp")["unclear" if unclear else "up" if lo > 0 else "down"])}</span>')
                prev_v = prev[0] / prev[1]
            else:
                prev_html, prev_v = "-", None
        else:
            cur_v = nd["value"]
            cur_html = f'{num(cur_v)}{esc(us(unit))}'
            prev_v = prev if isinstance(prev, (int, float)) else None
            prev_html = f'{num(prev_v)}{esc(us(unit))}' if prev_v is not None else "-"
            if prev_v is not None:
                change = f'{l10n.num(cur_v - prev_v, 0, True)}{esc(us(unit))}'
        logs.append(math.log(cur_v / prev_v) if cur_v and prev_v and cur_v > 0 and prev_v > 0 else None)
        note = f'<span class="row-note">{esc(nd["note"])}</span>' if nd.get("note") else ""
        role = f'<span class="sc-role">{esc(words("tree_role")["start" if i == 0 else "input"])}</span>'
        rows.append([nd, f'<th scope="row">{esc(nd["name"])}{role}{note}</th><td class="num">{cur_html}</td><td class="num">{prev_html}</td><td class="num">{change}</td>'])
        if is_rate and nd.get("floor") is not None:
            lo, hi = wilson(nd["k"], nd["n"])
            if 100 * hi < nd["floor"] and weakest is None:
                weakest = i
        prev_node = nd
    total = sum(x for x in logs if x is not None) if all(x is not None for x in logs) else None
    out = []
    for i, (nd, cells) in enumerate(rows):
        if total:
            share = 100 * logs[i] / total
            bar = f'<td class="barcell">{hbar(min(100.0, abs(share)), "c-bar" + (" muted" if share < 0 else ""))}</td><td class="num">{l10n.num(share, 0, True)}</td>'
        else:
            bar = '<td class="barcell"></td><td class="num">-</td>'
        cls = ' class="worst"' if i == weakest else ""
        flag = f'<span class="row-note">{T("charts.tree_weak", f=f"<span data-ref=" + chr(34) + "floor" + chr(34) + ">" + pc(nd["floor"], 0) + "</span>")}</span>' if i == weakest else ""
        out.append(f"<tr{cls}>{cells.replace('</th>', flag + '</th>', 1)}{bar}</tr>")
    north = spec.get("north")
    north_p = ""
    if north:
        nv = f'{num(north["value"])}{esc(us(north.get("unit", "")))}'
        pv = f', {T("charts.tree_prev")} {num(north["prev"])}{esc(us(north.get("unit", "")))}' if north.get("prev") is not None else ""
        north_p = f'<p class="tree-north"><span class="sc-role" data-role="north_star">{esc(words("sc_role")["north_star"])}</span> <b>{esc(north["name"])} {nv}</b>{pv}</p>\n  '
    cols = words("tree_cols")
    head = "".join(f'<th scope="col"{" class=" + chr(34) + "num" + chr(34) if 0 < j < 4 or j == 5 else ""}>{esc(c)}</th>' for j, c in enumerate(cols))
    why = T("charts.tree_share_ok") if total else T("charts.tree_share_none")
    body_html = "\n      ".join(out)
    return f'''<figure class="chart tree funnel" data-cohort="{esc(spec.get("cohort", ""))}">
  {north_p}<table class="rows" aria-label="{esc(spec.get("label", T("charts.tree_label")))}">
    <thead><tr>{head}</tr></thead>
    <tbody>
      {body_html}
    </tbody>
  </table>
  <figcaption class="note" data-ref="param">{T("charts.tree_rule", cohort=esc(spec.get("cohort", "")), prev=esc(spec.get("prev_cohort", "")))} {why}</figcaption>
</figure>'''


_switch_n = [0]


# ---- Where people leave, and how segments differ: funnel forms, step change, leavers, small funnels, step table, opportunity (visual.md section 15) ----

FUNNEL_FORMS = ("bars", "trapezoid", "flow")
SEG_MIN_N = 100   # a segment needs this many at its first step to get a small funnel or to be called the best
STEP_MIN_N = 30   # a step conversion on fewer than this many is left empty


def _claim(out, claim):
    """Puts the claim a chart computes from its own numbers on the figure. fill.py writes it into an <h3 data-claim> above the chart,
    and the checker holds that title to it."""
    return out.replace("<figure", f'<figure data-claim="{esc(claim)}"', 1) if claim else out


def _unit_changes(a, b):
    a, b = str(a or "").strip(), str(b or "").strip()
    return bool(a and b and a != b)


def _pair(a, b):
    """A step transition named without an arrow: 'Visit to Sign-up'."""
    return T("charts.step_pair", a=a, b=b)


def _level(m):
    """Confidence level of one of m comparisons made in the same chart (Bonferroni)."""
    return 1 - .05 / max(1, m)


def _lv(level, wrap=True):
    """A confidence level as shown: 95% or 98.75%. In running text it is marked as a level so the checker does not read it as a rate."""
    v = round(100 * level, 6)
    text = pc(v, 0 if float(v).is_integer() else 2)
    return f'<span data-ref="level">{text}</span>' if wrap else text


def _funnel_rows(spec):
    """Attached steps of a funnel with what each keeps: name, unit, v, before (count of the step before), unit_change, worst."""
    worst, _ = worst_step(spec["steps"])
    rows = []
    for i, s in enumerate(spec["steps"]):
        if s.get("detached"):
            continue
        unit = s.get("unit", spec.get("unit", ""))
        prev = rows[-1] if rows else None
        rows.append({"name": s["name"], "unit": unit, "v": s["value"], "before": prev["v"] if prev else None,
                     "unit_change": bool(prev) and _unit_changes(prev["unit"], unit), "worst": i == worst, "open": s.get("open"), "note": s.get("note")})
    if not rows or max(r["v"] for r in rows) <= 0:
        raise ValueError("a funnel needs at least one attached step with a count above 0")
    return rows


def _funnel_claim(spec):
    rows = _funnel_rows(spec)
    w = next((r for r in rows if r["worst"]), None)
    if w is None or w["before"] is None or w["before"] - w["v"] <= 0:
        return ""
    before = rows[rows.index(w) - 1]
    lost = num(w["before"] - w["v"]) + ("" if w["unit_change"] else esc(us(w["unit"])))
    return T("charts.cl_funnel", step=esc(_pair(before["name"], w["name"])), n=lost)


def _funnel_notes(r, lost):
    notes = [t for t in (r["note"], T("charts.worst_step", n=num(lost)) if r["worst"] else "",
                         T("charts.fv_unit") if r["unit_change"] else "", T("charts.step_open") if r["open"] else "") if t]
    return f'<span class="row-note">{esc(", ".join(notes))}</span>' if notes else ""


def _kept_cell(r):
    """Share of the step before that came through. A step larger than the one before it has no share."""
    if r["before"] is None:
        return f'<span class="dim">{T("charts.start")}</span>'
    if r["v"] > r["before"]:
        return f'<span class="dim">{esc(T("charts.fv_unit"))}</span>'
    return ratio_span(r["v"], r["before"], 1, True, "")


def _lost_cell(r):
    if r["before"] is None:
        return ""
    if r["v"] > r["before"]:
        return f'<span class="dim">{esc(T("charts.fv_unit"))}</span>'
    return l10n.num(-(r["before"] - r["v"]), 0) if r["before"] > r["v"] else "0"


def _funnel_trapezoid(spec):
    """Funnel as stacked trapezoids. The width of every edge is the count itself over the largest count: no square roots, no minimum width,
    so a step with a tenth of the people is a tenth as wide (Tufte's lie factor of 1). A hairline keeps a very small step visible.
    It carries the numbers and hover text of the bars: the count, what each step keeps of the step before and of the first step, and what it lost.
    A detached step (another cohort) sits under the stack as its own centered box: the cohort outlined, the part that came through filled."""
    rows = _funnel_rows(spec)
    top = max(r["v"] for r in rows)
    first = rows[0]["v"]
    attached = iter(rows)
    out, i = [], -1
    for s in spec["steps"]:
        if s.get("detached"):
            unit = s.get("unit", spec.get("unit", ""))
            v, of = s["value"], s.get("of", 0)
            g, f = max(50 * of / top, .75) if top else 0, 50 * v / top if top else 0
            shape = (f'<svg class="fv-shape" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true">'
                     f'<rect class="fv-ghost" x="{50 - g:.3f}" y="1" width="{2 * g:.3f}" height="8"/>'
                     f'<rect x="{50 - f:.3f}" y="1" width="{2 * f:.3f}" height="8"/><title>' + esc(s["name"] + f" {num(v)}/{num(of)}{us(unit)}") + '</title></svg>')
            note = f'<span class="row-note">{esc(s["note"])}</span>' if s.get("note") else ""
            kept = (f'<span title="{esc(T("charts.funnel_tip", v=num(v), prev=num(of), lost=num(max(of - v, 0))))}">' + ratio_span(v, of, 1, True, "") + "</span>") if of else ""
            out.append(f'''<tr class="detached" data-v="{raw(v)}">
        <th scope="row">{esc(s["name"])}{note}</th>
        <td class="num">{num(v)}{esc(us(unit))} <span class="dim">/ {num(of)}{esc(us(unit))}</span></td>
        <td class="plot">{shape}</td>
        <td class="num" data-label="{T("charts.vs_prev_step")}">{kept}</td>
        <td class="num" data-label="{T("charts.vs_first_step")}"><span class="dim">{T("charts.other_cohort")}</span></td>
        <td class="num" data-lost="1" data-label="{T("charts.fv_lost")}">{l10n.num(-(of - v), 0) if of > v else "0"}</td>
      </tr>''')
            continue
        r = next(attached)
        i += 1
        nxt = rows[i + 1] if i + 1 < len(rows) else None
        a = 50 * r["v"] / top
        b = 50 * nxt["v"] / top if nxt and nxt["v"] <= r["v"] else a
        lost = (r["before"] - r["v"]) if r["before"] is not None else 0
        tip = f'{r["name"]} {num(r["v"])}{us(r["unit"])}'
        shape = (f'<svg class="fv-shape" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true">'
                 f'<polygon points="{50 - a:.3f},0 {50 + a:.3f},0 {50 + b:.3f},10 {50 - b:.3f},10"/><title>{esc(tip)}</title></svg>')
        kept = _kept_cell(r)
        if r["before"] is not None and r["v"] <= r["before"]:
            kept = f'<span title="{esc(T("charts.funnel_tip", v=num(r["v"]), prev=num(r["before"]), lost=num(lost)))}">{kept}</span>'
        top_cell = f'<span class="dim">{T("charts.base")}</span>' if i == 0 else ratio_span(r["v"], first, 1, True, "")
        wide = " only-wide" if i == 0 else ""
        cls = " ".join(c for c in ("worst" if r["worst"] else "", "unit-change" if r["unit_change"] else "") if c)
        out.append(f'''<tr{f' class="{cls}"' if cls else ""}{' data-unit-change="1"' if r["unit_change"] else ""} data-v="{raw(r["v"])}">
        <th scope="row">{esc(r["name"])}{_funnel_notes(r, lost)}</th>
        <td class="num">{num(r["v"])}{esc(us(r["unit"]))}</td>
        <td class="plot">{shape}</td>
        <td class="num{wide}" data-label="{T("charts.vs_prev_step")}">{kept}</td>
        <td class="num{wide}" data-label="{T("charts.vs_first_step")}">{top_cell}</td>
        <td class="num{wide}" data-lost="1" data-label="{T("charts.fv_lost")}">{_lost_cell(r)}</td>
      </tr>''')
    body = "\n      ".join(out)
    return _claim(f'''<figure class="chart funnel fv-trap" data-top="{raw(top)}">
  <table class="rows" aria-label="{esc(spec.get("label", T("charts.funnel")))}">
    <thead><tr><th scope="col">{T("charts.step")}</th><th scope="col" class="num">{T("charts.count")}</th><th scope="col">{T("charts.fv_width")}</th><th scope="col" class="num">{T("charts.vs_prev_step")}</th><th scope="col" class="num">{T("charts.vs_first_step")}</th><th scope="col" class="num">{T("charts.fv_lost")}</th></tr></thead>
    <tbody>
      {body}
    </tbody>
  </table>
</figure>''', _funnel_claim(spec))


def _funnel_flow(spec):
    """Funnel as a flow (Sankey). The main flow is a band whose height is the count; the people who do not go on leave it as a short stream
    that bends down to one shared depth and closes in a flat end as wide as the count it holds. The picture is scaled evenly,
    so a width and a height of the same count are the same length. Only the biggest loss is red; the main flow keeps the series color.
    A change of the unit of count is one dashed line with one mark, and the loss across it is a count, not a share."""
    rows = _funnel_rows(spec)
    n = len(rows)
    top = max(r["v"] for r in rows)
    FULL, DEPTH = 44.0, 70.0
    h = lambda v: FULL * v / top
    marks, tops, bots, units, table = [], [], [], [], []
    for i, r in enumerate(rows):
        x = 100 * i + 50
        nxt = rows[i + 1] if i + 1 < n else None
        tip = f'{r["name"]} {num(r["v"])}{us(r["unit"])}'
        if r["unit_change"]:
            marks.append(f'<line class="fv-unitline" x1="{x - 12}" y1="0" x2="{x - 12}" y2="{DEPTH + 2:g}"/>')
            units.append(f'<div class="fv-unit" style="grid-column:{2 * i + 1} / span 2">{esc(T("charts.fv_from_unit", u=r["unit"].strip()))}</div>')
        if nxt and nxt["v"] <= r["v"]:
            x0, x1, hk, hl = x + 1.5, x + 98.5, h(nxt["v"]), h(r["v"]) - h(nxt["v"])
            marks.append(f'<rect class="fv-kept" x="{x0}" y="0" width="{x1 - x0}" height="{max(hk, .3):.2f}"/>')
            if hl > 0:
                cx, lost, y2 = x + 50, r["v"] - nxt["v"], hk + hl
                e1, e2 = cx - hl / 2, cx + hl / 2
                marks.append(f'<path class="fv-fall{" worst" if nxt["worst"] else ""}" d="M{x0} {hk:.2f}C{x0 + (e2 - x0) * .55:.2f} {hk:.2f} {e2:.2f} {hk + (DEPTH - hk) * .35:.2f} {e2:.2f} {DEPTH:g}'
                             f'H{e1:.2f}C{e1:.2f} {y2 + (DEPTH - y2) * .35:.2f} {x0 + (e1 - x0) * .55:.2f} {y2:.2f} {x0} {y2:.2f}Z">'
                             f'<title>{esc(T("charts.fv_fall_tip", a=r["name"], b=nxt["name"], n=num(lost)))}</title></path>')
        marks.append(f'<rect class="fv-node" x="{x - 1.5}" y="0" width="3" height="{max(h(r["v"]), 1):.2f}"><title>{esc(tip)}</title></rect>')
        tops.append(f'<div class="fv-col"><b>{esc(r["name"])}</b><span>{num(r["v"])}{esc(us(r["unit"]))}</span></div>')
        if nxt:
            if nxt["v"] > r["v"]:
                inner = f'<span class="dim">{esc(T("charts.fv_not_rate"))}</span>'
            else:
                lost = r["v"] - nxt["v"]
                share = esc(T("charts.fv_not_rate")) if nxt["unit_change"] else ratio_span(lost, r["v"], 0, False)
                inner = f'<b>{l10n.num(-lost, 0) if lost else "0"}</b> · {share}'
            bots.append(f'<div class="fv-drop{" worst" if nxt["worst"] else ""}" style="grid-column:{2 * i + 2} / span 2">{inner}</div>')
        table.append(f'<tr><th scope="row">{esc(r["name"])}</th><td class="num">{num(r["v"])}{esc(us(r["unit"]))}</td>'
                     f'<td class="num">{_kept_cell(r)}</td><td class="num">{_lost_cell(r)}</td></tr>')
    label = spec.get("label", T("charts.funnel"))
    head = "".join(f'<th scope="col"{cls}>{t}</th>' for t, cls in ((T("charts.step"), ""), (T("charts.count"), ' class="num"'), (T("charts.vs_prev_step"), ' class="num"'), (T("charts.fv_lost"), ' class="num"')))
    unit_row = f'\n    <div class="fv-drops fv-units">{"".join(units)}</div>' if units else ""
    return f'''<figure class="chart funnel fv-flow" data-top="{raw(top)}">
  <div class="table-wrap fv-scroll"><div class="fv-flow-body" style="--n:{n};min-width:{n * 104}px;max-width:{n * 180}px">
    <div class="fv-tops">{"".join(tops)}</div>
    <svg class="fv-flow-plot" viewBox="0 0 {100 * n} {DEPTH + 2:g}" role="img" aria-label="{esc(label)}">{"".join(marks)}</svg>
    <div class="fv-drops">{"".join(bots)}</div>{unit_row}
  </div></div>
  <p class="note">{esc(T("charts.fv_flow_note"))}</p>
  <details class="table-view"><summary>{T("charts.table_view")}</summary>
    <div class="table-wrap"><table>
      <thead><tr>{head}</tr></thead>
      <tbody>
      {"".join(table)}
      </tbody>
    </table></div>
  </details>
</figure>'''


def _funnel_views(spec):
    """One funnel in up to three forms behind a view switch. The trapezoid is always first: it shows without scripts and is what prints.
    Trapezoid and flow are drawn in advance and swapped in by the page script (the same control as `switch`)."""
    forms = list(FUNNEL_FORMS) if spec["forms"] is True else [str(f) for f in spec["forms"]]
    bad = [f for f in forms if f not in FUNNEL_FORMS]
    if bad:
        raise ValueError(f'"forms" takes {", ".join(FUNNEL_FORMS)}: {", ".join(bad)}')
    forms = ["trapezoid"] + [f for f in ("bars", "flow") if f in forms or f == "bars"]
    names = words("fv_forms")
    inner = {k: v for k, v in spec.items() if k not in ("forms", "sub", "source", "synthetic", "id")}
    sw = {"label": T("charts.fv_label"), "default": 0, "options": [{"name": names[f], "kind": "funnel", "spec": {**inner, "form": f}} for f in forms]}
    if spec.get("id"):
        sw["id"] = spec["id"]
    out = switch(sw).replace('class="chart switch"', 'class="chart switch funnel-views"', 1)
    out = re.sub(r'<figure data-claim="[^"]*" class="chart funnel', '<figure class="chart funnel', out)
    i = out.rfind("</figure>")
    out = out[:i] + f'  <p class="note">{esc(T("charts.fv_note"))}</p>\n' + out[i:]
    return _claim(out, _funnel_claim(spec))


def step_change(spec):
    """Each step's conversion against the previous period, as a dumbbell: hollow dot before, filled dot now.
    A step is colored only when the interval of the difference (Newcombe, widened for the steps compared) excludes 0;
    a step whose unit of count differs from the step before it is left out, and a step on fewer than min_n on either side gets no call."""
    steps = [s for s in spec["steps"] if not s.get("detached")]
    d = spec.get("decimals", 1)
    min_n = spec.get("min_n", STEP_MIN_N)
    a_name, b_name = spec.get("a_label", T("charts.before")), spec.get("b_label", T("charts.after"))
    W = words("st_words")
    rows, left = [], []
    for prev, s in zip(steps, steps[1:]):
        u0, u1 = prev.get("unit", spec.get("unit", "")), s.get("unit", spec.get("unit", ""))
        name = _pair(prev["name"], s["name"])
        if _unit_changes(u0, u1):
            left.append(T("charts.st_left_unit", step=name, a=u0, b=u1))
            continue
        if prev.get("prev") is None or s.get("prev") is None:
            left.append(T("charts.st_left_prev", step=name))
            continue
        (k1, n1), (k2, n2) = (s["prev"], prev["prev"]), (s["value"], prev["value"])
        if not (0 < n1 and 0 < n2 and 0 <= k1 <= n1 and 0 <= k2 <= n2):
            left.append(T("charts.st_left_rate", step=name))
            continue
        rows.append({"name": name, "a": (k1, n1), "b": (k2, n2), "unit": u1, "ok": min(n1, n2) >= min_n})
    if not rows:
        raise ValueError("no step is left to compare: every step changes its unit, lacks \"prev\" or is not a rate")
    level = _level(sum(1 for r in rows if r["ok"]))
    for r in rows:
        (k1, n1), (k2, n2) = r["a"], r["b"]
        r["pa"], r["pb"] = 100 * k1 / n1, 100 * k2 / n2
        lo, hi = newcombe(k1, n1, k2, n2, level)
        r["lo"], r["hi"] = 100 * lo, 100 * hi
        r["call"] = "small" if not r["ok"] else "better" if lo > 0 else "worse" if hi < 0 else "unclear"
    vals = [v for r in rows for v in (r["pa"], r["pb"])]
    span = (max(vals) - min(vals)) or max(vals) * .1 or 1
    step = nice_step(span * 1.6)
    mn = max(0.0, math.floor((min(vals) - span * .15) / step) * step)
    mx = min(100.0, math.ceil((max(vals) + span * .15) / step) * step)
    pos = lambda v: 100 * (v - mn) / (mx - mn)
    td = 0 if float(step).is_integer() else 1
    ticks, t = [], mn
    while t <= mx + 1e-9:
        p = pos(t)
        edge = " at-start" if p < 4 else " at-end" if p > 96 else ""
        ticks.append(f'<span class="iv-mark{edge}" style="left:{p:.2f}%" data-ref="axis">{pc(t, td)}</span>')
        t += step
    key = f'<span class="db-key"><i class="db-a"></i>{esc(a_name)} <i class="db-b"></i>{esc(b_name)}</span>'
    out = [f'<tr class="iv-head" aria-hidden="true"><td></td><td class="plot"><div class="iv-scale">{key}</div></td><td></td></tr>']
    lv = _lv(level, False)
    for r in rows:
        diff = r["pb"] - r["pa"]
        ci = f'{rng(r["lo"], r["hi"], "%p", d, True)}'
        desc = (f'{r["name"]}: {a_name} {pc(r["pa"], d)}, {b_name} {pc(r["pb"], d)}, {T("charts.diff")} {pp(diff, d)}, '
                f'{T("charts.st_ci", lv=lv)} {ci}' + (", " + T("charts.st_small", m=num(min_n)) if r["call"] == "small" else ""))
        svg = (f'<svg class="iv" viewBox="0 0 100 24" preserveAspectRatio="none" role="img" aria-label="{esc(desc)}">'
               f'<line class="c-link" x1="{pos(r["pa"]):.2f}" y1="12" x2="{pos(r["pb"]):.2f}" y2="12"/>'
               f'<path class="c-ring" d="M{pos(r["pa"]):.2f} 12h0.01"/><path class="c-dot prev" d="M{pos(r["pa"]):.2f} 12h0.01"/><path class="c-dot2-in" d="M{pos(r["pa"]):.2f} 12h0.01"/>'
               f'<path class="c-ring" d="M{pos(r["pb"]):.2f} 12h0.01"/><path class="c-dot" d="M{pos(r["pb"]):.2f} 12h0.01"/>'
               + (f'<path class="c-dot2-in" d="M{pos(r["pb"]):.2f} 12h0.01"/>' if r["call"] == "small" else "") + '</svg>')
        (k1, n1), (k2, n2) = r["a"], r["b"]
        glyph = {"worse": "▼ ", "better": "▲ "}.get(r["call"], "")
        tag = f'<span class="iv-cmp st-call" data-cmp="{r["call"]}">{glyph}{esc(W[r["call"]])}</span>'
        out.append(f'''<tr class="st-{r["call"]}" data-call="{r["call"]}" data-lo="{r["lo"]:.4f}" data-hi="{r["hi"]:.4f}" data-n1="{raw(n1)}" data-n2="{raw(n2)}">
        <th scope="row">{esc(r["name"])}</th>
        <td class="plot" title="{esc(desc)}">{svg}</td>
        <td class="num">{T("charts.from_to", a=ratio_span(k1, n1, d), b=ratio_span(k2, n2, d))}<span class="ci"><span class="delta" data-from="{r["pa"]:.6g}" data-to="{r["pb"]:.6g}"><b>{pp(diff, d)}</b></span>, <span data-ref="ci">{T("charts.st_ci", lv=lv)} {ci}</span></span>{tag}</td>
      </tr>''')
    out.append(f'<tr class="iv-axis" aria-hidden="true"><td></td><td class="plot"><div class="iv-scale">{"".join(ticks)}</div></td><td></td></tr>')
    body = "\n      ".join(out)
    worse, better = sum(1 for r in rows if r["call"] == "worse"), sum(1 for r in rows if r["call"] == "better")
    m = num(len(rows))
    claim = (T("charts.cl_step_both", n=num(worse), k=num(better), m=m) if worse and better else T("charts.cl_step_worse", n=num(worse), m=m) if worse
             else T("charts.cl_step_better", n=num(better), m=m) if better else T("charts.cl_step_none"))
    note = T("charts.st_note", lv=_lv(level), m=num(min_n)) + ("" if not left else " " + T("charts.st_left", items=esc(("、" if l10n.lang().split("-")[0] in ("ja", "zh") else "; ").join(left))))
    return _claim(f'''<figure class="chart interval dumbbell stepchange" data-worse="{worse}" data-better="{better}">
  <table class="rows" aria-label="{esc(spec.get("label", T("charts.st_label")))}">
    <tbody>
      {body}
    </tbody>
  </table>
  <p class="note">{note}</p>
</figure>''', claim)


LEAVER_KINDS = ("ok", "unused", "exhausted", "failed", "other")


def leavers(spec):
    """The last state of the people who left, as one 100% bar and a row per state with its count, share and interval.
    Each part names its kind (ok, unused, exhausted, failed, other); the note under the bar follows from the largest one.
    A state at leaving is not a cause, so the note sends the reader to each group's return rate. Under min_n leavers no share is shown."""
    parts = spec["parts"]
    if len(parts) > 5:
        raise SystemExit(T("charts.too_many_parts"))
    for p in parts:
        if p.get("kind", "other") not in LEAVER_KINDS:
            raise ValueError(f'each part\'s "kind" is one of {", ".join(LEAVER_KINDS)}: {p.get("kind")}')
        if p["value"] < 0:
            raise ValueError(f'"{p["name"]}" has a negative count')
    unit = spec.get("unit", "")
    min_n = spec.get("min_n", STEP_MIN_N)
    total = sum(p["value"] for p in parts)
    if total <= 0:
        raise ValueError("nobody left: the parts add up to 0")
    small = total < min_n
    topi = max(range(len(parts)), key=lambda i: parts[i]["value"])
    top = parts[topi]
    segs, rows = [], []
    for i, p in enumerate(parts, 1):
        v = p["value"]
        segs.append(f'<svg class="seg s{i}" style="flex:{max(v, 0):g} 1 0" viewBox="0 0 10 10" preserveAspectRatio="none" aria-hidden="true">'
                    f'<rect width="10" height="10"/><title>{esc(p["name"])} {num(v)}{esc(us(unit))}</title></svg>')
        lo, hi = wilson(v, total)
        share = (f'<span class="dim">{esc(T("charts.lv_small", m=num(min_n)))}</span>' if small else
                 f'{ratio_span(v, total, 1, True, unit)}<span class="ci" data-ref="ci">{l10n.ci_label()} {rng(100 * lo, 100 * hi, "%", 1)}</span>')
        rows.append(f'<tr{" class=" + chr(34) + "worst" + chr(34) if i - 1 == topi else ""} data-kind="{p.get("kind", "other")}"><th scope="row"><span class="sw s{i}"></span>{esc(p["name"])}</th>'
                    f'<td class="num">{num(v)}{esc(us(unit))}</td><td class="num">{share}</td></tr>')
    reads = words("lv_read")
    read = "" if small else reads.get(top.get("kind", "other"), "")
    note = (T("charts.lv_none", n=num(total) + us(unit), m=num(min_n)) if small else (read + " " if read else "") + T("charts.lv_caution")).strip()
    claim = (T("charts.cl_leavers_small", n=num(total) + esc(us(unit))) if small else
             T("charts.cl_leavers", n=num(total) + esc(us(unit)), part=esc(top["name"]), share=ratio_span(top["value"], total, 1, True, unit)))
    head = "".join(f'<th scope="col"{cls}>{esc(t)}</th>' for t, cls in zip(words("lv_cols"), ("", ' class="num"', ' class="num"')))
    return _claim(f'''<figure class="chart leavers" data-total="{raw(total)}" data-top="{top.get("kind", "other")}">
  <div class="stack" role="img" aria-label="{esc(spec.get("label", T("charts.lv_label")))}">{"".join(segs)}</div>
  <table class="lv-rows">
    <thead><tr>{head}</tr></thead>
    <tbody>
      {"".join(rows)}
    </tbody>
  </table>
  <p class="note">{esc(note)}</p>
</figure>''', claim)


def _segments(spec):
    """Steps and segments of a spec shared by stage_mix, funnel_small, step_table and opportunity:
    steps are names or {"name","unit"}, parts carry one count per step. Returns (steps as (name, unit), parts, totals per step)."""
    unit = spec.get("unit", "")
    steps = [(s["name"], s.get("unit", unit)) if isinstance(s, dict) else (str(s), unit) for s in spec["steps"]]
    parts = spec["parts"]
    if len(steps) < 2:
        raise ValueError("give at least two steps")
    for p in parts:
        if len(p["values"]) != len(steps):
            raise ValueError(f'"{p["name"]}": give one count per step ({len(steps)}), got {len(p["values"])}')
        if any(v is None or v < 0 for v in p["values"]):
            raise ValueError(f'"{p["name"]}": counts must be 0 or more')
    totals = [sum(p["values"][j] for p in parts) for j in range(len(steps))]
    return steps, parts, totals


def _seg_worst(steps, values):
    """Index of the step that loses the most from the step before it, by absolute decrease, as the funnel does."""
    best, at = 0, None
    for j in range(1, len(steps)):
        lost = values[j - 1] - values[j]
        if lost > best:
            best, at = lost, j
    return at


def funnel_small(spec):
    """Small multiples: one small funnel per segment, every one on the same scale (its own first step is the full width).
    A segment under min_n at the first step is left out and named. The step that loses the most in each segment is marked."""
    steps, parts, totals = _segments(spec)
    min_n = spec.get("min_n", SEG_MIN_N)
    label = spec.get("segment_label", T("charts.seg_label"))
    shown = sorted((p for p in parts if p["values"][0] >= min_n), key=lambda p: -p["values"][0])
    left = [p for p in parts if p["values"][0] < min_n]
    if not shown:
        raise ValueError(f"no segment has {min_n} or more at the first step")
    mixed = any(_unit_changes(steps[j - 1][1], steps[j][1]) for j in range(1, len(steps)))
    cards, worsts = [], []
    for p in shown:
        vs = p["values"]
        first = vs[0]
        w = _seg_worst(steps, vs)
        worsts.append(w)
        trs = []
        stop = w if w is not None else 0  # one Tab stop per small funnel, on its biggest drop-off; the arrow keys walk the rest
        for j, ((name, unit), v) in enumerate(zip(steps, vs)):
            share = min(100.0, 100 * v / first)
            before = min(100.0, 100 * vs[j - 1] / first) if j else share
            lost = (f'<svg class="hbar fs-lost" style="width:{max(before - share, 0):.2f}%" viewBox="0 0 10 10" preserveAspectRatio="none" aria-hidden="true"><rect width="10" height="10"/></svg>'
                    if j and before > share else "")
            val = (f'{num(v)}{esc(us(unit))}' if j == 0 else ratio_span(v, first, 1, False) if v <= first
                   else f'<span class="dim">{esc(T("charts.fv_unit"))}</span>')
            # The whole row answers on hover and focus: what the step kept of the step before and what it lost
            prev = vs[j - 1] if j else None
            lines = [f'{p["name"]}, {name}']
            if prev is None:
                lines.append(f'{num(v)}{us(unit)}')
            elif v > prev or not prev:
                lines.append(T("charts.fv_unit"))
            else:
                lines.append(T("charts.fs_tip_kept", p=pc(100 * v / prev, 1), k=num(v), n=num(prev)))
                lines.append(T("charts.fs_tip_lost", p=pc(100 * (prev - v) / prev, 1), k=num(prev - v), n=num(prev)))
            if j == w:
                lines.append(T("charts.fs_tip_worst"))
            cls = "fs-hit worst" if j == w else "fs-hit"
            trs.append(f'<tr class="{cls}" tabindex="{0 if j == stop else -1}"{tip_attr(lines)}><th scope="row">{esc(name)}</th>'
                       f'<td class="plot"><div class="fs-track">{hbar(share, "c-bar")}{lost}</div></td>'
                       f'<td class="num">{val}</td></tr>')
        end = ratio_span(vs[-1], first, 1, True, steps[-1][1]) if vs[-1] <= first else f'{num(vs[-1])}{esc(us(steps[-1][1]))}'
        where = T("charts.fs_worst", step=esc(_pair(steps[w - 1][0], steps[w][0]))) if w else T("charts.fs_no_drop")
        cards.append(f'''<div class="fs" data-seg="{esc(p["name"])}" data-worst="{w if w is not None else ""}">
      <p class="fs-name">{esc(p["name"])}</p>
      <p class="fs-sub">{T("charts.fs_end", step=esc(steps[-1][0]), v=end)}{_stop()}{where}</p>
      <table class="fs-rows" aria-label="{esc(p["name"])}"><tbody>{"".join(trs)}</tbody></table>
    </div>''')
    same = len(set(worsts)) == 1 and worsts[0] is not None
    m = num(len(shown))
    claim = (T("charts.cl_small_same", m=m, label=esc(label), step=esc(_pair(steps[worsts[0] - 1][0], steps[worsts[0]][0]))) if same and len(shown) > 1
             else T("charts.cl_small_one", name=esc(shown[0]["name"]), step=esc(_pair(steps[worsts[0] - 1][0], steps[worsts[0]][0]))) if same
             else T("charts.cl_small_diff", label=esc(label)))
    note = esc(T("charts.fs_note", m=num(min_n)))
    if mixed:
        note += " " + esc(T("charts.fs_mixed"))
    if left:
        note += " " + esc(T("charts.fs_left", items=", ".join(f'{p["name"]} {num(p["values"][0])}' for p in left)))
    return _claim(f'''<figure class="chart funnel-small" data-shown="{len(shown)}" data-left="{len(left)}">
  <p class="line-key fs-key"><span class="k"><i class="k-fs-kept"></i>{esc(T("charts.fs_key_kept"))}</span> <span class="k"><i class="k-fs-lost"></i>{esc(T("charts.fs_key_lost"))}</span> <span class="k"><i class="k-fs-worst"></i>{esc(T("charts.fs_key_worst"))}</span></p>
  <div class="fs-grid">
    {"".join(cards)}
  </div>
  <p class="note">{note}</p>
</figure>''', claim)


def _step_cells(steps, parts, totals, min_n):
    """Per transition j (step j-1 to j): the pooled rate, and per segment (k, n, mark), where mark is 'up', 'down', 'none', 'small', 'unit',
    'over' (the later step is larger, so there is no rate) or 'empty'.
    A cell is marked only when its Wilson interval, widened for the cells judged in its column, lies entirely above or below the pooled rate."""
    cols = []
    for j in range(1, len(steps)):
        unit = _unit_changes(steps[j - 1][1], steps[j][1])
        K, N = totals[j], totals[j - 1]
        avg = K / N if N and K <= N else None
        cells = []
        for p in parts:
            k, n = p["values"][j], p["values"][j - 1]
            cells.append([k, n, "empty" if not n else "over" if k > n else "small" if n < min_n else "unit" if unit else "none", None, None])
        level = _level(sum(1 for c in cells if c[2] == "none"))
        for c in cells:
            if c[2] == "none" and avg is not None:
                lo, hi = wilson(c[0], c[1], level)
                c[3], c[4] = lo, hi
                c[2] = "up" if lo > avg else "down" if hi < avg else "none"
        cols.append({"j": j, "unit": unit, "K": K, "N": N, "avg": avg, "cells": cells, "level": level})
    return cols


def step_table(spec):
    """Step conversion by segment: one row per segment, one column per step transition, an average row on top.
    A cell takes ▲ when its 95% interval (widened for the cells of its column) lies entirely above the average of all segments, ▼ when entirely below.
    A cell on fewer than min_n is left empty, and a transition across two units of count is shown without a mark."""
    steps, parts, totals = _segments(spec)
    min_n = spec.get("min_n", STEP_MIN_N)
    d = spec.get("decimals", 1)
    label = spec.get("segment_label", T("charts.seg_label"))
    cols = _step_cells(steps, parts, totals, min_n)
    order = sorted(range(len(parts)), key=lambda i: -parts[i]["values"][0])
    head = f'<th scope="col">{esc(label)}</th>' + "".join(
        f'<th scope="col" class="num">{esc(_pair(steps[c["j"] - 1][0], steps[c["j"]][0]))}' + (f'<span class="row-note">{esc(T("charts.fv_unit"))}</span>' if c["unit"] else "") + "</th>" for c in cols)
    avg_row = f'<tr class="sm-avg"><th scope="row">{esc(T("charts.sm_avg"))}</th>' + "".join(
        f'<td class="num">{ratio_span(c["K"], c["N"], d, True, "") if c["avg"] is not None else esc(T("charts.fv_not_rate"))}</td>' for c in cols) + "</tr>"
    body, ups, downs = [], {}, {}
    for i in order:
        p = parts[i]
        tds = []
        for c in cols:
            k, n, mark, lo, hi = c["cells"][i]
            name = _pair(steps[c["j"] - 1][0], steps[c["j"]][0])
            if mark == "empty":
                inner, tip = "", ""
            elif mark == "small":
                inner, tip = f'<span class="dim">{num(k)}/{num(n)}</span>', T("charts.sm_small", m=num(min_n))
            elif mark == "over":
                inner, tip = f'<span class="dim">{esc(T("charts.fv_not_rate"))}</span>', f'{num(k)}/{num(n)}'
            else:
                glyph = {"up": " ▲", "down": " ▼"}.get(mark, "")
                inner = f'{ratio_span(k, n, d, True, "")}{glyph}'
                tip = (T("charts.sm_tip", ci=rng(100 * lo, 100 * hi, "%", d), lv=_lv(c["level"], False), avg=pc(100 * c["avg"], d)) if lo is not None
                       else T("charts.sm_unit_tip") if c["unit"] else "")
                if mark == "up":
                    ups.setdefault(c["j"], []).append(p["name"])
                elif mark == "down":
                    downs.setdefault(c["j"], []).append(p["name"])
            tds.append(f'<td class="num sm-cell" data-mark="{mark}" data-ck="{raw(k)}" data-cn="{raw(n)}"' + (f' title="{esc(p["name"] + ", " + name + ": " + tip)}"' if tip else "") + f'>{inner}</td>')
        body.append(f'<tr><th scope="row">{esc(p["name"])}</th>{"".join(tds)}</tr>')
    pick = lambda found: max(found.items(), key=lambda kv: (len(kv[1]), -kv[0])) if found else None
    lo_pick, hi_pick = pick(downs), pick(ups)
    name_of = lambda j: esc(_pair(steps[j - 1][0], steps[j][0]))
    claim = (T("charts.cl_table_down", step=name_of(lo_pick[0]), names=esc(", ".join(lo_pick[1]))) if lo_pick
             else T("charts.cl_table_up", step=name_of(hi_pick[0]), names=esc(", ".join(hi_pick[1]))) if hi_pick else T("charts.cl_table_none"))
    n_up, n_down = sum(len(v) for v in ups.values()), sum(len(v) for v in downs.values())
    return _claim(f'''<figure class="chart step-table" data-up="{n_up}" data-down="{n_down}" data-min="{raw(min_n)}">
  <div class="table-wrap"><table class="sm-table" aria-label="{esc(spec.get("label", T("charts.sm_label")))}">
    <thead><tr>{head}</tr></thead>
    <tbody>
      {avg_row}
      {"".join(body)}
    </tbody>
  </table></div>
  <p class="note">{T("charts.sm_note", lv=_lv(.95), m=num(min_n))}</p>
</figure>''', claim)


def opportunity(spec):
    """How large each step's opportunity is: if the whole flow converted at a step like its best segment, how many more would reach the outcome.
    Later steps are held constant, so this is simple arithmetic and an upper bound, and the chart says so. A segment counts as the best only with
    min_n at the step, min_k events, and an interval (widened for the segments compared) entirely above the average; otherwise the row names none.
    A transition across two units of count is not computed."""
    steps, parts, totals = _segments(spec)
    min_n, min_k = spec.get("min_n", SEG_MIN_N), spec.get("min_k", CMP_MIN_K)
    d = spec.get("decimals", 1)
    names = [s[0] for s in steps]
    out_name = spec.get("outcome", names[-1])
    if out_name not in names or names.index(out_name) == 0:
        raise ValueError(f'"outcome" is the name of a step after the first: {out_name}')
    o = names.index(out_name)
    outcome, out_unit = totals[o], steps[o][1]
    rows, best_row = [], None
    for j in range(1, o + 1):
        name = _pair(names[j - 1], names[j])
        K, N = totals[j], totals[j - 1]
        if _unit_changes(steps[j - 1][1], steps[j][1]) or K > N or not N:
            rows.append((name, None, None, None, "unit" if _unit_changes(steps[j - 1][1], steps[j][1]) else "over"))
            continue
        cur = K / N
        ok = [p for p in parts if p["values"][j - 1] >= min_n and min_k <= p["values"][j] <= p["values"][j - 1]]
        level = _level(len(ok))
        clear = [p for p in ok if wilson(p["values"][j], p["values"][j - 1], level)[0] > cur]
        best = max(clear, key=lambda p: p["values"][j] / p["values"][j - 1]) if clear else None
        extra = round(outcome * ((best["values"][j] / best["values"][j - 1]) / cur - 1)) if best and cur > 0 else None
        rows.append((name, (K, N), best, extra, "ok" if best else "none"))
        if extra and (best_row is None or extra > best_row[3]):
            best_row = rows[-1] + (j,)
    html_rows = []
    for j in range(1, o + 1):
        name, cur, best, extra, state = rows[j - 1]
        if state in ("unit", "over"):
            html_rows.append(f'<tr data-state="{state}"><th scope="row">{esc(name)}</th><td class="num"><span class="dim">{esc(T("charts.fv_unit" if state == "unit" else "charts.fv_not_rate"))}</span></td>'
                             f'<td><span class="dim">{esc(T("charts.op_unit") if state == "unit" else "")}</span></td><td class="num"></td></tr>')
            continue
        who = (f'{esc(best["name"])} {ratio_span(best["values"][j], best["values"][j - 1], d, True, "")}' if best
               else f'<span class="dim">{esc(T("charts.op_none"))}</span>')
        gain = f'<b>{l10n.num(extra, 0, sign=True)}{esc(us(out_unit))}</b>' if extra else ""
        top_cls = ' class="worst"' if best_row is not None and best_row[5] == j else ""
        html_rows.append(f'<tr{top_cls} data-state="{state}"' + (f' data-extra="{extra}"' if extra else "") + f'><th scope="row">{esc(name)}</th>'
                         f'<td class="num">{ratio_span(cur[0], cur[1], d, True, "")}</td><td>{who}</td><td class="num">{gain}</td></tr>')
    claim = (T("charts.cl_opp", step=esc(best_row[0]), name=esc(best_row[2]["name"]), out=esc(out_name), n=num(best_row[3]) + esc(us(out_unit))) if best_row
             else T("charts.cl_opp_none"))
    cols = words("op_cols")
    head = "".join(f'<th scope="col"{cls}>{esc(t.format(out=out_name))}</th>' for t, cls in zip(cols, ("", ' class="num"', "", ' class="num"')))
    return _claim(f'''<figure class="chart opportunity" data-simple="1" data-outcome="{raw(outcome)}">
  <div class="table-wrap"><table class="op-table" aria-label="{esc(spec.get("label", T("charts.op_label")))}">
    <thead><tr>{head}</tr></thead>
    <tbody>
      {"".join(html_rows)}
    </tbody>
  </table></div>
  <p class="note op-simple"><b>{esc(T("charts.op_simple"))}</b> {esc(T("charts.op_note", out=out_name, n=num(outcome) + us(out_unit), m=num(min_n), k=num(min_k)))}</p>
</figure>''', claim)


def switch(spec):
    """One control over several pre-drawn charts: a level (all, one campaign), a grain, a view. Every panel is drawn at build time,
    so the default shows without scripts and prints as is; the page script only swaps the visible panel."""
    opts = spec["options"]
    default = int(spec.get("default", 0))
    if not 0 <= default < len(opts):
        raise ValueError('"default" is the index of an option')
    _switch_n[0] += 1
    sid = re.sub(r"[^\w-]", "", str(spec.get("id", f"sw{_switch_n[0]}")))
    tabs, panels = [], []
    for i, o in enumerate(opts):
        kind = o.get("kind")
        if kind not in KINDS or kind == "switch":
            raise ValueError(f'option "{o.get("name", i)}": "kind" must be a chart kind other than switch')
        on = i == default
        tabs.append(f'<button type="button" class="period-tab sw-tab" role="tab" id="t-{sid}-{i}" aria-controls="p-{sid}-{i}" aria-selected="{"true" if on else "false"}" tabindex="{0 if on else -1}">{esc(o["name"])}</button>')
        panels.append(f'<div class="sw-panel" id="p-{sid}-{i}" role="tabpanel" aria-labelledby="t-{sid}-{i}"{"" if on else " hidden"}>\n{render(kind, o["spec"])}\n</div>')
    return f'''<figure class="chart switch" data-default="{default}">
  <div class="period-tabs" role="tablist" aria-label="{esc(spec.get("label", T("charts.sw_label")))}"><span class="sw-label">{esc(spec.get("label", T("charts.sw_label")))}</span>{"".join(tabs)}</div>
  {"".join(panels)}
</figure>'''


def observations(kind, spec):
    """(metric id, period label, k, n) for every value a spec ties to a metric of the dictionary with "metric".
    fill.py compares them across charts, so one metric cannot show two values for one period (IBCS: unify)."""
    out = []
    if not isinstance(spec, dict):
        return out
    mid = spec.get("metric")
    if kind in ("line_ci", "bars", "yoy_overlay", "pace") and mid:
        for p in spec.get("points", []):
            if p.get("k") is not None and p.get("n"):
                out.append((mid, str(p.get("x", "")), p["k"], p["n"]))
            elif p.get("value") is not None:
                out.append((mid, str(p.get("x", "")), p["value"], None))
    elif kind == "scorecard":
        for g in spec.get("groups", []):
            for r in g.get("rows", []):
                if not r.get("metric"):
                    continue
                for per, v in zip(spec.get("periods", []), r.get("values", [])):
                    if isinstance(v, dict):
                        out.append((r["metric"], str(per), v["k"], v["n"]))
                    elif v is not None:
                        out.append((r["metric"], str(per), v, None))
    elif kind == "interval" and mid:
        for r in spec.get("rows", []):
            if r.get("period"):
                out.append((mid, str(r["period"]), r["k"], r["n"]))
    elif kind == "cohort" and mid and spec.get("key") in spec.get("ages", []):
        j = spec["ages"].index(spec["key"])
        for r in spec.get("rows", []):
            if r["k"][j] is not None:
                out.append((mid, str(r["name"]), r["k"][j], r["n"]))
    elif kind == "signals":
        xs = spec.get("x") or []
        for r in spec.get("rows", []):
            if r.get("metric") and xs:
                pts = r.get("pairs") or r.get("values") or []
                for x, p in zip(xs, pts):
                    if p is None:
                        continue
                    out.append((r["metric"], str(x), p[0], p[1]) if isinstance(p, (list, tuple)) else (r["metric"], str(x), p, None))
    elif kind == "switch":
        for o in spec.get("options", []):
            out += observations(o.get("kind"), o.get("spec"))
    return out


KINDS = {"line_ci": line_ci, "yoy_overlay": yoy_overlay, "dumbbell": dumbbell, "slope": slope, "bars": bars, "funnel": funnel, "interval": interval, "delta": delta, "stack": stack, "spark": spark, "periods": periods, "scorecard": scorecard, "stage_mix": stage_mix, "decision_rule": decision_rule,
         "signals": signals, "pace": pace, "cohort": cohort, "campaigns": campaigns, "portfolio": portfolio, "tree": tree, "switch": switch,
         "step_change": step_change, "leavers": leavers, "funnel_small": funnel_small, "step_table": step_table, "opportunity": opportunity}


LISTS = {"line_ci": "points", "yoy_overlay": "points", "dumbbell": "rows", "slope": "parts", "bars": "points", "funnel": "steps", "interval": "rows", "delta": "rows", "stack": "parts", "spark": "values", "periods": "points", "scorecard": "groups", "stage_mix": "parts", "decision_rule": "checks",
         "signals": "rows", "pace": "points", "cohort": "rows", "campaigns": "rows", "portfolio": "rows", "tree": "nodes", "switch": "options",
         "step_change": "steps", "leavers": "parts", "funnel_small": "parts", "step_table": "parts", "opportunity": "parts"}


def render(kind, spec):
    """Checks the spec before drawing. An empty list, a zero denominator or a numerator above the denominator is reported in one line here."""
    if not isinstance(spec, dict):
        raise ValueError("the spec must be a JSON object")
    key = LISTS[kind]
    items = spec[key]
    if not isinstance(items, list) or not items:
        raise ValueError(f'"{key}" is empty. Add at least one value')
    for it in items:
        if not isinstance(it, dict):
            continue
        where = it.get("x", it.get("name", ""))
        pairs = [(it.get("k"), it["n"])] if it.get("n") is not None and not isinstance(it.get("k"), list) else []
        pairs += [tuple(it[s]) for s in ("a", "b") if isinstance(it.get(s), (list, tuple)) and len(it[s]) == 2]
        for k, n in pairs:
            if n <= 0:
                raise ValueError(f'"{where}" has denominator n = 0. For an empty period write "value":null')
            if k is not None and not 0 <= k <= n:
                raise ValueError(f'"{where}" needs 0 <= numerator k <= denominator n (got {k}/{n})')
    out = KINDS[kind](spec)
    if spec.get("synthetic"):
        # A chart drawn from made-up numbers says so on its own first line, so a screenshot of it cannot pass as measured
        out = re.sub(r"(<figure[^>]*>)", lambda m: m.group(1).replace("<figure", '<figure data-synthetic="1"', 1) + f'\n  <p class="chart-syn">{esc(T("charts.synthetic"))}</p>', out, count=1)
    obs = observations(kind, spec)
    if obs:
        blob = json.dumps([{"m": a, "p": b, "k": c, "n": d_} for a, b, c, d_ in obs], ensure_ascii=False, separators=(",", ":"))
        out = out.replace("<figure", f'<figure data-obs="{esc(blob)}"', 1)
    if spec.get("sub"):
        out = re.sub(r"(<figure[^>]*>)", lambda m: m.group(1) + f'\n  <p class="chart-sub">{esc(spec["sub"])}</p>', out, count=1)
    if spec.get("source"):
        # Third line of the chart frame: where this chart's data comes from (ONS, IBCS)
        i = out.rfind("</figure>")
        if i >= 0:
            out = out[:i] + f'  <p class="chart-src"><b>{esc(l10n.load()["sk"]["data"])}</b> {esc(spec["source"])}</p>\n' + out[i:]
    return out


def entries(names):
    """The entries of references/charts.md for the named charts, so an author reads the two or three in use and not the whole catalogue."""
    text = (pathlib.Path(__file__).resolve().parent.parent / "references" / "charts.md").read_text(encoding="utf-8")
    parts = {m.group(1): m.group(0).rstrip() for m in re.finditer(r"^## (.+?)\n.*?(?=^## |\Z)", text, re.M | re.S)}
    out, bad = [], []
    for name in names:
        key = "segment tables" if name in ("funnel_small", "step_table", "stage_mix", "opportunity") else name
        if key not in parts:
            bad.append(name)
        elif parts[key] not in out:
            out.append(parts[key])
    return out, bad


def main(argv):
    if argv and argv[0] == "help" and len(argv) > 1:
        out, bad = entries(argv[1:])
        print("\n\n".join(out))
        for name in bad:
            print(f"no chart is called {name}. Kinds: {', '.join(KINDS)}", file=sys.stderr)
        return 2 if bad else 0
    if not argv or argv[0] in ("-h", "--help") or argv[0] not in KINDS:
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    raw = argv[1] if len(argv) > 1 else sys.stdin.read()
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"the spec is not JSON: {e}", file=sys.stderr)
        return 2
    try:
        print(render(argv[0], spec))
    except KeyError as e:
        print(f"the spec lacks a required field: {e}", file=sys.stderr)
        return 2
    except (ValueError, TypeError, ZeroDivisionError, IndexError, AttributeError) as e:
        print(f"the spec is wrong: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
