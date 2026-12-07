#!/usr/bin/env python3
"""Makes chart fragments (HTML and inline SVG) to paste into a report. Standard library only.

This script exists so nobody computes coordinates by hand. Give it a JSON spec and it prints a <figure class="chart"> fragment
that fits the CSS of assets/template.html. Rates carry data-k and data-n for the checker to read.
How to pick a shape and the fields of each spec are in the "Charts" section of references/visual.md.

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
"""
import html
import re
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stats import newcombe, wilson  # noqa: E402
import l10n  # noqa: E402

T = l10n.t


def esc(s):
    return html.escape(str(s), quote=True)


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


def ratio_span(k, n, d=1, with_n=True, unit="", approx=""):
    """A rate the checker recomputes from its numerator and denominator."""
    if n == 0:
        return T("charts.no_sample")
    tail = f" ({frac_text(k, n, approx)}{esc(unit)})" if with_n else ""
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
    prevtd = (lambda p: f'<td>{show(p["prev"])}{esc(unit)}</td>' if p.get("prev") is not None else "<td>-</td>") if has_prev else (lambda p: "")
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
    x_all = fits(p["x"] for p in pts)

    marks.append(f'<line class="c-axis" x1="0" y1="{base}" x2="{width}" y2="{base}"/>')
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
        else:
            y = ypos(v)
            tip = f'{p["x"]} {show(v)}' + (f' ({frac_text(p["k"], p["n"], approx)})' if "k" in p and "n" in p else "")
            if approx:
                tip += ', ' + T('charts.' + APPROX[approx])
            if base - y < 2:
                marks.append(f'<rect class="{cls}" x="{x:.1f}" y="{base - 2:.1f}" width="{bw:.1f}" height="2"><title>{esc(tip)}</title></rect>')
                y = base - 2
            else:
                marks.append(f'<path class="{cls}" d="{bar_path(x, y, bw, base)}"><title>{esc(tip)}</title></path>')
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
                cell = f'{show(v)}{esc(unit)}'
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
        rows.append(f'<tr><th scope="row">{esc(ln["label"])}</th><td><span data-ref="{kind}">{show_ref(ln["value"])}{"" if is_pct else esc(unit)}</span></td>{"<td></td>" if has_prev else ""}</tr>')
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
  <div class="bars-body" role="img" aria-label="{aria}">
    <div class="bars-plot" style="height:{base}px">
      <svg class="bars-marks" viewBox="0 0 {width} {base}" preserveAspectRatio="none" aria-hidden="true">{"".join(marks)}</svg>
      {"".join(labels)}
    </div>{side}
    <div class="bars-x" style="--n:{len(pts)}">{below}</div>
  </div>{key}
  <details class="table-view"><summary>{T("charts.table_view")}</summary>
    <table>
      {table}
    </table>
  </details>
</figure>'''


def spark(spec):
    vals = spec["values"]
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
    steps = spec["steps"]
    top = steps[0]["value"]
    rows, prev = [], None
    for i, s in enumerate(steps):
        unit = s.get("unit", spec.get("unit", ""))
        v = s["value"]
        detached = s.get("detached")
        denom = s.get("of", prev["value"] if prev else None)
        if detached:
            ghost = 100 * s.get("of", 0) / top if top else 0
            fill = 100 * v / s["of"] if s.get("of") else 0
            bar = (f'<div class="hbar-ghost" style="width:{max(ghost, 1.5):.2f}%">'
                   f'{hbar(fill, "c-bar", f"{num(v)}/{num(s.get("of", 0))}")}</div>')
        else:
            bar = hbar(100 * v / top if top else 0, "c-bar", f'{s["name"]} {num(v)}{unit}')
        if i == 0:
            step_cell, top_cell = f'<span class="dim">{T("charts.start")}</span>', f'<span class="dim">{T("charts.base")}</span>'
        else:
            step_cell = ratio_span(v, denom, 1, True, "")
            top_cell = f'<span class="dim">{T("charts.other_cohort")}</span>' if detached else ratio_span(v, top, 1, True, "")
        note = f'<span class="row-note">{esc(s["note"])}</span>' if s.get("note") else ""
        count = f'{num(v)}{esc(unit)}' + (f' <span class="dim">/ {num(s["of"])}{esc(unit)}</span>' if detached else "")
        wide = " only-wide" if i == 0 else ""
        rows.append(f'''<tr{' class="detached"' if detached else ""}>
        <th scope="row">{esc(s["name"])}{note}</th>
        <td class="num">{count}</td>
        <td class="barcell">{bar}</td>
        <td class="num{wide}" data-label="{T("charts.vs_prev_step")}">{step_cell}</td>
        <td class="num{wide}" data-label="{T("charts.vs_first_step")}">{top_cell}</td>
      </tr>''')
        if not detached:
            prev = s
    body = "\n      ".join(rows)
    return f'''<figure class="chart funnel">
  <table class="rows" aria-label="{esc(spec.get("label", T("charts.funnel")))}">
    <thead><tr><th scope="col">{T("charts.step")}</th><th scope="col" class="num">{T("charts.count")}</th><th scope="col">{T("charts.size")}</th><th scope="col" class="num">{T("charts.vs_prev_step")}</th><th scope="col" class="num">{T("charts.vs_first_step")}</th></tr></thead>
    <tbody>
      {body}
    </tbody>
  </table>
