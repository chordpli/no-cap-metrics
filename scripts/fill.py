#!/usr/bin/env python3
"""Puts a body file into the template (assets/template.html) and turns macros and chart specs into final markup. Standard library only.

It exists so ratios and CSS are never typed by hand. Give the numerator and denominator and it writes the value,
the interval and the attributes the checker reads. Run scripts/check afterwards. Macros go in text, never inside tag attributes.

Usage:
  python3 -I scripts/fill.py --skeleton --lang en > report.en.src.html  body skeleton (header, main, footer) with fixed labels in that language
                                                                        add --brief for one decision on a few metrics (main data-size="brief")
  python3 -I scripts/fill.py report.en.src.html --out report.en.html    put the body into the template and expand macros and charts
  python3 -I scripts/fill.py report.en.html                             a finished file (with <html>) is updated in place
  python3 -I scripts/fill.py report.en.src.html --dry                   show what each macro becomes, with line numbers, without writing
  Options: --title "<title>" (default: the body's h1), --lang <code> (ko, en, fr, de, ...)

Report language: --lang, else the language tag in the file name (name.fr.src.html), else <html lang> of a finished file,
else a guess from the letters (Hangul is ko, otherwise en). Fixed text, number format and checks follow locales/<code>/.

Skeleton placeholders are double square brackets [[instructions]]; replace them with text. Macros are double braces
{{name ...}}; put numbers in them. A macro-shaped placeholder such as {{r num/den}} is an error until it has numbers.

Macros (inside double braces). Type numbers as 1546, 1,546 or 10.5 whatever the report language. Examples show the English output;
other languages get their own decimal mark and units. ref prints its number as typed, so write that one as the report language does:
  r 210/1546            13.6%                                  measured rate
  rn 210/1546 devices   13.6% (210/1,546 devices)              rate with numerator and denominator
  rn 210/1546 users/devices   13.6% (210 users/1,546 devices)  different units, split with /
  rci 210/1546 devices  13.6% (210/1,546 devices, 95% CI 12.0–15.4%)
  ci 210/1546           12.0–15.4%                             95% Wilson interval only
  rule3 141             2.1%                                   95% upper bound for zero events (3/n)
  d 145>214 %           +47.6%                                 relative change. Unit %p gives the difference, x gives a multiple (two decimals by default), anything else the count difference
  d 248/2362>318/1546 %p   +10.1 pp                            the two rates may be written as fractions
  dci 248/2362>318/1546    +7.7–+12.5 pp                       95% interval of the difference of two rates (Newcombe)
  calc 210/1546-10% +%p    +3.6 pp                             your own arithmetic on numbers of the data table, worked out by the build: + - * / and parentheses.
                                                               Units: % and %p (times 100), x, a currency code (KRW), number (no unit), or the unit of a count. A + before the unit shows the plus sign too.
                                                               Every percentage has its sign (38.5%-36%), and a plain k/n is rn
  ref floor 10%         10%                                    a reference number or a value a script printed, kinds below
  src S20               S20                                    link to that row of the sources table
  cite S20 X03 D14      rows of the sources table (inside tbody)
  glossary              dt and dd rows for the terms used in the body, from the glossary of the report language. Wrapped in a folded box

Industry terms in body text (the "find" words of the glossary) are wrapped once per section in a dotted-underline tooltip (span.term).
Macro output, charts, links, code, and the sources and glossary sections are not wrapped (references/design.md section 11).
  r, rn, rci, ci, dci, rule3, d and calc take a decimal count at the end (r 4/214 2, d 248/2362>318/1546 %p 2).
  Write a difference (d ... %p) and its interval (dci) with the same decimals. The checker recomputes dci and flags a mismatch.
  Back-calculated numbers get a leading ~. rn ~16/~480 devices prints 3.3% (≈16/≈480 devices).
  Numerator only is ~5/57, denominator only 248/~2362. d and dci accept it too (d ~2362>1546 %), and the checker reads the mark.

ref kinds: target, floor, benchmark (industry value), ci (interval), calc (printed by a script and copied from the data table: review.py trace looks it up there),
           level (confidence level), param (design value), axis (axis tick), quote, reported (rate received without n: the text around it must say so. A figure the user quoted whose n you know is calc), example (illustrative assumption)

Chart specs (a chart replaces the spec. Kinds: bars, funnel, interval, delta, stack, spark and others. Fields: scripts/charts.py --help):
  <script type="application/json" data-chart="bars">{"label":"WAU","unit":"users","points":[...]}</script>

Blocks fill.py turns into markup (references/visual.md sections 6 and 15):
  <script type="application/json" data-metrics>[{"id":"d7","name":"D7 retention","floor":10,"target":20}]</script>
      the metric dictionary. Charts and rows that say "metric":"d7" take its name, floor and target; a second name or value stops the build
  <script type="application/json" data-events>[...]</script>   the period's changes (ledger.py events --json), numbered, with overlaps counted
  <script type="application/json" data-set="seg">{"steps":[...],"parts":[...]}</script>
      a named data block. A chart spec that says "from":"seg" starts from it, so four charts on one table cannot drift apart
  <h3 data-claim></h3>   a card title left empty takes the claim the chart below it computes from its numbers
      (funnel, step_change, leavers, funnel_small, step_table, opportunity, stage_mix); the checker holds the title to it
  <dd data-next="2">Review on Dec 10</dd>   inside a reading strip (dl.sowhat): next action 2 of the decision panel, copied in with its owner and due date
  <div class="diag">...</div>   in a metric, funnel or segment card: the three-tier ladder (reading, cause hypotheses, test action).
      div.dg-read[data-call] with p.dg-norm and p.dg-now; div.dg-hyp[id][data-conf] (2 or 3) with p.dg-claim, p.dg-for, p.dg-against,
      p.dg-split; one div.dg-test[data-hyp][data-by][data-next] with p.dg-do, p.dg-predict, p.dg-kill, p.dg-learn; optional
      div.dg-prev[data-result] for a test graded since the last report. Hypotheses are numbered H1..Hn, labels come from the locale
  Sections get data-q (now, why, do, trust) from their id, and the jump nav is regrouped into those four groups (Performance, Diagnosis, Recommendations, Methodology and caveats), with a rail for wide screens.
"""
import ast
import html
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True  # the skill folder may be shared or read-only
sys.path.insert(0, HERE)
import charts  # noqa: E402
import cite  # noqa: E402
from stats import Bad as StatsBad, evaluate, measure, formula, newcombe, spare_hundred, wilson  # noqa: E402
import l10n  # noqa: E402

TEMPLATE = os.path.join(os.path.dirname(HERE), "assets", "template.html")
MARKS = (("<!-- body start -->", "<!-- body end -->"),)
NAMES = "glossary|rci|rn|rule3|ref|cite|calc|src|dci|ci|r|d"
MACRO = re.compile(r"\{\{\s*(" + NAMES + r")(?:\s+([^{}]*?))?\s*\}\}")
CHART = re.compile(r'<script\s+type="application/json"\s+data-chart="([\w-]+)"\s*>(.*?)</script>', re.S)
EVENTS = re.compile(r'<script\s+type="application/json"\s+data-events\s*>(.*?)</script>', re.S)
DATASET = re.compile(r'<script\s+type="application/json"\s+data-set="([\w-]+)"\s*>(.*?)</script>[ \t]*\n?', re.S)
CLAIM = re.compile(r'<h3\b([^>]*?)\s+data-claim(?:="")?((?:\s[^>]*)?)>\s*</h3>')
FIG_CLAIM = re.compile(r'<figure\b[^>]*?\sdata-claim="([^"]*)"')
DATED = ("periods",)  # chart kinds whose specs take "events"
QUERY = re.compile(r'<pre\s+class="query"((?:\s+data-source="[^"]*")?)\s*>(.*?)</pre>', re.S)


def query_box(m):
    """A metric's query, folded, with a copy button: anyone can rerun the number."""
    src = re.search(r'data-source="([^"]*)"', m.group(1))
    text = html.unescape(re.sub(r"</?code[^>]*>", "", m.group(2))).strip("\n")
    label = html.escape(l10n.load()["charts"]["query"])
    where = f' <span class="q-src">{html.escape(html.unescape(src.group(1)))}</span>' if src and src.group(1) else ""
    return (f'<details class="query"><summary>{label}{where}</summary><div class="q-body">'
            f'<button type="button" class="q-copy">{html.escape(l10n.load()["js"]["copy"])}</button>'
            f'<pre><code>{html.escape(text, quote=False)}</code></pre></div></details>')


def gather_events(raw):
    """One numbered list from the report's event block and every chart's own events, so a number means the same change everywhere.
    Returns (events sorted by date with "no", errors)."""
    found, errors = [], []
    for m in EVENTS.finditer(raw):
        try:
            rows = json.loads(m.group(1))
            if not isinstance(rows, list):
                raise ValueError("it must be a JSON list")
        except ValueError as e:
            errors.append(f"event block: {e}")
            continue
        found += rows
    for m in CHART.finditer(raw):
        if m.group(1) in DATED:
            try:
                found += json.loads(m.group(2)).get("events", [])
            except (ValueError, AttributeError):
                pass  # chart_sub reports a bad spec
    out, seen = [], set()
    for e in found:
        if not isinstance(e, dict) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e.get("d", ""))) or not str(e.get("label", "")).strip():
            errors.append(f'event block: each event needs "d" (YYYY-MM-DD) and "label": {json.dumps(e, ensure_ascii=False)[:80]}')
            continue
        key = (e["d"], e["label"].strip().lower())
        if key in seen:
            continue
        seen.add(key)
        out.append(dict(e, label=e["label"].strip()))
    out.sort(key=lambda e: (e["d"], e["label"]))
    for no, e in enumerate(out, 1):
        e["no"] = no
    return out, errors


METRIC = re.compile(r'(<article\b[^>]*\bclass="metric"[^>]*>)(.*?)(</article>)', re.S)
READ = re.compile(r'[ \t]*<p class="metric-read">.*?</p>\n?', re.S)
VALUE = re.compile(r'<p class="metric-value">.*?</p>\n?', re.S)


def read_first(text):
    """In a metric row the reading comes right after the value, above the chart: its first sentence is the chart's title (visual.md section 5).
    Bodies that put the chart first are put in that order here, so the page does not depend on CSS to reorder them."""
    def one(m):
        body = m.group(2)
        v, r = VALUE.search(body), READ.search(body)
        if not v or not r or r.start() < v.end() or not body[v.end():r.start()].strip():
            return m.group(0)
        body = body[:r.start()] + body[r.end():]
        return m.group(1) + body[:v.end()] + r.group(0).rstrip("\n") + "\n" + body[v.end():] + m.group(3)
    return METRIC.sub(one, text)


GOAL = re.compile(r'<dd\b([^>]*\bdata-basis="([^"]*)"[^>]*)>(.*?)</dd>', re.S)
BASES = ("stated", "direction", "assumed")


def goal_basis(m, errors, line_of):
    """Label the goal with how firm it is, so a reader sees a guessed goal as a guess (X30)."""
    attrs, basis, body = m.groups()
    if basis not in BASES:
        errors.append(f'line {line_of(m.start())}: data-basis="{basis}" must be one of {", ".join(BASES)}')
        return m.group(0)
    if 'class="basis"' in body:
        return m.group(0)
    label = l10n.load()["sk"]["goal_basis"][basis]
    return f'<dd{attrs}>{body.rstrip()} <span class="basis">{html.escape(label.strip())}</span></dd>'


