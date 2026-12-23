#!/usr/bin/env python3
"""Independent review of a built report: a second analyst who sees the conclusions and the data, not the argument.

Usage:
  python3 -I scripts/review.py brief report.en.html [--data report.data.md] > report.en.review.md
                                     the review packet: verdict, recommendation and its reasons, threshold, key numbers,
                                     metric definitions and the data table. Caveats, metric
                                     readings and the rest of the body are left out on purpose, so the reviewer finds
                                     alternative explanations without being led by the author's
  python3 -I scripts/review.py trace report.en.html [--data report.data.md]
                                     number provenance: every k/n pair of a rate macro, every number in a change (d) or a formula (calc),
                                     every value or interval copied from a script (ref calc, ref ci or such a tag written by hand, with its
                                     sign; outside charts, which compute their cells) and every count in the prose must appear in the data
                                     table, a value and its interval in one row.
                                     Also lists data table sections no number of the report comes from. Exit 1 when a number is untraced
  python3 -I scripts/review.py done report.en.review.md
                                     checks that every finding in the review has a resolution: "fixed: ..." or
                                     "rebutted: ..." with the evidence. A blocker can be rebutted only with numbers.
                                     Also checks that the reviewer recounted 10 or more numbers with stats.py and answered
                                     every item (A to L) of the senior analyst checklist

The reviewer follows references/review.md and appends its findings table to the packet.
Run without arguments, it prints this help and exits with code 2 (like the other scripts).
"""
import html as htmlmod
import pathlib
import re
import sys
from html.parser import HTMLParser

sys.dont_write_bytecode = True  # the skill folder may be shared or read-only
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # -I leaves the script folder off the path
import l10n  # noqa: E402
from stats import Bad, evaluate, formula  # noqa: E402

FIELDS = ("verdict-line", "verdict-why", "verdict-guard", "reco-line", "threshold", "what",
          "kpi-label", "kpi-value", "kpi-delta", "kpi-n", "kpi-conf")
SEVERITIES = ("blocker", "major", "minor")