</figure>'''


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
    for r, (p, lo, hi) in zip(rows, calc):
        unit = r.get("unit", spec.get("unit", ""))
        zero = r["k"] == 0
        desc = f'{r["name"]}: {pc(p, d)}, {l10n.ci_label()} {rng(lo, hi, "%", d)}' + (', ' + T('charts.' + APPROX[approx_of(r)]) if approx_of(r) else "")
        svg = (f'<svg class="iv" viewBox="0 0 100 24" preserveAspectRatio="none" role="img" aria-label="{esc(desc)}">{refs}'
               f'<line class="c-whisker" x1="{pos(lo):.2f}" y1="12" x2="{pos(hi):.2f}" y2="12"/>'
               f'<line class="c-cap" x1="{pos(lo):.2f}" y1="7" x2="{pos(lo):.2f}" y2="17"/>'
               f'<line class="c-cap" x1="{pos(hi):.2f}" y1="7" x2="{pos(hi):.2f}" y2="17"/>'
               f'<path class="c-ring" d="M{pos(p):.2f} 12h0.01"/><path class="c-dot" d="M{pos(p):.2f} 12h0.01"/></svg>')
        ci = f'{l10n.ci_label()} {rng(lo, hi, "%", d)}'
        if zero:
            ci += ", " + T("charts.rule3_upper", v=pc(300 / r["n"], d))
        approx = approx_of(r)
        notes = [t for t in (r.get("note"), APPROX.get(approx)) if t]
        note = f'<span class="row-note">{esc(", ".join(notes))}</span>' if notes else ""
        mark = f' data-approx="{approx}"' if approx else ""
        out.append(f'''<tr>
        <th scope="row">{esc(r["name"])}{note}</th>
        <td class="plot">{svg}</td>
        <td class="num"><span class="ratio" data-k="{r["k"]}" data-n="{r["n"]}"{mark}><b>{pc(p, d)}</b> ({frac_text(r["k"], r["n"], approx)}{esc(unit)})<span class="ci">{ci}</span></span></td>
      </tr>''')
    out.append(f'''<tr class="iv-axis" aria-hidden="true"><td></td><td class="plot"><div class="iv-scale">{"".join(ticks)}</div></td><td></td></tr>''')
    body = "\n      ".join(out)
    return f'''<figure class="chart interval">
  <table class="rows" aria-label="{esc(spec.get("label", T("charts.ratio_ci")))}">
    <tbody>
      {body}
    </tbody>
  </table>