def event_section(events, bare=False, errors=None, drawn=False):
    """The event log that replaces the report's event block: a whole section, or only its table when the author wrote the section around the block.
    A change with others within 7 days of it cannot be marked as worked or made worse (Kohavi: no cause without a control).
    drawn: a chart of this report carries the numbers, so the note can point at its lines."""
    import datetime as _dt
    C = l10n.load()["charts"]
    D = l10n.load(l10n.DEFAULT)["charts"]
    kinds = C.get("ev_kinds", {})
    day = lambda s: l10n.month_day(_dt.date.fromisoformat(s))
    results = C.get("ev_results", {})
    moved_w = C.get("ev_moved") or D["ev_moved"]
    graded = any(e.get("expect") or e.get("metrics") or e.get("result") for e in events)
    measured = any(e.get("before") and e.get("after") for e in events)
    dates = [_dt.date.fromisoformat(e["d"]) for e in events]
    near = [sum(1 for j, d2 in enumerate(dates) if j != i and abs((d2 - d1).days) <= 7) for i, d1 in enumerate(dates)]
    items = []
    for e, over in zip(events, near):
        span = day(e["d"]) + (f' {l10n.load()["number"]["range"]} {day(e["end"])}' if e.get("end") else "")
        kind = f'<span class="ev-kind">{html.escape(kinds.get(e.get("kind", ""), e.get("kind", "")))}</span>' if e.get("kind") else ""
        ref = f'<a class="ev-ref" href="{html.escape(e["ref"])}">{html.escape(e.get("id") or "link")}</a>' if e.get("ref") else (f'<span class="ev-id">{html.escape(e["id"])}</span>' if e.get("id") else "")
        cells = ""
        res = e.get("result")
        if over and res in ("win", "loss"):
            msg = (f'event {e["no"]} ("{e["label"]}") is marked {res}, but {over} other changes fall within 7 days of it. '
                   f'Record the result as unknown (ledger.py check {e.get("id", "<id>")} --result unknown) and give "before" and "after" counts instead')
            if errors is not None:
                errors.append(msg)
        if measured:
            ba = ""
            if e.get("before") and e.get("after"):
                (k1, n1), (k2, n2) = e["before"], e["after"]
                lo, hi = newcombe(k1, n1, k2, n2)
                way = "flat" if lo <= 0 <= hi else "up" if lo > 0 else "down"
                ba = (f'<td class="num ev-ba">{charts.ratio_span(k1, n1, 1, True, "")}</td><td class="num ev-ba">{charts.ratio_span(k2, n2, 1, True, "")}</td>'
                      f'<td class="num ev-ba"><span class="delta" data-from="{100 * k1 / n1:.6g}" data-to="{100 * k2 / n2:.6g}">{l10n.pp(100 * (k2 / n2 - k1 / n1), 1)}</span>'
                      f'<span class="ci" data-ref="ci" data-dci="{k1}/{n1}>{k2}/{n2}">{l10n.span(100 * lo, 100 * hi, "%p", 1, sign=True)}</span>'
                      f'<span class="ev-over" data-moved="{way}">{html.escape(moved_w[way])}</span></td>')
            cells += ba or "<td></td><td></td><td></td>"
        if graded:
            aim = ", ".join(e.get("metrics") or [])
            aim = f'{html.escape(aim)}: {html.escape(e["expect"])}' if aim and e.get("expect") else html.escape(aim or e.get("expect") or "")
            word = f'<span class="ev-res" data-result="{html.escape(res)}">{html.escape(results.get(res, res))}</span>' if res else (html.escape(results.get("open", "")) if aim else "")
            note = f' {html.escape(e["note"])}' if res and e.get("note") else ""
            due = f'<span class="ev-over">{html.escape(C.get("ev_check_on") or D["ev_check_on"])} {html.escape(e["review"])}</span>' if e.get("review") and not res else ""
            cells += f'<td>{aim}</td><td>{word}{note}{due}</td>'
        overlap = f'<td class="num" data-overlap="{over}">{over}</td>'
        items.append(f'    <tr id="ev-{e["no"]}" data-overlap="{over}"><th scope="row">{e["no"]}</th><td><time datetime="{e["d"]}">{span}</time></td><td>{kind}</td>'
                     f'<td>{html.escape(e["label"])}</td>{overlap}{cells}<td>{ref}</td></tr>')
    groups, cur = [], []
    for e in events:
        if cur and (_dt.date.fromisoformat(e["d"]) - _dt.date.fromisoformat(cur[-1]["d"])).days > 7:
            groups.append(cur)
            cur = []
        cur.append(e)
    if cur:
        groups.append(cur)
    overlap = [", ".join(str(e["no"]) for e in g) for g in groups if len(g) > 1]
    notes = f'<p class="note">{html.escape(((C["ev_note_chart"] + " ") if drawn else "") + C["ev_note"])}</p>'
    if overlap:
        notes += f'\n  <p class="note">{html.escape(C["ev_overlap"].format(list="; ".join(overlap)))}</p>'
    w = lambda k: C.get(k) or D[k]
    cols = ["#", C["date"], C["ev_kind_h"], C["ev_change"], w("ev_overlap_h")]
    cols += [w("ev_before"), w("ev_after"), w("ev_diff")] if measured else []
    cols += [C["ev_expect"], C["ev_result"]] if graded else []
    cols.append(C["ev_ref"])
    head = "".join(f'<th scope="col">{html.escape(t)}</th>' for t in cols)
    table = (f'<div class="table-wrap"><table class="event-log">\n'
             f'    <thead><tr>{head}</tr></thead>\n    <tbody>\n' + "\n".join(items) + f'\n    </tbody>\n  </table></div>\n  {notes}')
    if bare:
        return table
    return f'<section id="events" class="block" data-q="do">\n  <h2>{html.escape(C["ev_log"])}</h2>\n  {table}\n</section>'
REFS = {"target", "floor", "benchmark", "ci", "calc", "level", "param", "axis", "quote", "reported", "example"}


class Bad(Exception):
    pass


def comma(v):
    return l10n.smart(v)


def plain(v):
    return f"{v:.0f}" if float(v).is_integer() else f"{v:g}"


FRAC = re.compile(r"\s*([~≈]?)([\d,.]+)\s*/\s*([~≈]?)([\d,.]+)\s*")


def typed(text):
    try:
        return l10n.read(text)
    except ValueError as e:
        raise Bad(str(e))


def frac(text):
    m = FRAC.fullmatch(text)
    if not m:
        raise Bad(f"not a numerator/denominator: {text}")
    k, n = typed(m.group(2)), typed(m.group(4))
    if n <= 0 or k < 0 or k > n:
        raise Bad(f"the denominator must be above 0 and the numerator at most the denominator: {text}")
    return k, n


def approx(*texts):
    """Which side was back-calculated (k numerator, n denominator, v a plain number), from a leading ~."""
    found = ""
    for text in texts:
        m = FRAC.fullmatch(text)
        if m:
            found += ("k" if m.group(1) else "") + ("n" if m.group(3) else "")
        elif text.strip()[:1] in ("~", "≈"):
            found += "v"
    return "".join(c for c in "knv" if c in found)


def mark(a):
    return f' data-approx="{a}"' if a else ""


def split_digits(args, default=1):
    parts = args.split()
    if len(parts) > 1 and re.fullmatch(r"\d", parts[-1]):
        return " ".join(parts[:-1]), int(parts[-1])
    return args, default


def ratio(args, with_n=False, with_ci=False):
    args, d = split_digits(args)
    parts = args.split(None, 1)
    k, n = frac(parts[0])
    a = approx(parts[0])
    unit = html.escape(parts[1].strip()) if len(parts) > 1 else ""
    ku, _, nu = unit.rpartition("/") if "/" in unit else ("", "", unit)
    gap = "" if l10n.lang() in ("ko", "ja", "zh") else " "
    ku, nu = (gap + ku if ku else ""), (gap + nu if nu else "")
    out = l10n.pct(100 * k / n, d)
    if with_n:
        inner = f'{"≈" if "k" in a else ""}{comma(k)}{ku}/\u2060{"≈" if "n" in a else ""}{comma(n)}{nu}'
        if with_ci:
            lo, hi = wilson(k, n)
            inner += f", {l10n.ci_label()} {l10n.span(100 * lo, 100 * hi, '%', d)}"
        out += f" ({inner})"
    return f'<span class="ratio" data-k="{plain(k)}" data-n="{plain(n)}"{mark(a)}>{out}</span>'


def value(text):
    text = text.strip().lstrip("~≈")
    if "/" in text:
        k, n = frac(text)
        return 100 * k / n
    m = re.fullmatch(r"([+−-]?)([\d.,]+)", text)
    if not m:
        raise Bad(f"not a number: {text}")
    return typed(m.group(2)) * (-1 if m.group(1) in ("-", "−") else 1)


def change(args):
    m = re.fullmatch(r"(\S+?)>(\S+)\s+([^\d\s]\S*(?:\s+[^\d\s]\S*)*)(?:\s+(\d))?", args)
    if not m:
        raise Bad(f"d takes 'before>after unit': {args}")
    before, after, unit = m.groups()[:3]
    try:
        unit = {"%": "%", "%p": "%p"}.get(l10n.share_unit(unit), unit)
    except ValueError as e:
        raise Bad(str(e))
    if before[-1] in "%％" and after[-1] in "%％" and unit in ("%", "%p"):  # 43%>45.2% %p, as in calc
        before, after = before[:-1], after[:-1]
    a, b = value(before), value(after)
    times = unit in ("x", "×", "배")
    d = int(m.group(4)) if m.group(4) else (2 if times else 1)  # a multiple uses two decimals, like stats.py change
    if unit == "%p":
        shown = l10n.pp(b - a, d)
    elif unit == "%":
        if a == 0:
            raise Bad("no relative change from a base of 0. Write the actual numbers")
        shown = l10n.pct(100 * (b - a) / a, d, sign=True)
    elif times:
        if a == 0:
            raise Bad("no multiple from a base of 0")
        shown = l10n.times(b / a, d)
    else:
        diff = round(b - a, 9)
        fit = 0 if float(diff).is_integer() else max(1, math.ceil(-math.log10(abs(diff))))  # 0.03 orders would read 0.0 with one decimal
        shown = l10n.num(diff, int(m.group(4)) if m.group(4) else fit, sign=True) + html.escape(charts.us(unit))
    g = lambda v: f"{v:.0f}" if float(v).is_integer() else f"{v:.6g}"
    return f'<span class="delta" data-from="{g(a)}" data-to="{g(b)}" data-d="{html.escape(f"{before}>{after}")}"{mark(approx(before, after))}>{shown}</span>'


