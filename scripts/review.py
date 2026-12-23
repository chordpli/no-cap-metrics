#!/usr/bin/env python3
"""Independent review of a built report: a second analyst who sees the conclusions and the data, not the argument.

Usage:
  python3 -I scripts/review.py brief report.en.html [--data report.data.md] > report.en.review.md
                                     the review packet: verdict, recommendation and its reasons, threshold, key numbers,
                                     metric definitions and the data table. Caveats, metric
                                     readings and the rest of the body are left out on purpose, so the reviewer finds
                                     alternative explanations without being led by the author's
  python3 -I scripts/review.py trace report.en.html [--data report.data.md]
                                     number provenance: every k/n pair of a rate macro and every count in the prose must appear in the
                                     data table (computed values go in its computed table, or carry data-ref="calc" in the report).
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

FIELDS = ("verdict-line", "verdict-why", "verdict-guard", "reco-line", "threshold", "what",
          "kpi-label", "kpi-value", "kpi-delta", "kpi-n", "kpi-conf")
SEVERITIES = ("blocker", "major", "minor")


class Bad(Exception):
    pass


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


def _num(tok):
    t = re.sub(r"[,   ]", "", tok)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", t):  # 1.383 as a thousands group (de, pt-BR)
        t = t.replace(".", "")
    try:
        return float(t)
    except ValueError:
        return None


def _spell(text):
    """Korean units of ten thousand written out: "18만 7,000" is 187,000 and "1억 2,000만" is 120,000,000."""
    big = {"만": 10 ** 4, "억": 10 ** 8}
    f = lambda t: float(t.replace(",", ""))
    def one(m):
        parts = re.findall(r"(\d[\d,]*(?:\.\d+)?)\s*(만|억)", m.group(0))
        rest = re.search(r"[만억]\s*(\d[\d,]*)$", m.group(0))
        return f"{round(sum(f(n) * big[u] for n, u in parts) + (f(rest.group(1)) if rest else 0)):,}"
    return re.sub(r"\d[\d,]*(?:\.\d+)?\s*[만억](?:\s*\d[\d,]*(?:\.\d+)?\s*만)?(?:\s*\d{1,3}(?:,\d{3})+|\s*\d{1,4}(?!\d|\s*천))?", one, text)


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


def _sections(md):
    """(heading, text) for each ## or ### section of the data table."""
    parts, head, buf = [], "(top)", []
    for line in md.splitlines():
        m = re.match(r"^#{2,3}\s+(.*)", line)
        if m:
            parts.append((head, "\n".join(buf)))
            head, buf = m.group(1).strip(), []
        else:
            buf.append(line)
    parts.append((head, "\n".join(buf)))
    return [(h, t) for h, t in parts if t.strip()]


def _visible(raw, keep_figures=False):
    t = re.sub(r"<(script|style|svg|nav|head|title)\b.*?</\1>", " ", raw, flags=re.S)
    if not keep_figures:
        t = re.sub(r"<figure\b.*?</figure>", " ", t, flags=re.S)
    t = re.sub(r'<section id="(?:sources|glossary)".*?</section>', " ", t, flags=re.S)
    t = re.sub(r'<span[^>]*data-ref="[^"]*"[^>]*>.*?</span>', " ", t, flags=re.S)  # floors, params, calc values are not counts read from data
    t = re.sub(r'<span[^>]*class="(?:ratio|delta)[^"]*"[^>]*>.*?</span>', " ", t, flags=re.S)  # traced through data-k and data-n
    t = re.sub(r"<[^>]+>", " ", t)
    return htmlmod.unescape(t)