</figure>'''


def delta(spec):
    rows = spec["rows"]
    d = spec.get("decimals", 1)
    calc = []
    for r in rows:
        (k1, n1), (k2, n2) = r["a"], r["b"]
        lo, hi = newcombe(k1, n1, k2, n2)
        calc.append((100 * k1 / n1, 100 * k2 / n2, 100 * lo, 100 * hi))
    lines = spec.get("lines", [])
    edge_v = [abs(float(x["value"])) for x in lines]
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
    for r, (pa, pb, lo, hi) in zip(rows, calc):
        diff = pb - pa
        where = T("charts.all_above") if lo > 0 else T("charts.all_below") if hi < 0 else T("charts.includes_zero")
        if mde is not None:
            where += (T("charts.beyond_practical") if lo > mde or hi < -mde else
                      T("charts.within_practical") if -mde < lo and hi < mde else T("charts.practical_unknown"))
        desc = f'{r["name"]}: {T("charts.diff")} {pp(diff, d)}, {l10n.ci_label()} {rng(lo, hi, "%p", d, True)}, {where}'
        svg = (f'<svg class="iv" viewBox="0 0 100 24" preserveAspectRatio="none" role="img" aria-label="{esc(desc)}">{zero}'
               f'<line class="c-whisker" x1="{pos(lo):.2f}" y1="12" x2="{pos(hi):.2f}" y2="12"/>'
               f'<line class="c-cap" x1="{pos(lo):.2f}" y1="7" x2="{pos(lo):.2f}" y2="17"/>'
               f'<line class="c-cap" x1="{pos(hi):.2f}" y1="7" x2="{pos(hi):.2f}" y2="17"/>'
               f'<path class="c-ring" d="M{pos(diff):.2f} 12h0.01"/><path class="c-dot" d="M{pos(diff):.2f} 12h0.01"/></svg>')
        note = f'<span class="row-note">{esc(r["note"])}</span>' if r.get("note") else ""
        out.append(f'''<tr>
        <th scope="row">{esc(r["name"])}{note}</th>
        <td class="plot">{svg}</td>
        <td class="num"><span class="delta" data-from="{pa:.6g}" data-to="{pb:.6g}"><b>{pp(diff, d)}</b></span><span class="ci"><span data-ref="ci">{l10n.ci_label()} {rng(lo, hi, "%p", d, True)}</span>, {where}</span></td>
      </tr>''')
    out.append(f'''<tr class="iv-axis" aria-hidden="true"><td></td><td class="plot"><div class="iv-scale">{"".join(ticks)}</div></td><td></td></tr>''')
    body = "\n      ".join(out)
    return f'''<figure class="chart interval diffs">
  <table class="rows" aria-label="{esc(spec.get("label", T("charts.diff_ci")))}">
    <tbody>
      {body}
    </tbody>
  </table>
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
                      f'<b>{num(v)}{esc(unit)}</b> {ratio_span(v, total, 1, True, "")}</li>')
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
    events = {P.parse_date(e["d"])[0]: e["label"] for e in spec.get("events", [])}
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
            body = day_line(data, is_pct, fmt, events, spec.get("label", ""), dec)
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
                    T("charts.paren", a=f"{l10n.month_day(o[0])} {fmt(o[1])}", b=T("charts.expected", v=fmt(o[2])) + (", " + events[o[0]] if o[0] in events else "")) for o in top)))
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