def calc(args):
    """The author's own arithmetic, worked out here so the result is never typed. The formula stays in the tag: check works it out again, and
    review.py trace looks its numbers up in the data table."""
    try:
        expr, unit, signed, d = formula(args)
        written = l10n.share_unit(unit)
        if written not in ("%", "%p") and re.search(r"\s\+?[%％]\s*$", expr):
            raise Bad(f"this % could belong to the number or to the unit. Write 38.5% without a space, and the unit as % or %p: {args}")
        v, used, tree = evaluate(expr)
        v, what = round(v, 9), measure(tree)  # 0.07 * 100 is 7, not 7.000000000000001
    except (StatsBad, ValueError) as e:
        raise Bad(str(e))
    if written == "points":  # plain points: percentage points after a share, a count of their own after counts
        if what == "open" and 0 < abs(v) < 1:
            raise Bad(f"write %p for percentage points, or name the points, like NPS points: {args}")
        written = "%p" if what == "share" else None
    spare = unit not in ("number", "x", "×", "배") and spare_hundred(tree, bool(written))
    if spare:
        raise Bad(f"leave out the 100: {spare}. If this 100 is a count, write it as 100.0, and the same where it turns cents into dollars: {args}")
    if written:
        if what == "count":
            raise Bad(f"the unit {written} multiplies the result by 100, so give every percentage in the formula its sign, like 38.5%-36% or 1-95%*95%, and write a share of 0.42 as 42%: {args}")
        # a reader weighs a rate by its n. Above a million (mostly money) the n moves it by less than 0.1 points
        if written == "%" and re.fullmatch(r"[~≈+(\s]*[\d.,]+\s*[/÷]\s*[~≈]?[\d.,]+[)\s]*", expr) and v <= 1 and used[1][0] < 1e6:
            raise Bad(f"a rate stands with its numbers: {{{{rn {expr} users}}}}, or {{{{r {expr}}}}} where the denominator stands beside it")
        shown = (l10n.pct if written == "%" else l10n.pp)(100 * v, 1 if d is None else d, signed)
        # 9/3 or 11*40% in points is a slip. A difference is not: a ROAS of 3.5 against one of 2.2 is 130 points
        if abs(v) > 10 or written == "%p" and what == "open" and abs(v) > 1 and not isinstance(getattr(tree, "op", None), (ast.Add, ast.Sub)):
            raise Bad(f"this comes to {shown}. Check that the numbers are in one unit and every percentage has its sign. A real change this large reads better as a multiple, new/old with the unit x: {args}")
    elif what == "share" and unit not in ("number", "x", "×", "배"):
        raise Bad(f"the result is a share, so its unit is % or %p, not {unit}: {args}")
    elif unit in ("x", "×", "배"):
        shown = l10n.times(v, 2 if d is None else d)
    elif re.fullmatch(r"[A-Z]{3}", unit):
        money = l10n.money(abs(v), unit, d)
        shown = (l10n.num(-1 if v < 0 else 1, 0, signed)[:-1] if re.search("[1-9]", money) else "") + money
    else:
        # 0.034 orders a user would read 0.0 with one decimal
        fit = 0 if float(v).is_integer() or abs(v) >= 100 else 1 if abs(v) >= 1 else max(2, math.ceil(-math.log10(abs(v))))
        shown = l10n.num(v, fit if d is None else d, signed) + ("" if unit == "number" else html.escape(charts.us(unit)))
    a = "v" if re.search("[~≈]", expr) else ""
    return f'<span data-ref="calc" data-calc="{html.escape(args.strip())}"{mark(a)}>{"≈" if a else ""}{shown}</span>'


def expand(name, args, items):
    if name == "calc":
        return calc(args)
    if name == "r":
        return ratio(args)
    if name == "rn":
        return ratio(args, with_n=True)
    if name == "rci":
        return ratio(args, with_n=True, with_ci=True)
    if name == "ci":
        args, d = split_digits(args)
        k, n = frac(args)
        lo, hi = wilson(k, n)
        return f'<span data-ref="ci" data-ci="{plain(k)}/{plain(n)}"{mark(approx(args))}>{l10n.span(100 * lo, 100 * hi, "%", d)}</span>'
    if name == "dci":
        args, d = split_digits(args)
        m = re.fullmatch(r"(\S+?)>(\S+)", args.strip())
        if not m:
            raise Bad(f"dci takes 'k/n>k/n': {args}")
        (k1, n1), (k2, n2) = frac(m.group(1)), frac(m.group(2))
        lo, hi = newcombe(k1, n1, k2, n2)
        return (f'<span data-ref="ci" data-dci="{plain(k1)}/{plain(n1)}>{plain(k2)}/{plain(n2)}"{mark(approx(m.group(1), m.group(2)))}>'
                f'{l10n.span(100 * lo, 100 * hi, "%p", d, sign=True)}</span>')
    if name == "rule3":
        args, d = split_digits(args)
        try:
            n = l10n.read(args.strip())
        except ValueError as e:
            raise Bad(str(e) if "two ways" in str(e) else f"rule3 takes one sample size: {args}")
        if n <= 0:
            raise Bad("the sample size must be above 0")
        return f'<span data-ref="ci" data-bound="rule3" data-of="{plain(n)}">{l10n.pct(min(100.0, 300 / n), d)}</span>'
    if name == "d":
        return change(args)
    if name == "ref":
        kind, _, text = args.partition(" ")
        if kind not in REFS or not text.strip():
            raise Bad(f"ref takes 'kind text' and the kind is one of {', '.join(sorted(REFS))}: {args}")
        text = re.sub(r"\s*%p(?![A-Za-z])", lambda _: l10n.pp(0, 0, False)[1:], text.strip())  # the rest is printed as typed
        return f'<span data-ref="{kind}">{text}</span>'
    if name == "src":
        i = args.strip().upper()
        if i not in items:
            raise Bad(f"not an ID in the knowledge files: {args}")
        return f'<a class="cite" href="#src-{i}" title="{html.escape(items[i]["name"], quote=True)}">{i}</a>'
    if name == "cite":
        rows, seen = [], set()
        for raw in args.split():
            i = raw.upper()
            if i not in items:
                raise Bad(f"not an ID in the knowledge files: {raw}")
            if i not in seen:
                seen.add(i)
                rows.append(cite.row_html(items[i]))
        return "\n        ".join(rows)
    if name == "glossary":
        return "\x00GLOSSARY\x00"
    raise Bad(f"unknown macro: {name}")


def load_glossary():
    """Glossary table of the report language as dicts (preferred term, en, def, find words, avoid words)."""
    return l10n.glossary_rows()


def glossary_html(text):
    """dt and dd rows for the terms used in the body only, in table order."""
    plain_text = re.sub(r"<[^>]+>", " ", CODE.sub(" ", text))
    out = []
    for g in load_glossary():
        if any(l10n.term_rx(w, inflected=True).search(plain_text) for w in g["find"]):
            en = f' <span class="en">{html.escape(g["en"])}</span>' if g["en"] and g["en"] != g["term"] else ""
            out.append(f'<dt>{html.escape(g["term"])}</dt><dd>{html.escape(g["def"])}{en}</dd>')
    return "\n    ".join(out) or f'<dt>{l10n.t("fill.glossary_empty_dt")}</dt><dd>{l10n.t("fill.glossary_empty_dd")}</dd>'


VOID = {"br", "img", "meta", "link", "input", "hr", "wbr", "source", "col", "area", "base", "param", "track", "embed"}
NO_TERM_TAGS = {"script", "style", "svg", "code", "pre", "a", "button", "summary", "title", "q", "blockquote", "nav", "figure", "textarea", "select", "option", "head", "dt"}
NO_TERM_CLASS = {"term", "ratio", "delta", "badge", "certainty", "kpi-value", "metric-value", "conf-bars", "src", "glossary-box"}
NO_TERM_SECTIONS = {"sources", "glossary"}
TAG = re.compile(r"<!--.*?-->|<(/?)([a-zA-Z][a-zA-Z0-9-]*)([^>]*)>", re.S)
WORD_CHARS = "가-힣A-Za-zÀ-ÿ0-9"


def term_table():
    """(find word, glossary row) pairs, longest first so a longer phrase wins over a word inside it."""
    rows = []
    for g in load_glossary():
        for w in g["find"]:
            if len(w) >= 2 and re.match(r"[가-힣A-Za-zÀ-ÿ]", w):
                rows.append((w, g))
    rows.sort(key=lambda r: -len(r[0]))
    return rows


def term_pattern(rows):
    parts = []
    for w, _ in rows:
        # In Korean a term followed by -하다 is used as a verb, so it is not wrapped
        tail = r"(?![A-Za-zÀ-ÿ0-9])" if re.search(r"[A-Za-zÀ-ÿ0-9]$", w) else r"(?![하해했할한합])"
        parts.append(rf"(?<![{WORD_CHARS}]){re.escape(w)}{tail}")
    return re.compile("|".join(parts)) if parts else None


TERMS_PER_SECTION = 12  # underline cap per section, first terms first


def wrap_terms(text):
    """Wraps industry terms in body text in a dotted-underline tooltip (span.term): once per term per section, at most 12 per section.
    Skips macro output, charts, code, links, and the sources and glossary sections. Terms already wrapped count as seen. (HTML, count)"""
    rows = term_table()
    pat = term_pattern(rows)
    if pat is None:
        return text, 0
    by_word = {w: g for w, g in rows}
    out, stack, seen, section, last, added = [], [], {}, "top", 0, 0
    body = re.search(r"<body[^>]*>", text)
    start = body.end() if body else 0
    out.append(text[:start])
    last = start

    def skipping():
        return section in NO_TERM_SECTIONS or any(s for s in stack if s[1])

    def wrap_text(chunk):
        nonlocal added
        if not chunk.strip() or skipping():
            return chunk
        done = seen.setdefault(section, set())

        def one(m):
            nonlocal added
            g = by_word[m.group(0)]
            if g["term"] in done or len(done) >= TERMS_PER_SECTION:
                return m.group(0)
            done.add(g["term"])
            added += 1
            en = g["en"] if g["en"] and g["en"] != g["term"] else ""
            return (f'<span class="term" tabindex="0" data-term="{html.escape(g["term"])}" data-en="{html.escape(en)}" '
                    f'data-def="{html.escape(g["def"])}">{m.group(0)}</span>')
        return pat.sub(one, chunk)

    while True:
        m = TAG.search(text, last)
        if m is None:
            break
        out.append(wrap_text(text[last:m.start()]))
        last = m.end()
        out.append(m.group(0))
        if m.group(0).startswith("<!--"):
            continue
        close, name, attrs = m.group(1), (m.group(2) or "").lower(), m.group(3) or ""
        if close:
            while stack:
                top = stack.pop()
                if top[0] == name:
                    if name in ("section", "header", "footer"):
                        section = "top"
                    break
            continue
        if name in VOID or attrs.rstrip().endswith("/"):
            continue
        cls = set((re.search(r'class="([^"]*)"', attrs) or [None, ""])[1].split())
        if name in ("section", "header", "footer"):
            sid = re.search(r'id="([^"]*)"', attrs)
            section = sid.group(1) if sid else name
        if "term" in cls:
            dt = re.search(r'data-term="([^"]*)"', attrs)
            if dt:
                seen.setdefault(section, set()).add(html.unescape(dt.group(1)))
        skip = (name in NO_TERM_TAGS or bool(cls & NO_TERM_CLASS) or any(c.startswith(("c-", "iv-")) for c in cls)
                or re.search(r"\sdata-(ref|dci|k|from)=", attrs) is not None)
        if name in ("script", "style"):
            end = text.find(f"</{name}>", m.end())
            if end != -1:
                out.append(text[m.end():end])
                last = end
            continue
        stack.append((name, skip))
    out.append(wrap_text(text[last:]))
    return "".join(out), added


ALWAYS_SECTIONS = {"verdict", "kpis", "decision", "context", "summary", "conditions", "gaps", "sources", "glossary"}  # gap rows are filtered per tr[data-roles]
ALWAYS_WORDS = ("srm", "guardrail")  # trust warnings show for every role
BLOCK_CLASSES = {"metric", "trap", "card"}


# The evidence falls into four groups, in this order (Minto: the reader's questions; the proto's menu). A section says which with data-q;
# without it the id decides, and an id that is not listed stays with the group of the section before it.
QUESTIONS = ("now", "why", "do", "trust")
Q_OF = {"context": "now", "summary": "now", "signals": "now", "pace": "now", "metrics": "now",
        "tree": "why", "funnel": "why", "usage": "why", "cohort": "why", "breakdown": "why", "segments": "why",
        "events": "do", "experiments": "do",
        "conditions": "trust", "traps": "trust", "gaps": "trust", "sources": "trust", "glossary": "trust", "appendix": "trust"}
SECTION = re.compile(r'<section\b([^>]*\bclass="[^"]*\bblock\b[^"]*"[^>]*)>(.*?)</section>', re.S)
JUMP = re.compile(r'<nav class="jump"([^>]*)>(.*?)</nav>', re.S)
RAIL = re.compile(r'\n<nav class="rail" id="rail".*?</nav>', re.S)
CHIP_MAX = 14  # a state word wider than this many full-width characters stays in its section; the menu keeps the shape only