class Packet(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang, self.title, self.status = "en", None, None
        self.text = {k: [] for k in FIELDS}
        self.reasons, self.conditions, self.sources = [], [], []
        self.stack = []  # (tag, field)
        self.in_title = False
        self.section = None
        self.kpis = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag == "html" and a.get("lang"):
            self.lang = a["lang"]
        if tag == "title" and self.title is None:
            self.in_title, self.title = True, ""
        if tag == "section" and a.get("id"):
            self.section = a["id"]
        if "verdict" in classes and a.get("data-status") and self.status is None:
            self.status = a["data-status"]
        if "kpi" in classes and tag == "article":
            self.kpis += 1
        parent = self.stack[-1][1] if self.stack else None
        field = next((c for c in classes if c in FIELDS), None)
        if field:
            self.text[field].append([self.kpis if field.startswith("kpi") else 0, ""])
        elif tag == "li" and parent == "reco-why":
            self.reasons.append("")
            field = "reason"
        elif "reco-why" in classes:
            field = "reco-why"
        elif self.section == "conditions" and tag in ("dt", "dd"):
            if tag == "dt":
                self.conditions.append(["", ""])
            field = f"cond-{tag}"
        elif tag == "tr" and (a.get("id") or "").startswith("src-"):
            self.sources.append(a["id"][4:])
            field = None
        else:
            field = parent
            if field in FIELDS + ("reason",) and ((tag == "a" and "cite" in classes) or (tag == "b" and field == "threshold" and not self.current(field).strip())):
                field = "skip"
        if tag not in ("br", "img", "meta", "link", "input", "hr", "wbr"):
            self.stack.append((tag, field))

    def current(self, field):
        if field == "reason":
            return self.reasons[-1]
        return self.text[field][-1][1]

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "section":
            self.section = None
        while self.stack:
            t, _ = self.stack.pop()
            if t == tag:
                break

    def handle_data(self, data):
        if self.in_title:
            self.title += data
            return
        field = self.stack[-1][1] if self.stack else None
        if field in FIELDS:
            self.text[field][-1][1] += data
        elif field == "reason" and self.reasons:
            self.reasons[-1] += data
        elif field == "cond-dt" and self.conditions:
            self.conditions[-1][0] += data
        elif field == "cond-dd" and self.conditions:
            self.conditions[-1][1] += data


def clean(s):
    return re.sub(r"\s+", " ", (s or "").replace("⁠", "")).strip()


def first(p, field):
    return clean(p.text[field][0][1]) if p.text[field] else ""


CHECKLIST = (
    ("A", "Baseline integrity", "Is every change measured against one declared, normal base? Recompute the headline change and any mix split against the last normal period"),
    ("B", "Attribution", "Does every 'main driver' or 'mostly because of' claim carry a decomposition number and its base? Does it survive the normal base?"),
    ("C", "Cost and unit economics", "For a spend or acquisition decision: spend, CPC, cost per sign-up and per activated user, payback; or are they missing and requested first? Zero-conversion segments with real exposure get a stop rule from the upper bound"),
    ("D", "Behaviour change", "What does the team do differently from the status quo, in budget or campaign count? Does 'keep' name what is stopped or started?"),
    ("E", "Design", "Is each comparison randomized? Observational comparisons are not called experiments and say they are not causal"),
    ("F", "Power realism", "Can each threshold or re-judgment pass or fail on its date with its n (stats.py threshold --expected)? Is a planned test sized on the eligible population, with a realistic effect and the same goal metric as its action?"),
    ("G", "Provenance", "Does every number trace to the data table (the provenance list below)? Does a check on one cohort use that cohort's own number?"),
    ("H", "Consistency", "Do counts of rows below the floor match the statuses under one rule? Is each metric defined the same way everywhere?"),
    ("I", "Ladder gaps", "Do the prediction and the rejection of each test leave results that decide nothing, without an unclear zone and its action? Is each measured quantity scoped to one cohort?"),
    ("J", "Unused data and unsupported claims", "Which data sections are unused, and would they change a claim? Is any 'no problem' or 'no bottleneck' claim made without a number?"),
    ("K", "Metric fit", "Does the verdict metric fit how often people need the product (one-shot or repeat)? Is a secondary metric proposed when the window does not fit?"),
    ("L", "Ownership", "Is there a named decision owner (a role is fine) for the decision date, and an owner for the first actions?"),
)
NUMBER = re.compile(r"(?<![\w.,/])\d{1,3}(?:[,   .]\d{3})+(?![\d])|(?<![\w.,/])\d+(?:\.\d+)?(?![\w.%/])")


MONTHS = ("January|February|March|April|May|June|July|August|September|Sept|October|November|December|Januar|Februar|März|Mai|Juni|Juli|Oktober|Dezember|"
          "janvier|février|mars|avril|juin|juillet|août|septembre|octobre|novembre|décembre|janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro")


DAY, TO, WEEKDAY = r"(?:3[01]|[12]\d|0?[1-9])", r"\s*(?:[~〜～–-]|to|and|bis|und|au|et|a|e)\s*", r"(?:\s?[(（][월화수목금토일月火水木金土日][)）])?"
WEEK = r"(?:weeks?|KW|(?:Kalender)?Wochen?|semaines?|semanas?)"
NOT_COUNTS = [re.compile(p, re.I) for p in (  # in this order: each one leaves the text without its digits
    rf"(?:(?<=\b\d\s)|(?<=\b\d\d\s)|\b(?:last|this|next|past|previous|each|every|per|one|two|diese[rn]?|letzte[rn]?|pro|jede[rn]?|eine[rn]?|cette|par|chaque|une|nesta|esta|por|cada|uma)\s)"
    rf"{WEEK}\b",  # only words: last week 45 came, and 45 is no week number
    rf"(?<![\d.,/])(?:1[0-2]|0?[1-9])/{DAY}(?:\s*[~〜～]\s*|[–-]){DAY}(?!\d|[,./]\d)",  # 12/11~14
    r"\d{4}-\d{2}-\d{2}",
    rf"\d{{1,2}}\s*[월月]\s*\d{{1,2}}(?:\s*,\s*\d{{1,2}})*\s*(?:[일日]{WEEKDAY}(?:\s*[~〜～–-]\s*\d{{1,2}}\s*[일日])?|[~〜～–-]\s*\d{{1,2}}\s*[일日])",
    rf"(?<!\d){DAY}\s*[일日](?=\s*(?:에(?!서)|부터|까지|に|から|まで))|(?<![\d.,])(?:1[0-2]|0?[1-9])\s?[월月]",
    r"^\s*(?:sprint|step|phase|stage|round|wave|day|cohort|group|version|release|schritt|tag|kohorte|gruppe|runde|jour|étape|cohorte|groupe|dia|etapa|coorte|grupo|스프린트|단계|코호트|그룹|スプリント|ステップ|フェーズ|グループ)\s{1,2}\d{1,2}(?=\s?:(?!\d))",  # Sprint 14: a label. The markup of a term leaves a second space
    r"(?<![\d.,/])(?:\d{4}\s?/\s?)?\d{1,2}\s?/\s?\d{1,2}(?:\s?/\s?\d{2,4})?(?![\d/]|[.,]\d)|(?<![\d.,/])\d{1,2}/(?:19|20)\d\d(?![\d/]|[.,]\d)",
    r"\d+(?:[.,]\d+)?\s*(?:%|％|pp|%p|p\.p\.|Pp\.|pt|ポイント)",
    r"\b\d{1,3}:\d{1,3}\b|(?<![\d.,])\d{1,2}(?:h\d\d\b|\s?(?:시(?!간)|時(?!間)|h\b)(?:\s?\d{1,2}(?:\s?[분分]|\b(?![.,]\d)))?|(?:(?:\s?[–-]\s?|\s(?:und|bis)\s)\d{1,2})?\s?Uhr\b)"
    r"|(?<![\d.,])\d+\s*(?:hours?|시간|Stunden|heures|時間|horas)",  # a split, a clock time, a window of 24 hours
    rf"\b{WEEK}\s\d{{1,2}}(?:(?:[–-]|\s(?:and|to|und|bis|et|e|à|a)\s)\d{{1,2}})?(?!\d|[.,]\d)|(?<!\d)\d{{1,2}}\s?주차|第\s?\d{{1,2}}\s?週",
    r"\b\d{1,2}(?:st|nd|rd|th)\b",
    r"[A-Za-z]+[-\d.]*\d")]


def _num(tok):
    t = re.sub(r"[,   ]", "", tok)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", t):  # 1.383 as a thousands group (de, pt-BR)
        t = t.replace(".", "")
    try:
        return float(t)
    except ValueError:
        return None


BIG = {"만": 10 ** 4, "万": 10 ** 4, "억": 10 ** 8, "億": 10 ** 8}
AMOUNT = re.compile(r"(?<!\d/)(?<![\d.,])\d[\d,]*(?:\.\d+)?\s*[만억万億](?:\s*\d[\d,]*(?:\.\d+)?\s*[만万])?(?:\s*\d{1,3}(?:,\d{3})+|\s*\d{1,4}(?!\d|\s*[천千]))?")


def _amount(text):
    """(value, half of its last written digit) of a number in Korean or Japanese units of ten thousand:
    "18만 7,000" is 187,000 to the unit, and "1억 2,340만" is 123,400,000 give or take 5,000."""
    parts = re.findall(r"(\d[\d,]*(?:\.(\d+))?)\s*([만억万億])", text)
    rest = re.search(r"[만억万億]\s*(\d[\d,]*)$", text)
    value = sum(float(n.replace(",", "")) * BIG[u] for n, _, u in parts) + (float(rest.group(1).replace(",", "")) if rest else 0)
    return round(value), 0 if rest else BIG[parts[-1][2]] / 10 ** len(parts[-1][1]) / 2


def _spell(text):
    return AMOUNT.sub(lambda m: f"{_amount(m.group(0))[0]:,}", text)


def _numbers(text):
    text = _spell(text)
    text = re.sub(r"\d{4}-\d{2}-\d{2}", " ", text)
    out = set()
    for m in re.finditer(r"\d[\d,  .]*", text):
        tok = m.group(0).rstrip(".,")
        v = _num(tok)
        if v is not None:
            out.add(v)
    for m in re.finditer(r"(\d[\d,.]*)\s*/\s*(\d[\d,.]*)", text):
        for g in m.groups():
            v = _num(g.rstrip(".,"))
            if v is not None:
                out.add(v)
    return out


POINTS = r"%p|pp\b|p\.p\.|Pp\.|pt\b|ポイント|퍼센트포인트"
SIGNED = re.compile(rf"(?:(?<![\w.,/])|(?<=\d/))([+\-−]?)(?:[₩$€£¥]\s?)?(\d{{1,3}}(?:,\d{{3}})+(?:\.\d+)?|\d+(?:\.\d+)?)(?![\d,]*\d)\s?({POINTS}|%)?")
RANGE = re.compile(r"\s*(?:~|〜|–|-|to|and|에서|부터|bis|à|a)\s*(?:[₩$€]|KRW\s)?")
SCALE = {"k": 1e3, "K": 1e3, "M": 1e6, "Mio": 1e6, "mi": 1e6, "B": 1e9, "bn": 1e9, "Mrd": 1e9, "Md": 1e9, "bi": 1e9}
SHOWN = re.compile(rf"{AMOUNT.pattern}|(\d[\d,]*(?:\.(\d+))?)\s*({POINTS}|%|(?:{'|'.join(SCALE)})(?![A-Za-z]))?")
SHORT = rf"(?:[kKMB]|\s?(?:{'|'.join(x for x in SCALE if len(x) > 1)})|\s[kKM](?=\s?(?:[₩$€]|[A-Z]{{3}}\b))|\sB(?=\s?[₩$€]))(?![^\W\d_])"  # a lone B after a space is a variant
SHORTENED = re.compile(rf"(?<![\w.,])\d(?:[\d.,\u202f\u00a0]*\d)?{SHORT}")  # ₩9.65M, 1.2k, 9,65 Mio., 9,65 M€
HEAD_SCALE = {**SCALE, "천": 1e3, "千": 1e3, "thousand": 1e3, "Tsd": 1e3, "만": 1e4, "万": 1e4, "백만": 1e6, "百万": 1e6, "million": 1e6, "천만": 1e7,
              "억": 1e8, "億": 1e8, "billion": 1e9}
LEVELS = {80, 90, 95, 97.5, 98, 99, 99.7, 99.73, 99.9}
LEVEL = re.compile(r"[\s-]*の?\s*(?:(?:CI|KI|IC)\b|interval|(?:one|two)-sided|upper|lower|confiden|credib|predict|konfiden|vertrauens|prognose|vorhersage|(?:ober|unter)?grenze"
                   r"|de (?:confian|prédi|previs)|신뢰|예측|구간|단측|양측|상한|하한|信頼|予測|区間|片側|両側|上限|下限)", re.I)
OF_LEVEL = re.compile(r"(?:(?:\b(?:CI|KI|IC)|(?:interval|confiden|konfiden)\w*(?: de \w+)?|区間|구간)\s*(?:à|a|de|von|zu|bei|at|of|[:(（])?"
                      r"|(?:bound|limit|borne|grenze)\w*(?: \w+)?\s*(?:\b(?:à|de|bei|at)|[(（])|(?:상한|하한|上限|下限)\s*[(（])\s*$", re.I)  # 상한 90% alone is a value
HEAD = re.compile(rf"[(\[]\s*(?:단위\s*:?\s*|in\s+)?(?:[₩$€]|[A-Z]{{3}}\b)?\s*({'|'.join(sorted(HEAD_SCALE, key=len, reverse=True))})(?![A-Za-rt-z])")


def _plain(text):
    """Full-width percent signs, and an en dash that stands for a minus, in the plain form."""
    return re.sub(r"(^|[^\d%\s])(\s*)–(?=[₩$€£¥]?\d)", r"\1\2-", text.replace("％", "%"))


def _unit(mark):
    return "" if not mark else "%" if mark == "%" else "%p"


def _rows(md):
    """The numbers of each line of the data table, as (sign, number, unit, has decimals). In a range the unit at the end holds for both numbers.
    A column headed (%) or (만 원), a row named 'Conversion (%)', a % in the cell before and the M of $1.2M give a number a second reading in that unit."""
    commas = len(re.findall(r"(?<![\d.,/])\d{1,3}(?:[. \u202f\u00a0]?\d{3})*,\d{1,2}(?![\d,/])", md))
    if commas > len(re.findall(r"(?<![\d.,/])\d{1,3}(?:,?\d{3})*\.\d{1,2}(?![\d./])", md)):  # a table kept with decimal commas
        md = "\n".join(l10n.canon(x, None if l10n.load()["number"]["decimal"] == "," else "de") for x in md.splitlines())
    rows, heads, last = [], [], ""
    group = {".": "[.]", ",": None}.get(l10n.load()["number"]["group"], "[ \u202f\u00a0]")
    grouped = group and re.compile(rf"(?<![\w.,/])([+\-−]?)(\d{{1,3}}(?:{group}\d{{3}})+)(?![.,]?\d)")
    for text in map(_spell, map(_plain, md.splitlines())):
        if re.fullmatch(r"[\s|:-]*--[\s|:-]*", text):
            heads = [(_unit((re.search(rf"{POINTS}|%", c) or [None])[0]), HEAD_SCALE[m.group(1)] if (m := HEAD.search(c)) else 1) for c in last.split("|")]
        elif "|" not in text:
            heads = []
        last = text
        found = list(SIGNED.finditer(text))
        cells = text.split("|")
        name = re.search(rf"\(({POINTS}|%)\)\s*$", next((c for c in cells if c.strip()), "")) if len(cells) > 1 else None
        rows.append([])
        for m, after in zip(found, found[1:] + [None]):
            mark = m.group(3)
            if not mark and after and RANGE.fullmatch(text[m.end():after.start()]):
                mark = after.group(3)
            sign, v, unit, dec = m.group(1).replace("−", "-"), float(m.group(2).replace(",", "")), _unit(mark), "." in m.group(2)
            rows[-1].append((sign, v, unit, dec))
            short = re.match(SHORT, text[m.end(2):])
            if short:
                rows[-1].append((sign, round(v * SCALE[short.group(0).strip()], 6), "", dec))
            of, scale = heads[at] if (at := text.count("|", 0, m.start())) < len(heads) else ("", 1)
            if not of and 0 < at < len(cells):
                beside = re.fullmatch(rf"\s*({POINTS}|%)\s*", cells[at - 1]) or re.fullmatch(rf"\s*({POINTS}|%)\s*", cells[at + 1] if at + 1 < len(cells) else "")
                of = _unit((name or beside or [None, None])[1])
            if of and not unit or scale != 1:
                rows[-1].append((sign, round(v * scale, 6), unit or of, dec))
        for m in grouped.finditer(text) if grouped else ():  # 4.836 or 2 250 in a table with no decimals to tell its style: a count too
            rows[-1].append((m.group(1).replace("−", "-"), float(re.sub(r"\D", "", m.group(2))), "", False))
    return rows


def _values(shown):
    """The numbers of a value as shown: (start, end, sign, value, half of its last digit, unit). In a range the unit at the end holds for both."""
    text = re.sub(r"(\d)(\s*[~〜–-]\s*[+-]?\d[\d,.]*\s*)([만억万億])", r"\1\3\2\3", l10n.canon(_plain(shown)))
    text = re.sub(r"(\d)-(?=%)", r"\1", text)  # 95-%-KI
    text = re.sub(rf"(\d(?:\s?(?:{POINTS}|%))?)(?:-|\s+-\s+)(?=[₩$€]?\d)", r"\1~", text)  # between two numbers a hyphen is a range, not a minus
    text = re.sub(r"(\d(?:\.(\d+))?)\s*[;,]\s+(?=[+-]?\d[\d,]*(?:\.(\d+))?[^\d()]*[])）])", lambda m: m.group(1) + "~" if len(m.group(2) or "") == len(m.group(3) or "") else m.group(0), text)  # [7.2, 10.8]
    found = list(SHOWN.finditer(text))
    out = []
    for m, after in zip(found, found[1:] + [None]):
        sign = re.search(r"(?<![\d%])([+-])[^\d+~%-]{0,4}$", text[:m.start()])
        begin = sign.start() if sign else m.start()
        if m.group(1) is None:
            v, half = _amount(m.group(0))
            out.append((begin, m.end(), sign and sign.group(1), v, half, ""))
            continue
        mark = m.group(3)
        if not mark and after and after.group(1) and RANGE.fullmatch(re.sub(r"[+-]$", "", text[m.end():after.start()])):
            mark = after.group(3)
        scale = SCALE.get(mark, 1)
        out.append((begin, m.end(), sign and sign.group(1), float(m.group(1).replace(",", "")) * scale, scale / 10 ** len(m.group(2) or "") / 2, _unit(None if mark in SCALE else mark)))
    return out, text


def _found(shown, rows, interval=False):
    """Lines of the data table that hold every number of a value copied into the report, or None when it is words, and a hint when there is no such line.
    The level of an interval is a label. The value may be rounded further, but a plus or minus sign has to agree. A number that stands without a unit counts for a %
    only when it has decimals or its column is headed %, so a count of 34 does not vouch for 34%."""
    values, text = _values(shown)
    if not values:
        return None, ""
    after = [text[x[1]:y] for x, y in zip(values, [v[0] for v in values[1:]] + [None])]
    ranges = [(i, i + 1) for i, gap in enumerate(after[:-1]) if RANGE.fullmatch(gap)]
    ends = {i for pair in ranges for i in pair}
    first, *rest = range(len(values))
    keep = {first, *(i for i in rest if i in ends or values[i][5] or values[i][4] < 0.5 or values[i][3] >= 10)}  # 6 of 7 days: a small count beside a value needs no row of its own
    for i, (start, _, _, v, _, unit) in enumerate(values):  # the level is a label: 95% CI +7.2 to +10.8 pp, IC à 95 % : 7,2 à 10,8, 95% upper bound 2.1%
        if len(values) > 1 and unit == "%" and v in LEVELS and i not in ends and (LEVEL.match(after[i]) or OF_LEVEL.search(text[:start]) or interval and i == 0):
            keep = keep - {i} or set(rest)
            break
    base = next((values[i][5] for i in sorted(keep) if values[i][5]), "")  # +9.0 pp (95% CI 7.2 to 10.8): the ends share its unit

    def minus(i, row):
        """How a row holds a number: with a minus (True), without one (False), both, or not at all."""
        _, _, sign, value, half, unit = values[i]
        unit = unit or (base if i in ends else "")
        signs = {s == "-" for s, v, u, dec in row if abs(v - value) <= half * (1 + 1e-6) and (not sign or (s == "-") == (sign == "-")) and (u == unit or unit and not u and dec)}
        return signs if value else signs and {True, False}  # -0.04 reads 0.0

    def alike(i, j, n):
        """0.5 to 4.9 is not -0.5 to +4.9: ends without a sign are both falls or both rises, and one beside a sign is a rise."""
        a, b = held[i][n], held[j][n]
        return (values[i][2] or False in a) and (values[j][2] or False in b) if values[i][2] or values[j][2] else a & b
    held = {i: [minus(i, row) for row in rows] for i in keep}
    near = {n for n in range(len(rows)) if all(held[i][n] for i in keep)}
    lines = {n for n in near if all(alike(i, j, n) for i, j in ranges)}
    return lines, "" if lines else ", where the table has a minus" if near else ", whose " + ("two ends stand in different rows: copy both from one row" if interval else "numbers stand in different rows: write one macro for each value") if len(keep) > 1 and all(map(any, held.values())) else ""


def _sections(md):
    """(heading, its line numbers) for each ## or ### section of the data table."""
    parts = [("(top)", [])]
    for i, line in enumerate(md.splitlines()):
        m = re.match(r"^#{2,3}\s+(.*)", line)
        if m:
            parts.append((m.group(1).strip(), []))
        else:
            parts[-1][1].append(i)
    return parts


def _figures(raw):
    """(start, end) of every outermost figure. A chart with tabs holds figures of its own."""
    out, depth = [], 0
    for m in re.finditer(r"<(/?)figure\b[^>]*>", raw):
        if not m.group(1):
            depth += 1
            if depth == 1:
                out.append([m.start(), len(raw)])
        elif depth:
            depth -= 1
            if not depth:
                out[-1][1] = m.end()
    return out


def _visible(raw, keep_figures=False):
    if not keep_figures:
        for start, end in reversed(_figures(raw)):
            raw = raw[:start] + " " + raw[end:]
    t = re.sub(r"<(script|style|svg|nav|head|title)\b.*?</\1>", " ", raw, flags=re.S)
    t = re.sub(r'<section id="(?:sources|glossary)".*?</section>', " ", t, flags=re.S)
    t = re.sub(r'<span[^>]*data-ref="[^"]*"[^>]*>.*?</span>', " ", t, flags=re.S)  # floors, params, calc values are not counts read from data
    t = re.sub(r'<span[^>]*class="(?:ratio|delta)[^"]*"[^>]*>.*?</span>', " ", t, flags=re.S)  # traced through data-k and data-n
    t = re.sub(r"<[^>]+>", " ", t)
    return htmlmod.unescape(t)


TAG = re.compile(r"""<([a-zA-Z][\w-]*)\b(?=[^>]*\sdata-)(?:[^>"']|"[^"]*"|'[^']*')*>""")
ATTR = re.compile(r"""([\w-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+))""")


def trace(report, data):
    """Numbers of the report not found in the data table, and data sections no number of the report comes from."""
    page = report.read_text(encoding="utf-8")
    raw = re.sub(r'<td class="num ev-ba">.*?</td>', " ", page)  # what a past change did comes from the ledger, not from this report's data
    md = data.read_text(encoding="utf-8")
    lang = re.search(r'<html[^>]*\slang="([^"]+)"', raw)
    l10n.use(lang.group(1) if lang else "en")
    rows = _rows(md)
    have = _numbers(md) | {v for row in rows for _, v, _, _ in row}
    pairs, computed, used, seen, copied, before = {}, [], set(), set(), 0, None
    charts = _figures(raw)
    only_pct = {v for row in rows for _, v, u, _ in row if u} - {v for row in rows for _, v, u, _ in row if not u}  # 4.65 stands in the table as 4.65% alone
    # The author's own numbers: every macro, and a tag written by hand outside a chart. Charts compute their cells from specs written from the same table
    for m in TAG.finditer(raw):
        at = {k.lower(): htmlmod.unescape(x or y or z) for k, x, y, z in ATTR.findall(m.group(0))}
        copy = at.get("data-ref") in ("calc", "ci") and not {"data-calc", "data-ci", "data-dci", "data-bound"} & at.keys()
        own = copy or {"data-k", "data-d", "data-from", "data-ci", "data-dci", "data-calc"} & at.keys()
        if "data-m" not in at and (not own or any(s <= m.start() < e for s, e in charts)):
            continue
        line = raw.count("\n", 0, m.start()) + 1
        where = f"body source line {at['data-src']}" if "data-src" in at else f"report line {line}"
        lone, lost = [], []  # numbers that stand without a denominator, and those the table does not have
        num = lambda x: float(x.replace(",", "").strip("~≈+−- "))
        try:
            if "data-k" in at and "data-n" in at:
                pairs.setdefault((num(at["data-k"]), num(at["data-n"])), line)
            change = at.get("data-d") or f"{at.get('data-from', '')}>{at.get('data-to', '')}"  # from and to alone: a change written by hand
            for side in ">".join([change, at.get("data-ci", ""), at.get("data-dci", "")]).split(">"):
                k, _, n = side.partition("/")
                if n:
                    pairs.setdefault((num(k), num(n)), line)
                elif k.strip():
                    lone.append(num(k))
            if "data-of" in at:
                lone.append(num(at["data-of"]))
        except ValueError:
            computed.append((f"a number that cannot be read in {m.group(0)[:90]}", where))
            continue
        lost = [f"{v:.12g}" for v in lone if v not in have]
        if lost:
            computed.append((", ".join(lost) + (" as the n of an upper bound" if "data-of" in at else f" in the change {change}"), where))
        used |= set(lone)
        if "data-calc" in at:
            try:
                expr = formula(at["data-calc"])[0]
                nums = evaluate(expr)[1]
            except Bad as e:
                computed.append((str(e), where))
                continue
            used |= {v for v, _ in nums}
            times = lambda v: re.search(rf"[*×]\s*{v:.0f}(?![\d.])|(?<![\d./÷]){v:.0f}\s*[*×]", re.sub(r"[,\s]", "", expr))
            # a whole number under 10 is a count of weeks or arms, and a number times 1,000 changes the unit
            lost = [f"{v:.12g}{'%' if pc else ''}" for v, pc in nums
                    if not (any((u or dec) and abs(v - x) < 1e-9 for row in rows for _, x, u, dec in row) if pc else
                            v in have or v < 10 and v.is_integer() or v in (100, 1000, 10000) and times(v))]
            lost += [f"{v:.12g} without its sign (the table has {v:.12g}%, and no row for a count of {v:.12g})" for v, pc in nums if not pc and v in only_pct and not (v in (100, 1000, 10000) and times(v))]
            if lost:
                computed.append((f"{', '.join(lost)} in the formula {at['data-calc']}", where))
        elif copy:
            close = raw.find(f"</{m.group(1)}>", m.end())
            shown = htmlmod.unescape(re.sub(r"<[^>]+>|\u2060", "", raw[m.end():close])).strip()
            lines, hint = _found(shown, rows, at["data-ref"] == "ci")
            copied += bool(lines)
            seen |= lines or set()
            if lines is not None and not lines:
                computed.append((shown + hint, where))
            elif lines and before and at["data-ref"] == "ci" and not lines & before[1] and re.fullmatch(r"[^.!?。;]{0,60}", re.sub(r"<[^>]+>", "", re.sub(r"</(?:li|p|t[dh]|div|h\d|d[td])>", ".", raw[before[2]:m.start()]))):
                computed.append((f"{before[0]} with its interval {shown} in one row", where))
            before = (shown, lines, close) if lines and at["data-ref"] == "calc" else None
    bad_pairs = sorted(((k, n), line) for (k, n), line in pairs.items() if (k > 1 and k not in have) or n not in have)
    text = _visible(raw)
    dates = l10n.load()["dates"]
    names = "|".join([re.escape(x) for x in dates["months"]] + [MONTHS])
    dot = r"\.?" if "{d}." in dates["md"] else ""  # am 12. Januar
    own = rf"|(?<![\d.,]){DAY}\.(?:1[0-2]|0?[1-9])\.(?:\d{{4}}|\d\d)?(?!\d)" if dot else ""  # am 14.12.
    if l10n.lang() == "en":
        own = r"|(?<![\d.,])(?:1[0-2]|0?[1-9])\s?[ap]\.?m\b"  # at 10 am
        text = re.sub(r"\b(Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.\s+(?=\d)", r"\1 ", text)  # the point of Dec. 14 ends no sentence
    months = re.compile(rf"(?:{names})\.?\s*{DAY}(?:(?:,\s*{DAY})*{TO}{DAY})?(?!\d|[,./]\d)\b|\b(?:{DAY}{dot}{TO})?{DAY}{dot}\s*(?:de\s+)?(?:{names})(?![^\W\d_]){own}", re.I)  # Dec 18, 11 to 14 December, 18 de dez.
    counts, decimals = {}, {}
    for snt in re.split(r"(?<=[.!?。])\s+(?![a-zà-ÿ])" + (rf"(?!(?:{names}))" if dot else "") + r"|\n", text):
        for m in AMOUNT.finditer(snt):  # written in units of ten thousand, so it is a rounded number
            v, half = _amount(m.group(0))
            if v >= 10 and not any(abs(x - v) <= half for x in have):
                counts.setdefault(v, re.sub(r"\s+", " ", snt).strip()[:90])
        for m in SHORTENED.finditer(snt):  # ₩9.65M is rounded too
            for _, _, _, v, half, _ in _values(m.group(0))[0][:1]:
                if not any(abs(x - v) <= half * (1 + 1e-6) for x in have):
                    counts.setdefault(v, re.sub(r"\s+", " ", snt).strip()[:90])
        clean = AMOUNT.sub(" ", SHORTENED.sub(" ", snt))
        for pattern in (*NOT_COUNTS, months):
            clean = pattern.sub(" ", clean)
        for m in re.finditer(r"(?<![A-Za-z0-9_.,])\d{1,3}(?:,?\d{3})*\.(\d+)(?!\d|[.,]\d|[A-WYZa-wyz])", l10n.canon(clean)):  # 4.6회 and 1.65x too, 1.24.0 not
            v = float(m.group(0).replace(",", ""))
            if not any(abs(x - v) <= 0.5 / 10 ** len(m.group(1)) + 1e-9 for x in have):
                decimals.setdefault(m.group(0), re.sub(r"\s+", " ", snt).strip()[:90])
        for m in re.finditer(r"(?<![\d.,])\d{1,3}(?:[,\u202f\u00a0]\d{3})+(?![\d])(?![.,]\d)|(?<![\d.,])\d{2,}(?![\d])(?![.,]\d)|(?<![\d.,])\d{1,3}(?:\.\d{3})+(?![\d])(?![.,]\d)", clean):
            v = _num(m.group(0))
            if v is None or v < 10 or 1900 <= v <= 2100 and m.group(0).isdigit() or v in have:
                continue
            counts.setdefault(v, re.sub(r"\s+", " ", snt).strip()[:90])
    report_nums = _numbers(_visible(page, keep_figures=True)) | {x for kn in pairs for x in kn} | used
    unused = []
    plain = md.splitlines()
    for head, at in _sections(md):
        nums = {v for i in at for v in _numbers(plain[i]) | {v for _, v, _, _ in rows[i]} if v >= 10 and not 1900 <= v <= 2100}
        if nums and not nums & report_nums and not seen & set(at):
            unused.append(head)
    return bad_pairs, sorted(counts.items()), unused, computed, copied, list(decimals.items())


def trace_lines(report, data):
    bad_pairs, counts, unused, computed, copied, decimals = trace(report, data)
    out = []
    if bad_pairs:
        out.append(f"- k/n pairs not in the data table ({len(bad_pairs)}): " + "; ".join(f"{k:,.12g}/{n:,.12g} (report line {line})" for (k, n), line in bad_pairs))
    if computed:
        out.append(f"- computed values not in the data table ({len(computed)}): " + "; ".join(f"{what} ({where})" for what, where in computed))
    if counts:
        out.append(f"- counts in the prose not in the data table ({len(counts)}): " + "; ".join(f"{v:,.12g} in '{ctx}'" for v, ctx in counts[:15])
                   + (f"; and {len(counts) - 15} more" if len(counts) > 15 else ""))
    if unused:
        out.append(f"- data table sections no number of the report comes from ({len(unused)}): " + "; ".join(unused))
    if not out:
        out.append("- every k/n pair, computed value and count in the prose is in the data table, and every data section is used")
    if decimals:
        out.append(f"- decimals typed as plain text that the data table does not have, for you to check ({len(decimals)}): " + "; ".join(f"{v} in '{ctx}'" for v, ctx in decimals[:10])
                   + (f"; and {len(decimals) - 10} more" if len(decimals) > 10 else "") + ". As {{calc ...}} or {{ref calc ...}} they would be looked up")
    if copied:
        out.append(f"- {copied} values typed by hand (ref calc, ref ci, a tag written by hand) were matched by number and sign alone. A slip that lands on another number of the table passes, so write arithmetic as {{{{calc formula unit}}}}")
    return out, bool(bad_pairs or counts or computed)


def cmd_trace(args):
    if not args:
        raise Bad("give the built report: review.py trace report.en.html [--data report.data.md]")
    src, data = _paths(args)
    lines, bad = trace_lines(src, data)
    print("\n".join(lines))
    print("\nA number missing from the data table is a mistake or a missing row. Arithmetic belongs in {{calc formula unit}}, which the build works out; "
          "a value a script printed belongs in the table's computed rows, with its sign." if bad else "")
    return 1 if bad else 0


def _paths(args):
    src = pathlib.Path(args[0])
    if not src.is_file():
        raise Bad(f"no such report: {src}")
    guess = src.parent / (re.sub(r"\.[A-Za-z]{2}(?:-[A-Za-z]{2})?\.html$|\.html$", "", src.name) + ".data.md")
    if "--data" in args:
        i = args.index("--data")
        if i + 1 >= len(args) or args[i + 1].startswith("--"):
            raise Bad("--data needs a path: --data report.data.md")
        data = pathlib.Path(args[i + 1])
        if not data.is_file():
            raise Bad(f"no such data table: {data}")
    else:
        data = guess if guess.is_file() else src.with_name(src.name.removesuffix(".html") + ".data.md")
        if not data.is_file():
            raise Bad(f"no data table at {data}. Pass --data <path>; the reviewer needs the received numbers")
    return src, data


def audit_lines(raw, lang):
    """The parts of the argument a senior reviewer audits without reading the readings: comparisons and their bases, claims
    of cause and absence, ladder tests, sizing and owners."""
    l10n.use(lang)
    chk = l10n.load()["check"]
    out = ["## Comparisons and bases", ""]
    decl = re.search(r'<dd[^>]*data-baseline="([^"]*)"[^>]*>(.*?)</dd>', raw, re.S)
    if decl:
        ab = re.search(r'data-abnormal="([^"]*)"', decl.group(0))
        out.append(f"- Declared base: {decl.group(1)}" + (f"; abnormal periods: {ab.group(1)}" if ab else "; no abnormal period declared") + f". {clean(re.sub(r'<[^>]+>', ' ', decl.group(2)))}")
    else:
        out.append("- Declared base: none in the metric definitions")
    rows = []
    for m in re.finditer(r'<span data-src="(\d+)" data-m="(d|dci)"((?:[^>"]|"[^"]*")*)>(.*?)</span>', raw, re.S):
        attrs, shown = m.group(3), clean(re.sub(r"<[^>]+>", "", m.group(4)))
        opened = raw.rfind("data-alt-baseline", 0, m.start())
        alt = "second base (data-alt-baseline)" if opened >= 0 and raw.count("<", opened, m.start()) < 6 else ""
        if m.group(2) == "d":
            f, t = re.search(r'data-from="([^"]*)"', attrs), re.search(r'data-to="([^"]*)"', attrs)
            rows.append(f"| {m.group(1)} | change | {f.group(1) if f else ''} | {t.group(1) if t else ''} | {shown} | {alt} |")
        else:
            d = re.search(r'data-dci="([^"]*)"', attrs)
            a, _, b = (d.group(1) if d else "").partition(">")
            rows.append(f"| {m.group(1)} | interval of the difference | {a} | {b} | {shown} | {alt} |")
    if rows:
        out += ["", "Changes are in percent (rates) or counts; intervals in k/n.", "",
                "| Body line | Kind | From | To | Shown | Note |", "|---|---|---|---|---|---|", *rows]
    out += ["", "## Claims to audit", ""]
    text = re.sub(r"<(script|style|svg|nav|head)\b.*?</\1>", " ", raw, flags=re.S)
    text = re.sub(r'<section id="(?:sources|glossary)".*?</section>', " ", text, flags=re.S)
    plain = htmlmod.unescape(re.sub(r"<[^>]+>", " ", text))
    sentences = [clean(x) for x in re.split(r"(?<=[.!?。])\s+|\n", plain) if x.strip()]
    found = 0
    for label, key in (("cause or attribution", "attribution_claims"), ("absence", "absence_claims"), ("experiment wording", "experiment_words")):
        rx = chk.get(key)
        if not rx:
            continue
        hits = list(dict.fromkeys(x for x in sentences if re.search(rx, x, re.I) and len(x) > 12))
        for h in hits[:12]:
            out.append(f"- ({label}) {h[:220]}")
            found += 1
    if not found:
        out.append("- none found by the word lists; read the conclusions above for cause words anyway")
    out += ["", "## Plans, tests and owners", ""]
    th = re.search(r'<p class="threshold"([^>]*)>', raw)
    own = re.search(r'data-owner="([^"]*)"', th.group(1)) if th else None
    out.append(f"- Decision owner on the threshold date: {own.group(1) if own else 'none named'}")
    for m in re.finditer(r'<div class="dg-tier dg-test"[^>]*data-by="([^"]*)"[^>]*>(.*?)<p class="meta dg-meta">', raw, re.S):
        body = m.group(2)
        f = lambda cls: clean(htmlmod.unescape(re.sub(r"<[^>]+>", " ", (re.search(rf'<dd class="{cls}">(.*?)</dd>', body, re.S) or [None, ""])[1])))
        out.append(f"- Test by {m.group(1)}: predict: {f('dg-predict')} | reject: {f('dg-kill')} | unclear: {f('dg-unclear') or 'not stated'}")
    for m in re.finditer(r'<[a-z]+[^>]*data-sizes="([^"]*)"[^>]*>', raw):
        el = re.search(r'data-eligible="([^"]*)"', m.group(0))
        nx = re.search(r'data-next="([^"]*)"', m.group(0))
        out.append(f"- Sizing on '{m.group(1)}': eligible per week {el.group(1) if el else 'not stated'}; runs as next action {nx.group(1) if nx else 'none'}")
    return out


def cmd_brief(args):
    if not args:
        raise Bad("give the built report: review.py brief report.en.html [--data report.data.md]")
    src, data = _paths(args)
    p = Packet()
    p.feed(src.read_text(encoding="utf-8"))
    if not p.status:
        raise Bad(f"{src} has no verdict. Build it with fill.py first")
    out = [f"# Review packet: {clean(p.title)}", "",
           f"Report: `{src.resolve()}` (lang {p.lang}). Data: `{data.resolve()}`.",
           "Reviewer: follow `references/review.md`. Do not open the report HTML or its `.src.html`; work from this packet and the data files.", "",
           "## Conclusions to test", "",
           f"- Verdict: `{p.status}`. {first(p, 'verdict-line')}"]
    if first(p, "verdict-why"):
        out.append(f"- Verdict reason: {first(p, 'verdict-why')}")
    if first(p, "verdict-guard"):
        out.append(f"- Guard on the verdict: {first(p, 'verdict-guard')}")
    out.append(f"- Recommendation: {first(p, 'reco-line')}")
    for i, r in enumerate(p.reasons, 1):
        out.append(f"- Reason {i}: {clean(r)}")
    out.append(f"- Threshold that would change the decision: {first(p, 'threshold')}")
    raw_src = src.read_text(encoding="utf-8")
    panel = re.search(r'<div class="panel next">.*?<ol>(.*?)</ol>', raw_src, re.S)
    items = re.findall(r"<li>(.*?)</li>", panel.group(1), re.S) if panel else []
    plain = lambda h: clean(htmlmod.unescape(re.sub(r"<[^>]+>", " ", h)))
    if items:  # with owner, due date and done-when, so the reviewer can check items C and L
        for i, li in enumerate(items, 1):
            what = re.search(r'<span class="what"[^>]*>(.*?)</span>', li, re.S)
            meta = re.search(r'<span class="meta">(.*)</span>', li, re.S)
            out.append(f"- Next action {i}: {plain(what.group(1)) if what else plain(li)}" + (f" ({plain(meta.group(1))})" if meta else ""))
    else:
        for i, w in enumerate(dict.fromkeys(clean(w) for _, w in p.text["what"]), 1):  # reading strips repeat the actions they point at
            out.append(f"- Next action {i}: {w}")
    out += ["", "## Key numbers as shown", "", "| # | Name | Value | Change | n and interval | Confidence |", "|---|---|---|---|---|---|"]
    for k in range(1, p.kpis + 1):
        cell = lambda f: next((clean(v) for i, v in p.text[f] if i == k), "").replace("|", "/")
        out.append(f"| {k} | {cell('kpi-label')} | {cell('kpi-value')} | {cell('kpi-delta')} | {cell('kpi-n')} | {cell('kpi-conf')} |")
    out += ["", "## Metric definitions as stated", ""]
    for dt_, dd in p.conditions:
        out.append(f"- {clean(dt_)}: {clean(dd)}")
    if p.sources:
        out += ["", f"Principles cited: {', '.join(p.sources)}"]
    raw = src.read_text(encoding="utf-8")
    out += [""] + audit_lines(raw, p.lang)
    trace_out, _ = trace_lines(src, data)
    out += ["", "## Provenance (review.py trace)", "", *trace_out]
    out += ["", "## Data table", "", data.read_text(encoding="utf-8").strip(), "",
            "## Recount", "",
            "At least 10 numbers from the conclusions, the key numbers and the tables above, each recomputed with stats.py.", "",
            "| # | Number as shown | Command | Output | Match |",
            "|---|---|---|---|---|", "",
            "## Senior analyst checklist", "",
            "Answer every row: `pass` with the evidence, or the finding ID (R1, R2, ...).", "",
            "| Item | Check | Question | Result | Evidence |",
            "|---|---|---|---|---|",
            *[f"| {i} | {name} | {q} |  |  |" for i, name, q in CHECKLIST], "",
            "## Findings", "",
            "| ID | Severity | Finding | Evidence | Fix | Resolution |",
            "|---|---|---|---|---|---|", "",
            "Verdict after review: ", ""]
    sys.stdout.reconfigure(encoding="utf-8") if hasattr(sys.stdout, "reconfigure") else None
    print("\n".join(out))
    return 0


ROW = re.compile(r"^\|\s*(R\d+)\s*\|(.*)\|\s*$")
CELL = re.compile(r"(?<!\\)\|")  # a pipe inside a cell is written \|


def cmd_done(args):
    if not args:
        raise Bad("give the review file: review.py done report.en.review.md")
    path = pathlib.Path(args[0])
    if not path.is_file():
        raise Bad(f"no such review: {path}")
    text = path.read_text(encoding="utf-8")
    head = re.search(r"^## Findings\s*$", text, re.M)
    if not head:
        raise Bad("no '## Findings' section. Make the packet with `review.py brief`")
    findings = text[head.end():]
    rows = []
    for line in findings.splitlines():
        m = ROW.match(line)
        if m:
            cells = [c.strip() for c in CELL.split(m.group(2))]
            if len(cells) != 5:
                raise Bad(f"{m.group(1)}: a finding row needs 6 columns (ID, Severity, Finding, Evidence, Fix, Resolution)")
            rows.append((m.group(1), *cells))
    if not rows:
        print("no findings in the review. If the reviewer found nothing, write one row R1 minor 'no findings' with the checks it ran, so the review is on record")
        return 1
    problems = []
    for rid, sev, finding, evidence, fix, res in rows:
        sev = sev.lower()
        if sev not in SEVERITIES:
            problems.append(f"{rid}: severity must be one of {', '.join(SEVERITIES)} (got '{sev}')")
        if not evidence:
            problems.append(f"{rid}: no evidence. A finding needs numbers, a command output or a quote from the data")
        r = res.lower()
        if not (r.startswith("fixed:") or r.startswith("rebutted:")) or len(res.split(":", 1)[1].strip()) < 8:
            problems.append(f"{rid}: no resolution. Write 'fixed: <what changed>' or 'rebutted: <why, with evidence>'")
        elif sev == "blocker" and r.startswith("rebutted:") and not re.search(r"\d", res):
            problems.append(f"{rid}: a blocker can be rebutted only with numbers (a recount, a command output)")
    rec = re.search(r"^## Recount\s*$(.*?)^## ", text, re.M | re.S)
    recount = [ln for ln in (rec.group(1).splitlines() if rec else []) if re.match(r"^\|\s*\d+\s*\|", ln) and "stats.py" in ln]
    if len(recount) < 10:
        problems.append(f"the recount has {len(recount)} rows with a stats.py command. Recompute at least 10 numbers")
    chk = re.search(r"^## Senior analyst checklist\s*$(.*?)^## ", text, re.M | re.S)
    answered = {}
    for ln in (chk.group(1).splitlines() if chk else []):
        m = re.match(r"^\|\s*([A-L])\s*\|(.*)\|\s*$", ln)
        if m:
            cells = [c.strip() for c in CELL.split(m.group(2))]
            answered[m.group(1)] = len(cells) >= 4 and bool(cells[2]) and bool(cells[3])
    open_items = [i for i, _, _ in CHECKLIST if not answered.get(i)]
    if open_items:
        problems.append(f"the senior analyst checklist has no result and evidence for {', '.join(open_items)}")
    verdict = re.search(r"^Verdict after review:[ \t]*(\S.*)$", findings, re.M)
    if not verdict:
        problems.append("no 'Verdict after review:' line. Write the verdict that stands after the fixes, and whether it changed")
    counts = {s: sum(1 for r in rows if r[1].lower() == s) for s in SEVERITIES}
    print(f"findings {len(rows)}: blocker {counts['blocker']}, major {counts['major']}, minor {counts['minor']}")
    if problems:
        for p in problems:
            print(f"- {p}")
        print(f"\nFail: {len(problems)} open item(s)")
        return 1
    print(f"Pass: every finding is resolved. {verdict.group(1).strip()}")
    return 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2 if not argv else 0
    cmd, args = argv[0], argv[1:]
    try:
        if cmd == "brief":
            return cmd_brief(args)
        if cmd == "done":
            return cmd_done(args)
        if cmd == "trace":
            return cmd_trace(args)
        print(__doc__)
        return 2
    except Bad as e:
        print(e)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