def day_line(data, is_pct, fmt, events, label, dec=2):
    """Daily data has too many bars, so it is a line: daily values faint, the 7-day moving average strong, a dotted vertical line on event dates."""
    import periods as P
    width, top, plot_h = 400, 16, 104
    base = top + plot_h
    dates = [d for d, _ in data]
    raw = [(v[0] / v[1] if v[1] else None) if is_pct else v for _, v in data]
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
    marks = [f'<line class="c-axis" x1="0" y1="{base}" x2="{width}" y2="{base}"/>',
             f'<polyline class="c-line muted" points="{pts(shown_raw)}"/>', f'<polyline class="c-line" points="{pts(ma)}"/>']
    labels, legend = [], []
    for no, (d, name) in enumerate(sorted((d, n) for d, n in events.items() if d in dates), 1):
        i = dates.index(d)
        left = 100 * i / max(1, len(data) - 1)
        marks.append(f'<line class="c-event" x1="{xs(i):.1f}" y1="{top}" x2="{xs(i):.1f}" y2="{base}"/>')
        labels.append(f'<span class="c-evlabel" style="left:{left:.2f}%">{no}</span>')
        legend.append(f'<li><b>{no}</b> {l10n.month_day(d)} {esc(name)}</li>')
    axis = f'<span class="c-ylab" style="top:{ys(hi) - 7:.1f}px">{fmt(hi)}</span>'
    last_ma = next((v for v in reversed(ma) if v is not None), None)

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
    return (f'<div class="line-body" role="img" aria-label="{aria}">\n'
            f'      <div class="line-plot" style="height:{base}px">\n'
            f'        <svg class="line-marks" viewBox="0 0 {width} {base}" preserveAspectRatio="none" aria-hidden="true">{"".join(marks)}</svg>\n'
            f'        {axis}{"".join(labels)}\n      </div>\n'
            f'      <div class="line-x"><span>{d0.year}.{d0.month}.{d0.day}</span>'
            f'<span class="line-key"><i class="k-ma"></i>{T("charts.ma7")} <i class="k-raw"></i>{T("charts.daily")}</span>'
            f'<span>{d1.year}.{d1.month}.{d1.day}</span></div>\n'
            + (f'      <ol class="line-events">{"".join(legend)}</ol>\n' if legend else "")
            + (f'      <p class="note">{T("charts.clipped", list=", ".join(f"{l10n.month_day(dates[i])} " + (ratio_span(ks[i], ns[i], dec) if is_pct else fmt(raw[i])) for i in clipped[:5]) + (T("charts.more") if len(clipped) > 5 else ""))}.</p>\n' if clipped else "") + '    </div>\n'
            f'    <details class="table-view"><summary>{T("charts.table_14")}</summary>\n'
            f'      <table><tr><th scope="col">{T("charts.date")}</th><th scope="col">{T("charts.day_value")}</th><th scope="col">{T("charts.ma7")}</th></tr>\n        '
            + "\n        ".join(rows) + '\n      </table>\n    </details>')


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
    has_prev = any(q.get("prev") is not None for q in pts)
    vals = [v for q in pts for v in (q.get("value"), q.get("lo"), q.get("hi"), q.get("prev")) if v is not None] + [ln["value"] for ln in lines]
    lo_v, hi_v = min(vals), max(vals)
    pad = (hi_v - lo_v) * 0.12 or abs(hi_v) * 0.05 or 1
    ymin, ymax = lo_v - pad, hi_v + pad
    if is_pct or lo_v >= 0:
        ymin = max(0.0, ymin)
    width, top, plot_h = 220, 22, 100
    base = top + plot_h
    ypos = lambda v: base - plot_h * (v - ymin) / (ymax - ymin)
    slot = width / len(pts)
    cxs = [slot * (i + 0.5) for i in range(len(pts))]
    marks, labels, refs, xs, ns, rows, said, ref_ys, placed = [], [], [], [], [], [], [], [], []

    ref_texts = [f'{ln["label"]} {show_ref(ln["value"])}' for ln in lines]
    gutter = max(text_width(t) for t in ref_texts) + 6 if ref_texts else 0
    room = (CARD_MIN - gutter) / len(pts)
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

    for run in _runs(cxs, [(q.get("lo"), q.get("hi")) if q.get("lo") is not None else None for q in pts]):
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
    for run in _runs(cxs, [q.get("value") for q in pts]):
        marks.append(f'<polyline class="c-line" points="{" ".join(f"{x:.1f},{ypos(v):.1f}" for x, v in run)}"/>')

    def clear(lt):
        for _ in ref_ys:
            hit = [y for y in ref_ys if lt - 2 < y < lt + LABEL_H + 2]
            if not hit:
                break
            lt = min(hit) - 3 - LABEL_H
        return max(0.0, lt)

    shown = [q["value"] for q in pts if q.get("value") is not None]
    peak = max(shown) if shown else None
    for i, q in enumerate(pts):
        v, left, last = q.get("value"), 100 * cxs[i] / width, i == len(pts) - 1
        approx = approx_of(q)
        if v is None:
            note = esc(q.get("note", T("charts.no_value")))
            labels.append(f'<span class="c-note" style="left:{left:.2f}%;top:{base - 9 - LABEL_H:.1f}px">{note}</span>')
            rows.append(f'<tr><th scope="row">{esc(q["x"])}</th><td>{note}</td><td></td>{"<td></td>" if has_prev else ""}</tr>')
            xs.append(esc(q["x"]).replace("~", "~<wbr>"))
            ns.append("")
            continue
        y = ypos(v)
        if q.get("prev") is not None:
            labels.append(f'<span class="c-pt prev" style="left:{left:.2f}%;top:{ypos(q["prev"]):.1f}px"></span>')
        labels.append(f'<span class="c-pt{" last" if last else ""}" style="left:{left:.2f}%;top:{y:.1f}px"></span>')
        attrs = ""
        if is_pct and not q.get("reported"):
            attrs = f' data-k="{q["k"]}" data-n="{q["n"]}"'
        elif is_pct:
            attrs = ' data-ref="reported"'
        if i == 0 or last or (v == peak and len(pts) <= 8):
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
            cell, ci, ntext = f'{show(v)}{esc(unit)}', "", ""
        prev = ""
        if has_prev:
            if q.get("prev_k") is not None:
                prev = f'<td>{ratio_span(q["prev_k"], q["prev_n"], d)}</td>'
            elif q.get("prev") is not None:
                prev = f'<td>{show(q["prev"])}{"" if is_pct else esc(unit)}</td>'
            else:
                prev = "<td>-</td>"
        rows.append(f'<tr><th scope="row">{esc(q["x"])}</th><td>{cell}</td><td>{ci}</td>{prev}</tr>')
        xs.append(esc(q["x"]).replace("~", "~<wbr>"))
        ns.append(ntext)
    for ln in lines:
        kind = ref_kind(ln.get("kind", ""))
        rows.append(f'<tr><th scope="row">{esc(ln["label"])}</th><td><span data-ref="{kind}">{show_ref(ln["value"])}{"" if is_pct else esc(unit)}</span></td><td></td>{"<td></td>" if has_prev else ""}</tr>')
    cur_name, prev_name = spec.get("cur_label", T("charts.this_year")), spec.get("prev_label", T("charts.last_year"))
    head = (f'<tr><th scope="col">{T("charts.period")}</th><th scope="col">{T("charts.value")}</th><th scope="col">{l10n.ci_label()}</th>'
            + (f'<th scope="col">{esc(prev_name)}</th>' if has_prev else "") + "</tr>")
    key = ""
    if has_prev or is_pct:
        key = ('<p class="line-key">' + (f'<i class="k-ma"></i>{esc(cur_name)}' if has_prev else f'<i class="k-ma"></i>{T("charts.value")}')
               + (f'<i class="k-band"></i>{l10n.ci_label()}' if any(q.get("lo") is not None for q in pts) else "")
               + (f'<i class="k-prev"></i>{esc(prev_name)}' if has_prev else "") + "</p>")
    floor_note = f'<p class="c-axisnote">{T("charts.axis_from", v=f"<span data-ref=\"axis\">{show(ymin)}</span>")}</p>' if ymin > 0 else ""
    aria = esc(f'{spec.get("label", T("charts.values_by_period"))}: ' + ", ".join(said))
    side = f'\n    <div class="bars-refs">{"".join(refs)}</div>' if refs else ""
    below = _cells("c-x", xs, x_all) + (_cells("c-n", ns, fits(ns)) if is_pct else "")
    table = "\n      ".join([head] + rows)
    return f'''<figure class="chart bars line-ci">
  <div class="bars-body" role="img" aria-label="{aria}">
    <div class="bars-plot" style="height:{base}px">
      <svg class="bars-marks" viewBox="0 0 {width} {base}" preserveAspectRatio="none" aria-hidden="true">{"".join(marks)}</svg>
      {"".join(labels)}
    </div>{side}
    <div class="bars-x" style="--n:{len(pts)}">{below}</div>
  </div>
  {key}{floor_note}
  <details class="table-view"><summary>{T("charts.table_view")}</summary>
    <table>
      {table}
    </table>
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
        <td class="plot">{svg}</td>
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
        left.append(f'<span style="top:{la:.1f}px">{esc(p["name"])} {ratio_span(p["a"], ta, d, with_n=False)}</span>')
        right.append(f'<span style="top:{lb:.1f}px">{ratio_span(p["b"], tb, d, with_n=False)} {esc(p["name"])}</span>')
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
    <table>
      <tr><th scope="col">{T("charts.part")}</th><th scope="col">{esc(a_name)}</th><th scope="col">{esc(b_name)}</th></tr>
      {"".join(rows)}
    </table>
  </details>
</figure>'''


KINDS = {"line_ci": line_ci, "yoy_overlay": yoy_overlay, "dumbbell": dumbbell, "slope": slope, "bars": bars, "funnel": funnel, "interval": interval, "delta": delta, "stack": stack, "spark": spark, "periods": periods}


LISTS = {"line_ci": "points", "yoy_overlay": "points", "dumbbell": "rows", "slope": "parts", "bars": "points", "funnel": "steps", "interval": "rows", "delta": "rows", "stack": "parts", "spark": "values", "periods": "points"}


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
        pairs = [(it.get("k"), it["n"])] if it.get("n") is not None else []
        pairs += [tuple(it[s]) for s in ("a", "b") if isinstance(it.get(s), (list, tuple)) and len(it[s]) == 2]
        for k, n in pairs:
            if n <= 0:
                raise ValueError(f'"{where}" has denominator n = 0. For an empty period write "value":null')
            if k is not None and not 0 <= k <= n:
                raise ValueError(f'"{where}" needs 0 <= numerator k <= denominator n (got {k}/{n})')
    return KINDS[kind](spec)


def main(argv):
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