def chip_fits(word):
    """Latin letters are about half as wide as Hangul or kana, so a Latin state word may be about twice as long."""
    return sum(1.0 if ord(ch) > 0x2e7f else 0.55 for ch in word) <= CHIP_MAX


BACK = ("conditions", "traps", "sources", "glossary")


def fold_brief(text):
    """A brief ends where its evidence ends. Definitions, caveats, sources and terms stay in the file, each as one closed line that states its claim,
    and the diagnosis ladder closes to its leading cause. A reader who doubts a number opens the line; a link to anything inside opens it too."""
    if 'class="back-box"' in text:
        return text
    def section(m):
        head, body = m.group(1), m.group(2)
        h2 = re.search(r"\s*<h2\b[^>]*>.*?</h2>", body, re.S)
        if not h2:
            return m.group(0)
        body = body.replace(h2.group(0), "", 1)
        line = ""
        take = re.search(r'\s*<p class="takeaway">(.*?)</p>', body, re.S)
        if take:
            body, line = body.replace(take.group(0), "", 1), take.group(1)
        box = re.search(r'<details class="(?:sources|glossary)-box"><summary>(.*?)</summary>(.*)</details>', body, re.S)
        if box:  # one click, not two
            body, line = body[:box.start()] + box.group(2) + body[box.end():], box.group(1)
        line = f' <span class="takeaway">{line}</span>' if line else ""
        return (re.sub(r'class="block\b', 'class="block back', head, count=1)
                + f'<details class="back-box"><summary>{h2.group(0).strip()}{line}</summary>{body}</details></section>')

    for i in BACK:
        text = re.sub(rf'(<section\b[^>]*\bid="{i}"[^>]*>)(.*?)</section>', section, text, count=1, flags=re.S)
    sk, out, at = l10n.load()["sk"], [], 0
    for m in re.finditer(r'<div class="diag" data-dg="1">', text):
        end = _close_at(text, m.start(), "div")
        if end < 0 or m.start() < at:
            continue
        block = text[m.start():end]
        lead = re.search(r'data-lead="1".*?<b class="dg-hno">(H\d)</b> <span class="dg-ctext">(.*?)</span><span class="dg-conf"', block, re.S)
        claim = re.sub(r"<[^>]+>", "", lead.group(2)).strip() if lead else ""
        claim = f" {html.escape(sk['dg_lead'])} {lead.group(1)}: {claim}" if claim and "%" not in claim else ""  # named as under test, so it is not read as found
        out += [text[at:m.start()], f'<details class="diag-box"><summary><b>{html.escape(sk["dg_aria"])}</b>{claim}</summary>{block}</details>']
        at = end
    return "".join(out) + text[at:]


def label_options(text):
    """Copies the column heads of the options table onto its cells, so the phone layout can show each option as a labelled block."""
    def panel(m):
        block = m.group(0)
        heads = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<th\b[^>]*scope=\"col\"[^>]*>(.*?)</th>", block, re.S)][1:]
        def row(r):
            at = iter(heads)
            return re.sub(r"<td\b(?![^>]*data-label)", lambda t: f'<td data-label="{next(at, "")}"', r.group(0))
        return re.sub(r"<tbody>.*?</tbody>", lambda b: re.sub(r"<tr\b.*?</tr>", row, b.group(0), flags=re.S), block, flags=re.S)
    return re.sub(r'<div class="panel options">.*?</table>', panel, text, flags=re.S)


def question_nav(text):
    """Groups the contents into the four groups, gives each link the state of its section, and builds the rail for wide screens.
    Returns the text with data-q on every evidence section, the jump nav regrouped in place and the rail as the first thing in main."""
    sk = l10n.load()["sk"]
    text = RAIL.sub("", text)
    info, last_q = {}, "now"

    def tag(m):
        nonlocal last_q
        attrs, inner = m.group(1), m.group(2)
        sid = _attr(attrs, "id") or ""
        q = _attr(attrs, "data-q")
        if q not in QUESTIONS:
            q = Q_OF.get(sid, last_q)
            attrs = re.sub(r'\s*data-q="[^"]*"', "", attrs) + f' data-q="{q}"'
        last_q = q
        judge = re.search(r'class="sw-judge".*?class="badge" data-status="(\w+)"[^>]*>(.*?)</', inner, re.S)
        chip = _attr(attrs, "data-chip")
        word = chip if chip is not None else (_plain(judge.group(2)).strip() if judge else "")
        info[sid] = (q, judge.group(1) if judge else "", word if chip_fits(word) else "")
        return f"<section{attrs}>{inner}</section>"

    a, b = text.find("<main"), text.rfind("</main>")
    if a < 0 or b < 0:
        return text
    text = text[:a] + SECTION.sub(tag, text[a:b]) + text[b:]
    nav = JUMP.search(text)
    if not nav:
        return text
    links = []
    for m in re.finditer(r'<a href="#([^"]+)"[^>]*>(.*?)</a>', nav.group(2), re.S):
        label = re.sub(r'<i class="q-chip".*?</i>', "", m.group(2), flags=re.S).strip()
        if m.group(1) not in [x[0] for x in links]:
            links.append((m.group(1), label))
    if re.search(r'<section\b[^>]*\bid="verdict"', text) and "verdict" not in [x[0] for x in links]:
        # First link back to the verdict: after the evidence a reader returns to the decision in one step
        links.insert(0, ("verdict", html.escape(sk["verdict"])))
    has_decision = re.search(r'<section\b[^>]*\bid="decision"', text) is not None
    if has_decision and "decision" not in [x[0] for x in links]:
        links.append(("decision", html.escape(sk["decision_aria"])))
    groups = {q: [] for q in QUESTIONS}
    lead = []
    for sid, label in links:
        if sid == "verdict":
            lead.append((sid, label))
        elif sid == "decision":
            groups["do"].insert(0, (sid, label))
        else:
            groups[info.get(sid, (Q_OF.get(sid, "trust"),))[0]].append((sid, label))

    def chip(sid):
        q, status, word = info.get(sid, ("", "", ""))
        if not status:
            return ""
        return f'<i class="q-chip" data-status="{status}">' + (f'<span class="q-chip-t">{html.escape(word)}</span>' if word else "") + "</i>"

    bar_items = [f'<a href="#{sid}">{label}</a>' for sid, label in lead]
    rail_groups = []
    for q in QUESTIONS:
        if not groups[q]:
            continue
        name = html.escape(sk["q_" + q])
        bar_items.append(f'<span class="jump-q">{name}</span>' + "".join(f'<a href="#{sid}">{label}{chip(sid)}</a>' for sid, label in groups[q]))
        rail_groups.append(f'  <div class="rail-q"><p class="rail-qh">{name}</p>\n    '
                           + "\n    ".join(f'<a href="#{sid}"><span>{label}</span>{chip(sid)}</a>' for sid, label in groups[q]) + "\n  </div>")
    new_nav = f'<nav class="jump"{nav.group(1)}>\n  ' + "".join(bar_items) + "</nav>"
    text = text[:nav.start()] + new_nav + text[nav.end():]
    verdict = re.search(r'<section\b[^>]*\bid="verdict"[^>]*>(.*?)</section>', text, re.S)
    memo = ""
    if verdict:
        badge = re.search(r'<p class="badge" data-status="(\w+)"[^>]*>(.*?)</p>', verdict.group(1), re.S)
        line = re.search(r'<p class="verdict-line"[^>]*>(.*?)</p>', verdict.group(1), re.S)
        if badge and line:
            memo = (f'  <a class="rail-verdict" href="#verdict"><span class="badge" data-status="{badge.group(1)}">{html.escape(_plain(badge.group(2)).strip())}</span>'
                    f'<span class="rail-vline">{html.escape(" ".join(_plain(line.group(1)).split()))}</span></a>\n')
    rail = f'<nav class="rail" id="rail" aria-label="{html.escape(sk["rail_aria"])}">\n{memo}' + "\n".join(rail_groups) + "\n</nav>"
    m = re.search(r"<main[^>]*>", text)
    return text[:m.end()] + "\n" + rail + text[m.end():]


def load_sets(raw, errors):
    """Named data blocks of the body: {name: object}. A chart spec takes one with "from": "<name>" and adds its own fields on top."""
    out = {}
    for m in DATASET.finditer(raw):
        try:
            data = json.loads(m.group(2))
            if not isinstance(data, dict):
                raise ValueError("it must be a JSON object")
        except ValueError as e:
            errors.append(f'data block data-set="{m.group(1)}": {e}')
            continue
        if m.group(1) in out:
            errors.append(f'data block data-set="{m.group(1)}" is defined twice')
        out[m.group(1)] = data
    return out


def with_set(spec, sets):
    """A spec with "from": "<name>" is the named data block plus the spec's own fields (the spec wins)."""
    if not isinstance(spec, dict):
        return spec
    if spec.get("from") is not None:
        name = spec.pop("from")
        if name not in sets:
            raise Bad(f'"from": "{name}" names no data block. Add <script type="application/json" data-set="{name}"> to the body')
        spec = {**json.loads(json.dumps(sets[name])), **spec}
    for o in spec.get("options", []) if isinstance(spec.get("options"), list) else []:
        if isinstance(o, dict) and isinstance(o.get("spec"), dict):
            o["spec"] = with_set(o["spec"], sets)
    return spec


def fill_claims(text, errors):
    """An empty <h3 data-claim> takes the claim the next chart computed from its own numbers, so the title cannot say what the data does not."""
    stop = re.compile(r"<h3\b|</section>")

    def one(m):
        nxt, end = FIG_CLAIM.search(text, m.end()), stop.search(text, m.end())
        if nxt is None or (end is not None and end.start() < nxt.start()):
            errors.append("an <h3 data-claim> has no chart after it that computes a claim "
                          "(funnel, step_change, leavers, funnel_small, step_table, opportunity, stage_mix). Write the title as a sentence by hand")
            return m.group(0)
        return f'<h3{m.group(1)} data-claim="1"{m.group(2) or ""}>{html.unescape(nxt.group(1))}</h3>'
    return CLAIM.sub(one, text)


NEXT = re.compile(r'<dd\b([^>]*)\bdata-next="([^"]*)"([^>]*)>(.*?)</dd>', re.S)


def link_actions(text, errors):
    """A section's "now what" that leads to a next action of the decision panel takes that action's text, owner and due date from the panel,
    so an action is written once and every section that needs it points at the same one."""
    panel = re.search(r'<div class="panel next">.*?<ol>(.*?)</ol>', text, re.S)
    acts = re.findall(r"<li>(.*?)</li>", panel.group(1), re.S) if panel else []
    sk = l10n.load()["sk"]

    def one(m):
        before, n, after, inner = m.groups()
        if "data-next-done" in before + after:
            return m.group(0)
        if not n.isdigit() or not 1 <= int(n) <= len(acts):
            errors.append(f'data-next="{n}": the decision panel has {len(acts)} next actions. Give the number of the action this section leads to')
            return m.group(0)
        act = acts[int(n) - 1]
        what = re.search(r'<span class="what">(.*?)</span>', act, re.S)
        meta = re.findall(r"<span>(.*?<b>.*?</b>)</span>", act, re.S)[:2]
        extra = inner.strip()
        return (f'<dd{before}data-next="{n}" data-next-done="1"{after}><p><a class="sw-ref" href="#decision">{html.escape(sk["sw_next"].format(n=n))}</a>'
                f'<span class="what">{what.group(1).strip() if what else ""}</span></p>'
                f'<p class="meta">{"".join(f"<span>{x}</span>" for x in meta)}</p>' + (f'<p class="sw-more">{extra}</p>' if extra else "") + "</dd>")
    return NEXT.sub(one, text)