def trace(report, data):
    """Numbers of the report not found in the data table, and data sections no number of the report comes from."""
    raw = report.read_text(encoding="utf-8")
    md = data.read_text(encoding="utf-8")
    have = _numbers(md)
    pairs = {}
    # the author's own numbers: rate macros (r, rn, rci, ci, dci). Charts compute their cells from specs written from the same table
    for m in re.finditer(r'<span\b[^>]*\bdata-m="(?:r|rn|rci|ci|dci)"[^>]*>', raw):
        tag, line = m.group(0), raw.count("\n", 0, m.start()) + 1
        kn = re.search(r'data-k="~?([\d.]+)" data-n="~?([\d.]+)"', tag)
        if kn:
            pairs.setdefault((float(kn.group(1)), float(kn.group(2))), line)
        for c in re.findall(r'data-d?ci="([^"]+)"', tag):
            for a, b in re.findall(r"~?([\d.]+)/~?([\d.]+)", c):
                pairs.setdefault((float(a), float(b)), line)
    bad_pairs = sorted(((k, n), line) for (k, n), line in pairs.items() if (k > 1 and k not in have) or n not in have)
    text = _spell(_visible(raw))
    lang = re.search(r'<html[^>]*\slang="([^"]+)"', raw)
    l10n.use(lang.group(1) if lang else "en")
    names = "|".join(re.escape(x) for x in l10n.load()["dates"]["months"])
    months = rf"(?:{names})\.?\s*\d{{1,2}}(?:\s*(?:[~–-]|to|and|bis|au|a)\s*\d{{1,2}}(?![\d,./%]))?\b|\b\d{{1,2}}\.?\s*(?:de\s+)?(?:{names})" if names else ""  # dates such as Dec 18 or 18 de dez.
    counts = {}
    for snt in re.split(r"(?<=[.!?。])\s+|\n", text):
        clean = re.sub(r"\d+\s*/\s*\d+(?:\s*/\s*\d+)?", " ", re.sub(r"\d{4}-\d{2}-\d{2}|\d{1,2}\s*(?:월|月)\s*\d{1,2}\s*(?:일|日)", " ", snt))
        clean = re.sub(r"\b(?:1[0-2]|0?[1-9])/(?:3[01]|[12]\d|0?[1-9])(?:\s*[~〜–-]\s*(?:3[01]|[12]\d|0?[1-9])(?![\d,./]))?\b|\d+(?:[.,]\d+)?\s*(?:%|％|pp|%p|p\.p\.|Pp\.|pt|ポイント)", " ", clean)
        clean = re.sub(r"\b\d{1,3}\s*:\s*\d{1,3}\b|\b\d+\s*(?:hours?|시간|Stunden|heures|時間|horas)", " ", clean)  # a split, a clock time, a duration
        clean = re.sub(r"[A-Za-z]+[-\d.]*\d", " ", clean)
        clean = re.sub(months, " ", clean, flags=re.I) if months else clean
        for m in re.finditer(r"(?<![\d.,])\d{1,3}(?:[,\u202f\u00a0]\d{3})+(?![\d])(?![.,]\d)|(?<![\d.,])\d{2,}(?![\d])(?![.,]\d)|(?<![\d.,])\d{1,3}(?:\.\d{3})+(?![\d])(?![.,]\d)", clean):
            v = _num(m.group(0))
            if v is None or v < 10 or 1900 <= v <= 2100 or v in have:
                continue
            counts.setdefault(v, re.sub(r"\s+", " ", snt).strip()[:90])
    report_nums = _numbers(_visible(raw, keep_figures=True)) | {x for kn in pairs for x in kn}
    unused = []
    for head, body in _sections(md):
        nums = {v for v in _numbers(body) if v >= 10 and not 1900 <= v <= 2100}
        if nums and not nums & report_nums:
            unused.append(head)
    return bad_pairs, sorted(counts.items()), unused


def trace_lines(report, data):
    bad_pairs, counts, unused = trace(report, data)
    out = []
    if bad_pairs:
        out.append(f"- k/n pairs not in the data table ({len(bad_pairs)}): " + "; ".join(f"{k:g}/{n:g} (report line {line})" for (k, n), line in bad_pairs))
    if counts:
        out.append(f"- counts in the prose not in the data table ({len(counts)}): " + "; ".join(f"{v:g} in '{ctx}'" for v, ctx in counts[:15])
                   + (f"; and {len(counts) - 15} more" if len(counts) > 15 else ""))
    if unused:
        out.append(f"- data table sections no number of the report comes from ({len(unused)}): " + "; ".join(unused))
    if not out:
        out.append("- every k/n pair and every count in the prose is in the data table, and every data section is used")
    return out, bool(bad_pairs or counts)


def cmd_trace(args):
    if not args:
        raise Bad("give the built report: review.py trace report.en.html [--data report.data.md]")
    src, data = _paths(args)
    lines, bad = trace_lines(src, data)
    print("\n".join(lines))
    print("\nComputed values belong in the data table's computed table, or in a data-ref=\"calc\" macro in the report." if bad else "")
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
