#!/usr/bin/env python3
"""Independent review of a built report: a second analyst who sees the conclusions and the data, not the argument.

Usage:
  python3 -I scripts/review.py brief report.en.html [--data report.data.md] > report.en.review.md
                                     the review packet: verdict, recommendation and its reasons, threshold, key numbers,
                                     measurement conditions and the step 1 data table. Interpretation traps, metric
                                     readings and the rest of the body are left out on purpose, so the reviewer finds
                                     alternative explanations without being led by the author's
  python3 -I scripts/review.py done report.en.review.md
                                     checks that every finding in the review has a resolution: "fixed: ..." or
                                     "rebutted: ..." with the evidence. A blocker can be rebutted only with numbers.

The reviewer follows references/review.md and appends its findings table to the packet.
Run without arguments, it prints this help and exits with code 2 (like the other scripts).
"""
import pathlib
import re
import sys
from html.parser import HTMLParser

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


def cmd_brief(args):
    if not args:
        raise Bad("give the built report: review.py brief report.en.html [--data report.data.md]")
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
        data = guess
        if not data.is_file():
            raise Bad(f"no data table at {data}. Pass --data <path>; the reviewer needs the received numbers")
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
    for i, (_, w) in enumerate(p.text["what"], 1):
        out.append(f"- Next action {i}: {clean(w)}")
    out += ["", "## Key numbers as shown", "", "| # | Name | Value | Change | n and interval | Confidence |", "|---|---|---|---|---|---|"]
    for k in range(1, p.kpis + 1):
        cell = lambda f: next((clean(v) for i, v in p.text[f] if i == k), "").replace("|", "/")
        out.append(f"| {k} | {cell('kpi-label')} | {cell('kpi-value')} | {cell('kpi-delta')} | {cell('kpi-n')} | {cell('kpi-conf')} |")
    out += ["", "## Measurement conditions as stated", ""]
    for dt_, dd in p.conditions:
        out.append(f"- {clean(dt_)}: {clean(dd)}")
    if p.sources:
        out += ["", f"Principles cited: {', '.join(p.sources)}"]
    out += ["", "## Data table (step 1)", "", data.read_text(encoding="utf-8").strip(), "",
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
        print(__doc__)
        return 2
    except Bad as e:
        print(e)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