DG_OPEN = re.compile(r'<div\s+class="diag"\s*>')
DG_CHILD = re.compile(r'<div\b([^>]*)>')
CALLS = ("good", "warn", "bad", "hold")
CONFS = ("high", "mid", "low")
RESULTS = ("supported", "refuted", "unclear")


def _balanced(text, start):
    """End index of the <div> opened at start, counting nested divs."""
    depth = 0
    for m in re.finditer(r"<div\b[^>]*>|</div>", text[start:]):
        depth += 1 if m.group(0) != "</div>" else -1
        if depth == 0:
            return start + m.end()
    return -1


def _children(inner):
    """Top-level <div> children of a block: (classes, attrs string, inner html)."""
    out, pos = [], 0
    while True:
        m = DG_CHILD.search(inner, pos)
        if not m:
            return out
        end = _balanced(inner, m.start())
        if end < 0:
            return out
        cls = re.search(r'\bclass="([^"]*)"', m.group(1))
        out.append(((cls.group(1) if cls else "").split(), m.group(1), inner[m.end():end - len("</div>")]))
        pos = end


def _field(inner, cls):
    m = re.search(rf'<p\s+class="{cls}"\s*>(.*?)</p>', inner, re.S)
    return m.group(1).strip() if m else ""


def _attr_of(attrs, name):
    m = re.search(rf'(?<![\w-]){name}="([^"]*)"', attrs)
    return m.group(1) if m else ""


def render_diag(inner, acts, errors):
    """One author block (div.diag) as the three-tier ladder: reading, cause hypotheses, test action (references/visual.md section 16)."""
    sk = l10n.load()["sk"]
    esc = html.escape
    kids = _children(inner)
    read = next((k for k in kids if "dg-read" in k[0]), None)
    hyps = [k for k in kids if "dg-hyp" in k[0]]
    tests = [k for k in kids if "dg-test" in k[0]]
    prevs = [k for k in kids if "dg-prev" in k[0]]

    def rows(pairs):
        return '<dl class="dg-rows">' + "".join(f'<div><dt>{esc(sk[key])}</dt><dd class="{cls}">{val}</dd></div>' for key, cls, val in pairs) + "</dl>"

    def step(n, key, extra=""):
        return f'<p class="dg-h"><span class="dg-step" aria-hidden="true">{n}</span>{esc(sk[key])}{extra}</p>'

    out = ['<div class="diag" data-dg="1">']
    for _, attrs, body in prevs:
        res = _attr_of(attrs, "data-result")
        if res not in RESULTS:
            errors.append(f'div.dg-prev data-result="{res}": use supported, refuted or unclear')
        text = re.sub(r"^<p>(.*)</p>$", r"\1", body.strip(), flags=re.S)
        out.append(f'<p class="dg-prev" data-result="{esc(res)}"><span class="dg-res">{esc(sk["dg_prev"])}: {esc(sk.get("dg_" + res, res))}</span> {text}</p>')
    if read is not None:
        call = _attr_of(read[1], "data-call")
        if call not in CALLS:
            errors.append(f'div.dg-read data-call="{call}": use good, warn, bad or hold')
        chip = f'<span class="badge" data-status="{esc(call)}">{esc(sk.get("dg_call_" + call, call))}</span>'
        out.append(f'<div class="dg-tier dg-read" data-call="{esc(call)}">' + step(1, "dg_read", chip)
                   + rows([("dg_norm", "dg-norm", _field(read[2], "dg-norm")), ("dg_now", "dg-now", _field(read[2], "dg-now"))]) + "</div>")
    target = _attr_of(tests[0][1], "data-hyp") if tests else ""
    numbers = {}
    if hyps:
        items = []
        for i, (_, attrs, body) in enumerate(hyps, 1):
            hid, conf = _attr_of(attrs, "id"), _attr_of(attrs, "data-conf")
            numbers[hid] = f"H{i}"
            if conf not in CONFS:
                errors.append(f'div.dg-hyp id="{hid}" data-conf="{conf}": use high, mid or low')
            lead = bool(hid) and hid == target
            conf_word = f'{sk["conf"]} {sk.get("conf_" + conf, conf)}'
            items.append(
                f'<div class="dg-hyp" role="listitem" id="{esc(hid)}" data-conf="{esc(conf)}"' + (' data-lead="1"' if lead else "") + ">"
                f'<p class="dg-claim"><b class="dg-hno">H{i}</b> <span class="dg-ctext">{_field(body, "dg-claim")}</span>'
                f'<span class="dg-conf" data-level="{esc(conf)}">{esc(conf_word)}</span>'
                + (f'<span class="dg-lead">{esc(sk["dg_lead"])}</span>' if lead else "") + "</p>"
                f'<details class="dg-ev"><summary>{esc(sk["dg_evidence"])}</summary>'
                + rows([("dg_for", "dg-for", _field(body, "dg-for")), ("dg_against", "dg-against", _field(body, "dg-against")),
                        ("dg_split", "dg-split", _field(body, "dg-split"))]) + "</details></div>")
        out.append('<div class="dg-tier dg-hyps">' + step(2, "dg_hyps") + '<div class="dg-list" role="list">' + "".join(items) + "</div></div>")
    for _, attrs, body in tests:
        hyp, by, nxt = _attr_of(attrs, "data-hyp"), _attr_of(attrs, "data-by"), _attr_of(attrs, "data-next")
        if hyp not in numbers:
            errors.append(f'div.dg-test data-hyp="{hyp}" points at no hypothesis of its block. Give it the id of one div.dg-hyp')
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", by):
            errors.append(f'div.dg-test data-by="{by}": write the date the prediction is checked as YYYY-MM-DD')
        ref = f'<a class="dg-ref" href="#{esc(hyp)}">{esc(sk["dg_tests"].format(h=numbers.get(hyp, "?")))}</a>'
        meta = [f'<span>{esc(sk["dg_by"])} <time datetime="{esc(by)}">{esc(by)}</time></span>']
        if nxt:
            if not nxt.isdigit() or not 1 <= int(nxt) <= len(acts):
                errors.append(f'div.dg-test data-next="{nxt}": the decision panel has {len(acts)} next actions')
            else:
                meta.insert(0, f'<a class="sw-ref" href="#decision">{esc(sk["sw_next"].format(n=nxt))}</a>')
        out.append(f'<div class="dg-tier dg-test" data-hyp="{esc(hyp)}" data-by="{esc(by)}"' + (f' data-next="{esc(nxt)}"' if nxt else "") + ">"
                   + step(3, "dg_test", ref)
                   + rows([("dg_do", "dg-do", _field(body, "dg-do")), ("dg_predict", "dg-predict", _field(body, "dg-predict")), ("dg_kill", "dg-kill", _field(body, "dg-kill"))]
                          + ([("dg_unclear", "dg-unclear", _field(body, "dg-unclear"))] if _field(body, "dg-unclear") else [])
                          + [("dg_learn", "dg-learn", _field(body, "dg-learn"))])
                   + f'<p class="meta dg-meta">{"".join(meta)}</p></div>')
    out.append("</div>")
    return "\n".join(out)


def owner_line(text):
    """The decision owner of the threshold (data-owner) is shown at its end, so the date in the threshold has a person who decides on it."""
    def one(m):
        attrs, inner = m.group(1), m.group(2)
        who = _attr_of(attrs, "data-owner")
        if not who or 'class="th-owner"' in inner:
            return m.group(0)
        label = html.escape(l10n.load()["sk"]["decision_owner"])
        return f'<p class="threshold"{attrs}>{inner} <span class="th-owner">{label}: {html.escape(who)}</span></p>'
    return re.sub(r'<p class="threshold"([^>]*)>(.*?)</p>', one, text, flags=re.S)


DESIGNS = ("observational", "randomized")


def design_notes(text, errors):
    """A section that compares segments says whether the groups were assigned at random. An observational one gets a note that its
    differences are associations, not effects (references/frameworks.md section 10)."""
    def one(m):
        attrs = m.group(1)
        design = _attr_of(attrs, "data-design")
        if not design:
            return m.group(0)
        if design not in DESIGNS:
            errors.append(f'section data-design="{design}": use observational or randomized')
            return m.group(0)
        end = text.find("</section>", m.end())
        if 'class="note design-note"' in text[m.end():end if end > 0 else len(text)]:
            return m.group(0)
        note = html.escape(l10n.load()["sk"]["design_" + ("obs" if design == "observational" else "rand")])
        tail = m.group(2)
        return f'<section{attrs}>{tail}\n  <p class="note design-note" data-design="{design}">{note}</p>'
    return re.sub(r'<section([^>]*\bdata-design="[^"]*"[^>]*)>(\s*<h2>.*?</h2>(?:\s*<p class="takeaway">.*?</p>)?)', one, text, flags=re.S)


def diag_blocks(text, errors):
    """Every author-written div.diag becomes the rendered ladder. A rendered one (data-dg) is left alone, so a rebuild changes nothing."""
    panel = re.search(r'<div class="panel next">.*?<ol>(.*?)</ol>', text, re.S)
    acts = re.findall(r"<li>(.*?)</li>", panel.group(1), re.S) if panel else []
    out, pos = [], 0
    notes = [(c.start(), c.end()) for c in re.finditer(r"<!--.*?-->", text, re.S)]
    for m in DG_OPEN.finditer(text):
        if m.start() < pos or any(a <= m.start() < b for a, b in notes):
            continue
        end = _balanced(text, m.start())
        if end < 0:
            errors.append("a div.diag is not closed")
            break
        out.append(text[pos:m.start()])
        out.append(render_diag(text[m.end():end - len("</div>")], acts, errors))
        pos = end
    out.append(text[pos:])
    return "".join(out)


METRICS = re.compile(r'<script\s+type="application/json"\s+data-metrics\s*>(.*?)</script>', re.S)
M_KEYS = ("name", "code", "floor", "target", "higher", "role", "unit", "target_basis", "neutral", "count")
M_STRICT = ("name", "floor", "target")


def load_metrics(raw, errors):
    """The metric dictionary of the report: {id: definition}. One place holds each metric's name, numerator, denominator and baselines."""
    out = {}
    for m in METRICS.finditer(raw):
        try:
            rows = json.loads(m.group(1))
            if not isinstance(rows, list):
                raise ValueError("it must be a JSON list")
        except ValueError as e:
            errors.append(f"metric dictionary: {e}")
            continue
        for r in rows:
            if not isinstance(r, dict) or not r.get("id") or not r.get("name"):
                errors.append(f'metric dictionary: each metric needs "id" and "name": {json.dumps(r, ensure_ascii=False)[:80]}')
            elif r["id"] in out:
                errors.append(f'metric dictionary: "{r["id"]}" is defined twice')
            else:
                out[r["id"]] = r
    return out


def apply_metrics(kind, spec, metrics):
    """Fills a chart spec from the dictionary wherever it says "metric": "<id>", and refuses a second name, floor or target for the same metric."""
    def one(obj, is_spec):
        mid = obj.get("metric")
        if not mid:
            return
        mid = mid if mid in metrics else next((i for i, m in metrics.items() if m.get("name") == mid), mid)
        if mid not in metrics:
            raise Bad(f'"metric": "{mid}" is not in the metric dictionary (the data-metrics block)')
        M = metrics[mid]
        for k in M_KEYS:
            if k not in M:
                continue
            key = "label" if is_spec and k == "name" else k
            if key in obj and k in M_STRICT and key != "label" and obj[key] != M[k]:
                raise Bad(f'metric "{mid}" has {k} {obj[key]!r} here and {M[k]!r} in the dictionary. One metric keeps one name and one definition')
            if is_spec and k in ("floor", "target") and kind in ("line_ci", "bars", "yoy_overlay"):
                continue
            obj.setdefault(key, M[k])
        if is_spec and kind in ("line_ci", "bars", "yoy_overlay") and "lines" not in obj:
            C = l10n.load()["charts"]
            lines = [{"label": C["sc_floor"], "value": M["floor"], "kind": "floor"}] if M.get("floor") is not None else []
            lines += [{"label": C["sc_goal"], "value": M["target"], "kind": "target"}] if M.get("target") is not None else []
            if lines:
                obj["lines"] = lines

    if not metrics or not isinstance(spec, dict):
        return spec
    one(spec, True)
    for r in spec.get("rows", []):
        if isinstance(r, dict):
            one(r, False)
    for g in spec.get("groups", []):
        for r in g.get("rows", []) if isinstance(g, dict) else []:
            one(r, False)
    for o in spec.get("options", []):
        if isinstance(o, dict) and isinstance(o.get("spec"), dict):
            apply_metrics(o.get("kind"), o["spec"], metrics)
    return spec


def metric_table(metrics):
    """The dictionary as a table in the report: what each metric counts, over what, keyed by which date."""
    sk, C = l10n.load()["sk"], l10n.load()["charts"]
    roles = C.get("sc_role") or l10n.load(l10n.DEFAULT)["charts"]["sc_role"]
    rows = []
    for mid, M in metrics.items():
        unit = M.get("unit") or ("%" if M.get("num") and M.get("den") else "")
        show = lambda v: (l10n.pct if unit == "%" else l10n.num)(v, 0 if float(v).is_integer() else 1) + ("" if unit == "%" else html.escape(charts.us(unit)))
        bounds = ", ".join(x for x in ((f'{html.escape(C["sc_floor"])} <span data-ref="floor">{show(M["floor"])}</span>' if M.get("floor") is not None else ""),
                                       (f'{html.escape(C["sc_goal"])} <span data-ref="target">{show(M["target"])}</span>' if M.get("target") is not None else "")) if x) or "-"
        code = f'<span class="sc-code">{html.escape(str(M["code"]))}</span> ' if M.get("code") else ""
        rows.append(f'      <tr data-metric="{html.escape(mid)}"><th scope="row">{code}{html.escape(M["name"])}</th><td>{html.escape(str(M.get("num", "-")))}</td>'
                    f'<td>{html.escape(str(M.get("den", "-")))}</td><td>{html.escape(str(M.get("period", "-")))}</td><td>{html.escape(roles.get(M.get("role"), M.get("role") or "-"))}</td><td>{bounds}</td></tr>')
    head = "".join(f'<th scope="col">{html.escape(c)}</th>' for c in sk["md_cols"])
    return (f'<div class="card metric-dict-card">\n    <h3>{html.escape(sk["md_title"])}</h3>\n    <div class="table-wrap"><table class="metric-dict">\n'
            f'      <thead><tr>{head}</tr></thead>\n      <tbody>\n' + "\n".join(rows) + '\n      </tbody>\n    </table></div>\n  </div>')


CARD = re.compile(r'<article\b[^>]*\bclass="metric"[^>]*\bdata-metric="([^"]+)"[^>]*>.*?<h4>(.*?)</h4>', re.S)


def one_value(seen, errors):
    """One metric, one period, one value: reports every pair of charts that disagrees."""
    first = {}
    for line, kind, (mid, period, k, n) in seen:
        key = (mid, period)
        if key in first and first[key][2:] != (k, n):
            l0, k0 = first[key][0], first[key][1]
            show = lambda a, b: f"{a}/{b}" if b is not None else f"{a}"
            errors.append(f'metric "{mid}" at "{period}" is {show(*first[key][2:])} in the {k0} chart at line {l0} and {show(k, n)} in the {kind} chart at line {line}. '
                          f'One metric shows one value per period; if the period key differs (sign-up week against measured week), name the periods differently')
        first.setdefault(key, (line, kind, k, n))


def role_table():
    """Role table of the report language: [(id, name, tooltip, words, groups)]. Rules: references/roles.md section 1."""
    rows = []
    for rid, name, tip, words, groups in l10n.load().get("roles", []):
        rows.append((rid, name, tip, [w.strip().lower() for w in words.split(",") if w.strip()],
                     [g.strip() for g in groups.split(",") if g.strip()]))
    return rows


def _attr(attrs, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', attrs)
    return m.group(1) if m else None


def _plain(fragment):
    return html.unescape(re.sub(r"<[^>]+>", " ", fragment))


MAIN_ROLES = 4  # the first four roles show first, the rest fold under "other roles N" (Hick's law, U07)


def role_nav(rows, counts):
    def chip(rid, name, tip, pressed, n=None):
        none = n == 0
        num = "" if n is None else f'<span class="role-n">{n}</span>'
        return (f'<button type="button" class="role-chip{" none" if none else ""}" data-role="{rid}" aria-pressed="{pressed}" '
                f'data-term="{html.escape(name)}" data-def="{html.escape(l10n.t("fill.none_tip") if none else tip)}">'
                f'<span class="role-name">{html.escape(name)}</span>{num}</button>')
    main = [chip("", l10n.t("fill.all"), l10n.t("fill.all_tip"), "true")] + [chip(r[0], r[1], r[2], "false", counts.get(r[0], 0)) for r in rows[:MAIN_ROLES]]
    extra = [chip(r[0], r[1], r[2], "false", counts.get(r[0], 0)) for r in rows[MAIN_ROLES:]]
    more = ""
    if extra:
        more = (f'\n    <button type="button" class="role-chip role-extra-toggle" aria-expanded="false" aria-controls="roles-extra">{html.escape(l10n.t("fill.more_roles", n=len(extra)))}</button>'
                '\n    <span class="roles-extra" id="roles-extra" hidden>\n      ' + "\n      ".join(extra) + "\n    </span>")
    return (f'<div class="roles" id="roles" role="group" aria-label="{html.escape(l10n.t("fill.roles_aria"))}" hidden>\n    <span class="roles-label">{html.escape(l10n.t("fill.roles_label"))}</span>\n    '
            + "\n    ".join(main) + more + "\n  </div>")


def cut_bar(text):
    """Removes the reader's bar a previous run built. Returns the text, its section jumps and where the bar sat."""
    s = text.find('<div class="bar" id="bar">')
    if s < 0:
        return text, "", None
    depth, e = 0, -1
    for m in re.finditer(r"<(/?)div\b[^>]*>", text[s:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            e = s + m.end()
            break
    if e < 0:
        return text, "", None
    jump = re.search(r'<nav class="jump".*?</nav>', text[s:e], re.S)
    head = text[:s].rstrip("\n")
    return head + "\n" + text[e:].removeprefix("\n"), jump.group(0) if jump else "", len(head)


def bar_spot(text):
    """Where the reader's bar goes when the body has no jump nav: right after the decision, where the evidence starts; after the header if there is no decision."""
    d = re.search(r'<section\b[^>]*\bid="decision"', text)
    if d:
        e = text.find("</section>", d.end())
        if e >= 0:
            return e + len("</section>")
    h = text.find("</header>", 0, max(text.find("<main"), 0) or len(text))
    return h + len("</header>") if h >= 0 else None


def tag_roles(text):
    """Adds data-roles to every block in main, by the rules in references/roles.md section 1. (HTML, tagged count, untagged blocks)"""
    rows = role_table()
    a, b = text.find("<main"), text.rfind("</main>")
    if not rows or a < 0 or b < 0:
        return text, 0, []
    stack, adds, missed = [], [], []
    for m in TAG.finditer(text, a, b):
        if m.group(0).startswith("<!--"):
            continue
        close, name, attrs = m.group(1), m.group(2).lower(), m.group(3)
        if name in VOID or attrs.rstrip().endswith("/"):
            continue
        if not close:
            cls = set((_attr(attrs, "class") or "").split())
            block = (name in ("article", "div") and bool(cls & BLOCK_CLASSES)) or (name == "section" and "block" in cls)
            stack.append({"name": name, "attrs": attrs, "end": m.end(), "id": _attr(attrs, "id") or "", "view": _attr(attrs, "data-view"),
                          "block": block, "inner": False, "given": _attr(attrs, "data-roles")})
            continue
        while stack and stack[-1]["name"] != name:
            stack.pop()
        if not stack:
            continue
        el = stack.pop()
        if not el["block"]:
            continue
        for up in stack:
            if up["block"]:
                up["inner"] = True
        if el["inner"] or el["given"] is not None:
            continue
        sec = next((u["id"] for u in reversed(stack) if u["name"] == "section"), el["id"] if el["name"] == "section" else "")
        view = next((u["view"] for u in reversed(stack) if u["view"]), el["view"])
        inner = text[el["end"]:m.start()]
        head = re.search(r"<h[2-4][^>]*>(.*?)</h[2-4]>", inner, re.S)
        tags = re.search(r'<ul class="tags">(.*?)</ul>', inner, re.S)
        role_line = re.search(r'<p class="metric-role">(.*?)</p>', inner, re.S)
        hay = " ".join(_plain(x.group(1)) for x in (head, tags, role_line) if x) + " " + el["id"]
        hay = hay.lower()
        keys = {f"sec:{sec}", f"view:{view}"}
        always = ALWAYS_WORDS + tuple(w.lower() for w in l10n.load()["check"].get("guardrail", []))
        if sec in ALWAYS_SECTIONS or view == "trust" or any(w in hay for w in always):
            got = ["all"]
        else:
            got = [r[0] for r in rows if any(w in hay for w in r[3]) or keys & set(r[4])]
        if got:
            adds.append((el["end"] - 1, f' data-roles="{",".join(got)}"'))
        else:
            missed.append(f'{el["name"]}#{el["id"] or "?"} "{_plain(head.group(1)).strip()[:30] if head else ""}"')
    for pos, s in sorted(adds, reverse=True):
        if text[pos - 1] == "/":
            pos -= 1
        text = text[:pos] + s + text[pos:]
    if adds or re.search(r'data-roles="', text[a:]):
        counts = {}
        for m in re.finditer(r'<(\w+)\b[^>]*\bdata-roles="([^"]*)"', text[a:]):
            if m.group(1).lower() == "tr":
                continue  # gap rows saying what data is needed are not blocks to read
            for r in m.group(2).split(","):
                counts[r] = counts.get(r, 0) + 1
        # A finished file already has the bar: take it out and rebuild it in the same place, keeping its jumps
        text, old_jump, at = cut_bar(text)
        # The section jumps and role chips become one sticky bar where the jump nav sits: after the decision, where the evidence starts.
        # Nothing but the masthead comes before the verdict, so the first screen reads question, verdict, numbers, action (design.md section 14)
        jump = old_jump
        j = text.find('<nav class="jump"')
        if j >= 0:
            k = text.find("</nav>", j) + len("</nav>")
            jump = text[j:k]
            head = text[:j].rstrip("\n")
            text = head + "\n" + text[k:].lstrip("\n")
            at = len(head)
        if at is None:
            at = bar_spot(text)
        if jump and 'href="#verdict"' not in jump and re.search(r'\bid="verdict"', text):
            # First link back to the verdict: after the evidence a reader returns to the decision in one step
            jump = re.sub(r'(<nav class="jump"[^>]*>)', lambda m: m.group(1) + f'\n  <a href="#verdict">{html.escape(l10n.load()["sk"]["verdict"])}</a>', jump, count=1)
        if at is not None:
            # Top row: contents (section jumps); second row: role chips; then the status line. Each row scrolls sideways when full
            bar = ('\n<div class="bar" id="bar">\n'
                   + (f'<div class="bar-row bar-jump">\n  <div class="scroller"><span class="bar-label">{html.escape(l10n.t("fill.jump_label"))}</span>' + jump + '</div>\n</div>\n' if jump else "")
                   # A brief report is short enough to read whole, so it takes no role filter
                   + ("" if is_brief(text) else '<div class="bar-row bar-roles">\n  <div class="scroller">' + role_nav(rows, counts) + '</div>\n</div>\n'
                      + '<p class="role-status" id="role-status" aria-live="polite"></p>\n') + '</div>\n')
            text = text[:at] + bar + text[at:].lstrip("\n")
    return text, len(adds), missed

def fold_glossary(text):
    """Folds the glossary list into a details box ("N terms"). The template opens it for print."""
    def one(m):
        n = m.group(2).count("<dt>")
        return f'<details class="glossary-box"><summary>{html.escape(l10n.t("fill.glossary_box", n=n))}</summary>{m.group(1)}{m.group(2)}{m.group(3)}</details>'
    return re.sub(r'(?<!<summary>)(<dl class="glossary">)(.*?)(</dl>)(?!</details>)', one, text, count=1, flags=re.S)


def fold_sources(text):
    """Folds the sources table into a details box ("N sources"). It backs the decision but does not help make it, and it was a third to a half of the visible text. A link to a row opens it, and print opens it."""
    def section(m):
        def box(t):
            n = len(re.findall(r'<tr id="src-', t.group(0)))
            return f'<details class="sources-box"><summary>{html.escape(l10n.t("fill.sources_box", n=n))}</summary>{t.group(0)}</details>'
        if 'class="sources-box"' in m.group(0):
            return m.group(0)
        return re.sub(r'<div class="table-wrap">\s*<table\b[^>]*>(?:(?!</table>).)*?<tr id="src-.*?</table>\s*</div>', box, m.group(0), count=1, flags=re.S)
    return re.sub(r'<section id="sources".*?</section>', section, text, count=1, flags=re.S)


def split_marks(t):
    for begin, end in MARKS:
        if begin in t and end in t:
            head, rest = t.split(begin, 1)
            body, tail = rest.split(end, 1)
            return head, body, tail
    return None


def shell():
    t = open(TEMPLATE, encoding="utf-8").read()
    parts = split_marks(t)
    if parts is None:
        raise Bad(f"the template has no body markers: {TEMPLATE}")
    return parts


def brief_sources(text):
    """A brief that cites a rule ({{src X17}}) gets its references section from the build; one that cites none has none."""
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    ids = list(dict.fromkeys(x for m in re.findall(r"\{\{src ([^{}]+)\}\}", body) for x in re.findall(r"[A-Z]\d{2}", m)))
    if not ids or 'id="sources"' in body:
        return text
    sk = l10n.load()["sk"]
    heads = "".join(f'<th scope="col">{html.escape(h)}</th>' for h in re.findall(r"<th[^>]*>(.*?)</th>", re.sub("\u27ea(\\w+)\u27eb", lambda m: sk.get(m.group(1), m.group(0)), re.search(r'<section id="sources".*?</thead>', shell()[1], re.S).group(0)), re.S))
    # On the last line, so the line numbers of the body stay what the author sees
    section = (f'<section id="sources" class="block" data-q="trust"><h2>{html.escape(sk["sources"])}</h2><div class="table-wrap"><table><thead><tr>{heads}</tr></thead>'
               f'<tbody>{{{{cite {" ".join(ids)}}}}}</tbody></table></div></section>')
    text = re.sub(r'(<nav class="jump".*?)(\s*</nav>)', lambda m: f'{m[1]} <a href="#sources">{html.escape(sk["sources"])}</a>{m[2]}', text, count=1, flags=re.S)
    return text.replace("</main>", section + "</main>", 1)


FULL_ONLY = ("context", "summary", "signals", "pace", "funnel", "cohort", "segments", "events", "experiments", "gaps", "sources", "glossary")


def is_brief(text):
    return re.search(r'<main[^>]*\bdata-size="brief"', text) is not None


def skeleton(brief=False):
    """The template body with fixed labels in the report language. brief leaves out the sections one decision on a few metrics rarely needs;
    copy one back from the full skeleton when the verdict rests on it."""
    sk = l10n.load()["sk"]
    body = shell()[1].strip("\n")
    if brief:
        for i in FULL_ONLY:
            body = re.sub(rf'(?:<!--(?:(?!-->).)*-->\s*)?<section id="{i}".*?</section>\n*', "", body, count=1, flags=re.S)
            body = re.sub(rf'[ \t]*<a href="#{i}">.*?</a>\n', "", body)
        body = re.sub(r'\n[ \t]*<dl class="sowhat">.*?</dl>', "", body, flags=re.S)  # the one ladder of a brief says the same
        # Terms and grades explain themselves in their tooltips, so a brief has no legend and no glossary
        body = re.sub(r'\n[ \t]*<p class="note">\u27ea(?:conf|cert)_note\u27eb</p>', "", body)
        body = re.sub(r'\n([ \t]*)(<p class="src">[^\n]*\{\{src ID\}\}</p>)', r'\n\1<!-- Only for a rule the reader could dispute: \2 The build then adds the references -->', body)
        body = body.replace("<main>", '<main data-size="brief">', 1)
        body = re.sub(r'([ \t]*)(<div class="group" data-view=)', lambda m: f'''{m[1]}<div class="card">
{m[1]}  <h3>[[the finding, as a sentence]]</h3>
{m[1]}  [[the chart that proves the headline: delta for two groups or periods, bars for amounts, line_ci for a rate over time]]
{m[1]}</div>
{m[1]}<!-- Then at most one metric card: the metric whose cause decides what to do next, with its ladder. Delete the whole group when no cause is open.
{m[1]}     The other key numbers stand on the first screen; a card that says them again is text the reader has read -->
{m[1]}{m[2]}''', body, count=1)
    return re.sub("\u27ea(\\w+)\u27eb", lambda m: sk.get(m.group(1), m.group(0)), body)


GLUE = re.compile(r"([)%])((?:</(?:span|a|b|strong|em)>)*)(?=[가-힣])")
CODE = re.compile(r"<(script|style|pre)\b.*?</\1>", re.S)


def glue(text):
    """Korean only: puts U+2060 (word joiner) between a closing parenthesis or % and the particle after it, so the particle does not wrap alone. Skips script and style."""
    if not l10n.load()["check"].get("particle_glue"):
        return text
    def fix(chunk):
        return GLUE.sub(lambda g: g.group(1) + g.group(2) + "\u2060", chunk)

    out, last = [], 0
    for m in CODE.finditer(text):
        out.append(fix(text[last:m.start()]))
        out.append(m.group(0))
        last = m.end()
    out.append(fix(text[last:]))
    return "".join(out)


# Sentences of body prose each get a span.snt, so the page script can start a sentence on a new line when it would begin at the end
# of a line and run onto the next (visual.md, typography). Only the top level of an element is split; an inline element stays in one sentence.
SNT_TAGS = {"p", "li", "dd", "td", "figcaption"}
SNT_SPAN_CLASS = {"what"}
SNT_SKIP_TAGS = {"script", "style", "svg", "pre", "code", "button", "summary", "nav", "textarea", "select", "head", "title",
                 "h1", "h2", "h3", "h4", "h5", "h6", "dt", "th", "template"}
SNT_SKIP_CLASS = {"num", "badge", "chip", "tag", "eyebrow", "metric-tag", "kpi-value", "metric-value", "query"}
SNT_BLOCK = {"p", "div", "ul", "ol", "dl", "table", "figure", "details", "section", "article", "blockquote", "br", "pre",
             "h1", "h2", "h3", "h4", "h5", "h6", "form", "header", "footer", "aside", "hr"}
SNT_OPEN = re.compile(r"<([a-zA-Z][a-zA-Z0-9-]*)([^>]*)>")
SNT_ABBR = {"e.g", "i.e", "vs", "etc", "cf", "approx", "ca", "no", "nr", "dr", "mr", "mrs", "ms", "st", "fig", "vgl", "bzw", "usw", "ggf",
            "inkl", "evtl", "zzgl", "ex", "env", "aprox", "sr", "sra", "dra", "obs", "pág", "pp", "max", "min", "jan", "feb", "mar", "apr",
            "jun", "jul", "aug", "sep", "sept", "oct", "nov", "dec", "mio", "mrd", "bd", "art", "abs"}
EL = ""  # stands for one inline element while sentence ends are found


def _close_at(text, start, name):
    """Index just after the tag that closes the <name> opened at start, counting nested ones of the same name. -1 when unclosed."""
    depth = 0
    for m in TAG.finditer(text, start):
        if m.group(0).startswith("<!--") or (m.group(2) or "").lower() != name:
            continue
        if m.group(1):
            depth -= 1
            if depth == 0:
                return m.end()
        elif not m.group(3).rstrip().endswith("/"):
            depth += 1
    return -1


def _snt_tokens(inner):
    """Top-level pieces of an element: text, or (tag name, html) for an element or a comment. None when a tag does not close."""
    out, pos = [], 0
    while True:
        m = TAG.search(inner, pos)
        if m is None:
            break
        if m.start() > pos:
            out.append(inner[pos:m.start()])
        if m.group(0).startswith("<!--"):
            out.append(("!--", m.group(0)))
            pos = m.end()
            continue
        name = (m.group(2) or "").lower()
        if m.group(1):
            return None
        if name in VOID or m.group(3).rstrip().endswith("/"):
            out.append((name, m.group(0)))
            pos = m.end()
            continue
        end = _close_at(inner, m.start(), name)
        if end < 0:
            return None
        out.append((name, inner[m.start():end]))
        pos = end
    if pos < len(inner):
        out.append(inner[pos:])
    return out


def sentence_ends(flat, lang):
    """(end, start) pairs where one sentence ends and the next starts, in a flat string where EL stands for an inline element.
    Korean: . ! ? after Hangul, a closing bracket, % or an element, then a space. Japanese and Chinese: 。！？ with or without a space.
    Other languages: . ! ? and a space before a capital, a digit or an element, unless the word before the period is an abbreviation,
    a single letter (z. B., initials), a number (German ordinals) or holds a period itself (e.g., U.S.)."""
    out = []
    base = lang.split("-")[0].lower()
    if base in ("ja", "zh"):
        for m in re.finditer(r"[。！？]+[」』）)]*(\s*)", flat):
            if flat[m.end():].strip():
                out.append((m.start(1), m.end()))
        return out
    if base == "ko":
        rx = re.compile(r"(?<=[가-힣)\]\"'”’%⁠" + EL + r"])[.!?]+[\"'”’)\]]*(\s+)(?=\S)")
    else:
        rx = re.compile(r"[.!?]+[\"'”’»)\]]*(\s+)(?=[A-ZÀ-ÖØ-Þ0-9\"“‘«(\[¿¡" + EL + "])")
    for m in rx.finditer(flat):
        if base != "ko" and flat[m.start()] == ".":
            w = re.search(r"(\S+)$", flat[:m.start()])
            word = w.group(1).lstrip("(\"'“‘«[").lower() if w else ""
            if word in SNT_ABBR or re.fullmatch(r"[^\W\d_]|[\d.,]+", word) or ("." in word and EL not in word):
                continue
        out.append((m.start(1), m.end()))
    return out


def _split_one(inner, lang):
    """The inner html of one element with each sentence wrapped, or None when it holds fewer than two."""
    toks = _snt_tokens(inner)
    if toks is None or any(isinstance(t, tuple) and (t[0] in SNT_BLOCK or 'class="snt' in t[1]) for t in toks):
        return None
    pieces = []  # one entry per flat character: the character itself, or the html of an element
    for t in toks:
        pieces.extend([t[1]] if isinstance(t, tuple) else list(t))
    flat = "".join(p if len(p) == 1 else EL for p in pieces)
    lead, tail = len(flat) - len(flat.lstrip()), len(flat.rstrip())
    spans, start = [], lead
    for end, nxt in sentence_ends(flat, lang):
        if start < end and nxt < tail:
            spans.append([start, end, nxt])
            start = nxt
    spans.append([start, tail, tail])
    merged = []  # a piece with no words of its own (a citation link, a lone mark) stays with the sentence before it
    for s in spans:
        if merged and not re.search(r"\w", flat[s[0]:s[1]].replace(EL, "")):
            merged[-1][1:] = s[1:]
        else:
            merged.append(s)
    if len(merged) < 2:
        return None
    out = ["".join(pieces[:lead])]
    for a, b, c in merged:
        out += ['<span class="snt">', "".join(pieces[a:b]), "</span>", "".join(pieces[b:c])]
    out.append("".join(pieces[tail:]))
    return "".join(out)


def split_sentences(text, lang=None):
    """Wraps each sentence of multi-sentence body prose (p, li, dd, td, figcaption, span.what) in <span class="snt">.
    Headings, numbers, code, chart labels and SVG stay as they are, and an element already split is left alone, so a rebuild changes nothing."""
    lang = lang or l10n.lang()

    def walk(s):
        out, pos = [], 0
        while True:
            m = SNT_OPEN.search(s, pos)
            if m is None:
                break
            name, attrs = m.group(1).lower(), m.group(2)
            cls = set((re.search(r'class="([^"]*)"', attrs) or [None, ""])[1].split())
            skip = name in SNT_SKIP_TAGS or bool(cls & SNT_SKIP_CLASS) or any(c.startswith("c-") for c in cls)
            box = name in SNT_TAGS or (name == "span" and bool(cls & SNT_SPAN_CLASS))
            end = -1 if name in VOID or attrs.rstrip().endswith("/") or not (skip or box) else _close_at(s, m.start(), name)
            if end < 0:
                out.append(s[pos:m.end()])
                pos = m.end()
                continue
            close = s.rfind("</", m.end(), end)
            inner = s[m.end():close]
            done = inner if skip else _split_one(inner, lang)
            out += [s[pos:m.end()], done if done is not None else walk(inner), s[close:end]]
            pos = end
        out.append(s[pos:])
        return "".join(out)

    body = re.search(r"<body[^>]*>", text)
    start = body.end() if body else 0
    return text[:start] + walk(text[start:])


def localize(page):
    """Sets <html lang> and the fixed strings the page script reads."""
    L = l10n.load()
    js = dict(L["js"])
    blob = json.dumps(js, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = re.sub(r'<html lang="[^"]*"', f'<html lang="{l10n.lang()}"', page, count=1)
    return re.sub(r'<script id="l10n">.*?</script>', lambda _: f'<script id="l10n">window.__L10N={blob};</script>', page, count=1, flags=re.S)


def wrap(fragment, title):
    head, _, tail = shell()
    head = re.sub(r"<!--.*?-->\n?", "", head, flags=re.S)
    if not title:
        m = re.search(r"<h1[^>]*>(.*?)</h1>", fragment, flags=re.S)
        title = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else ""
    if not title or "{{" in title:
        raise Bad("no title. Fill the <h1> in the body or pass --title")
    head = re.sub(r"<title>.*?</title>", lambda _: f"<title>{html.escape(title)}</title>", head, count=1, flags=re.S)
    return head + "\n" + fragment.strip("\n") + "\n\n" + tail.lstrip("\n")


def pick_lang(path, raw, given):
    if given:
        return given
    m = re.search(r"\.([a-z]{2}(?:-[A-Za-z]{2})?)\.(?:src\.)?html$", path)
    if m:
        return m.group(1)
    m = re.search(r'<html[^>]*\slang="([^"]+)"', raw)
    if m:
        return m.group(1)
    return l10n.script_of(re.sub(r"<[^>]+>", " ", raw))


def main(argv):
    flags = {"--dry", "--skeleton", "--brief"}
    opts, paths, i = {}, [], 0
    while i < len(argv):
        a = argv[i]
        if a in ("--out", "--title", "--lang"):
            if i + 1 >= len(argv):
                print(f"{a} needs a value")
                return 2
            opts[a] = argv[i + 1]
            i += 2
            continue
        if a in flags:
            opts[a] = True
        elif a.startswith("--"):
            print(__doc__)
            return 2
        else:
            paths.append(a)
        i += 1
    if opts.get("--skeleton"):
        l10n.use(opts.get("--lang") or "en")
        print(skeleton(bool(opts.get("--brief"))))
        return 0
    if len(paths) != 1:
        print(__doc__)
        return 2
    path = paths[0]
    raw = open(path, encoding="utf-8").read()
    whole = re.search(r"<html[\s>]", raw) is not None
    out_path = opts.get("--out") or (path if whole else None)
    if out_path is None and not opts.get("--dry"):
        print("A body file needs --out <report.html> (it is put into the template)")
        return 2
    code = pick_lang(out_path or path, raw, opts.get("--lang"))
    l10n.use(code)
    items, _ = cite.load()
    errors, counts, previews = [], {}, []

    def line_of(pos):
        return raw.count("\n", 0, pos) + 1

    events, ev_errors = gather_events(raw)
    errors += ev_errors
    metrics = load_metrics(raw, errors)
    sets = load_sets(raw, errors)
    seen = []

    def chart_sub(m):
        kind = m.group(1)
        try:
            if kind not in charts.KINDS:
                raise Bad(f"unknown chart kind: {kind}")
            spec = with_set(json.loads(m.group(2)), sets)
            if kind in DATED and events and isinstance(spec, dict):
                spec["events"] = [{"d": e["d"], "label": e["label"], "no": e["no"]} for e in events]
            spec = apply_metrics(kind, spec, metrics)
            seen.extend((line_of(m.start()), kind, o) for o in charts.observations(kind, spec))
            done = charts.render(kind, spec)
        except SystemExit as e:
            errors.append(f"line {line_of(m.start())} chart {kind}: {e}")
            return m.group(0)
        except KeyError as e:
            errors.append(f"line {line_of(m.start())} chart {kind}: a required field is missing: {e}")
            return m.group(0)
        except (Bad, ValueError, TypeError, ZeroDivisionError, IndexError, AttributeError) as e:
            errors.append(f"line {line_of(m.start())} chart {kind}: the spec is wrong: {e}")
            return m.group(0)
        counts["charts"] = counts.get("charts", 0) + 1
        return done

    def macro_sub(m):
        try:
            done = expand(m.group(1), m.group(2) or "", items)
        except Bad as e:
            errors.append(f"line {line_of(m.start())} {m.group(0)}: {e}")
            return m.group(0)
        counts[m.group(1)] = counts.get(m.group(1), 0) + 1
        if m.group(1) not in ("cite", "glossary"):
            # keep the body line and macro name so the checker can point at them
            done = re.sub(r"^<(span|a)\b", lambda t: f'<{t.group(1)} data-src="{line_of(m.start())}" data-m="{m.group(1)}"', done, count=1)
            previews.append(f"line {line_of(m.start())}  {m.group(0)}  =>  {re.sub(r'<[^>]+>', '', done)}")
        return done

    def leftovers():
        body = re.sub(r"<!--.*?-->", lambda c: " " * len(c.group(0)), raw, flags=re.S)
        body = CHART.sub(lambda c: " " * len(c.group(0)), body)
        body = DATASET.sub(lambda c: re.sub(r"[^\n]", " ", c.group(0)), body)
        found = [(line_of(m.start()), m.group(0)[:50]) for m in re.finditer(r"\{\{[^{}]*\}\}", body) if not MACRO.fullmatch(m.group(0))]
        found += [(line_of(m.start()), m.group(0)[:50]) for m in re.finditer(r"\[\[[^\[\]]*\]\]", body)]
        return sorted(found)

    if is_brief(raw):
        raw = brief_sources(raw)
    out = MACRO.sub(macro_sub, raw)
    out = CHART.sub(chart_sub, out)
    out = DATASET.sub("", out)
    out = fill_claims(out, errors)
    one_value(seen, errors)
    if metrics:
        out, _ = METRICS.subn(lambda _: metric_table(metrics), out, count=1)
        out = METRICS.sub("", out)
        for c in CARD.finditer(out):
            name = _plain(c.group(2)).strip()
            if c.group(1) not in metrics:
                errors.append(f'metric card data-metric="{c.group(1)}" is not in the metric dictionary')
            elif name != metrics[c.group(1)]["name"]:
                errors.append(f'metric card "{name}" points at "{c.group(1)}", which the dictionary names "{metrics[c.group(1)]["name"]}". One metric keeps one name')
    out = link_actions(out, errors)
    out = diag_blocks(out, errors)
    out = owner_line(out)
    out = design_notes(out, errors)
    out = read_first(out)
    out, n_queries = QUERY.subn(query_box, out)
    if n_queries:
        counts["queries"] = n_queries
    out = GOAL.sub(lambda m: goal_basis(m, errors, line_of), out)
    if re.search(r'<section id="verdict"[^>]*data-srm="fail"', out) and 'class="srm-block"' not in out:
        out = re.sub(r'(<section id="verdict"[^>]*>)', lambda m: m.group(1) + f'\n  <p class="srm-block">{html.escape(l10n.load()["sk"]["srm_block"])}</p>', out, count=1)
    if events:
        def ev_sub(m):
            # A block the author wrapped in <section id="events"> (with its claim and reading strip) becomes the table only
            sec = out.rfind("<section", 0, m.start())
            inside = sec >= 0 and "</section>" not in out[sec:m.start()] and re.match(r'<section\b[^>]*\bid="events"', out[sec:]) is not None
            return event_section(events, bare=inside, errors=errors, drawn='class="c-evlabel"' in out)
        out, n_blocks = EVENTS.subn(ev_sub, out, count=1)
        out = EVENTS.sub("", out)
        if n_blocks:
            counts["events"] = len(events)
            out = re.sub(r'(<nav class="jump"[^>]*>.*?)(\s*<a href="#sources">)', lambda g: g.group(1) + (
                "" if 'href="#events"' in g.group(1) else f'\n  <a href="#events">{html.escape(l10n.load()["charts"]["ev_log"])}</a>') + g.group(2), out, count=1, flags=re.S)
    if "\x00GLOSSARY\x00" in out:
        out = out.replace("\x00GLOSSARY\x00", glossary_html(re.sub(r'<section id="glossary".*?</section>', " ", out, flags=re.S)))
    out = glue(out)
    try:
        if not whole:
            out = wrap(out, opts.get("--title"))
        elif opts.get("--title"):
            out = re.sub(r"<title>.*?</title>", lambda _: f"<title>{html.escape(opts['--title'])}</title>", out, count=1, flags=re.S)
    except Bad as e:
        errors.append(str(e))
    # Bodies written before the report went light-only still carry the display button
    out = re.sub(r'\n?[ \t]*<button class="theme"[^>]*>.*?</button>', "", out, flags=re.S)
    out = localize(out)
    out = fold_glossary(out)
    out = fold_sources(out)
    out = label_options(out)
    out = question_nav(out)
    out, n_roles, missed = tag_roles(out)
    if n_roles:
        counts["role tags"] = n_roles
    for x in missed if not is_brief(out) else ():  # a brief has no role chips
        print(f"block matched no role: {x}. Add words to the roles table in locales/{l10n.lang()}/strings.json or write data-roles")
    out, n_terms = wrap_terms(out)
    out = glue(out)  # term tooltips added just now get the same glue, so a rebuild changes nothing
    out = split_sentences(out)
    if is_brief(out):
        out = fold_brief(out)
    if n_terms:
        counts["term tooltips"] = n_terms
    if errors:
        print(f"{len(errors)} to fix (nothing written)")
        for e in errors:
            print("- " + e)
        return 1
    summary = ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "no macros to expand"
    if opts.get("--dry"):
        for line in previews:
            print(line)
        print(f"would expand: {summary}")
        for line, text in leftovers():
            print(f"placeholder left at line {line}: {text}")
        return 0
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"wrote {out_path} ({summary})")
    left = leftovers()
    if left:
        print(f"{len(left)} placeholders still unfilled (body file line numbers).")
        for line, text in left[:20]:
            print(f"- line {line}: {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
