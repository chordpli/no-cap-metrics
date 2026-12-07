#!/usr/bin/env python3
"""Puts a body file into the template (assets/template.html) and turns macros and chart specs into final markup. Standard library only.

It exists so ratios and CSS are never typed by hand. Give the numerator and denominator and it writes the value,
the interval and the attributes the checker reads. Run scripts/check afterwards. Macros go in text, never inside tag attributes.

Usage:
  python3 -I scripts/fill.py --skeleton --lang en > report.en.src.html  body skeleton (header, main, footer) with fixed labels in that language
  python3 -I scripts/fill.py report.en.src.html --out report.en.html    put the body into the template and expand macros and charts
  python3 -I scripts/fill.py report.en.html                             a finished file (with <html>) is updated in place
  python3 -I scripts/fill.py report.en.src.html --dry                   show what each macro becomes, with line numbers, without writing
  Options: --title "<title>" (default: the body's h1), --lang <code> (ko, en, fr, de, ...)

Report language: --lang, else the language tag in the file name (name.fr.src.html), else <html lang> of a finished file,
else a guess from the letters (Hangul is ko, otherwise en). Fixed text, number format and checks follow locales/<code>/.

Skeleton placeholders are double square brackets [[instructions]]; replace them with text. Macros are double braces
{{name ...}}; put numbers in them. A macro-shaped placeholder such as {{r num/den}} is an error until it has numbers.

Macros (inside double braces). Examples show the English format; other languages use their own decimal mark and units:
  r 210/1546            13.6%                                  measured rate
  rn 210/1546 devices   13.6% (210/1,546 devices)              rate with numerator and denominator
  rn 210/1546 users/devices   13.6% (210 users/1,546 devices)  different units, split with /
  rci 210/1546 devices  13.6% (210/1,546 devices, 95% CI 12.0–15.4%)
  ci 210/1546           12.0–15.4%                             95% Wilson interval only
  rule3 141             2.1%                                   95% upper bound for zero events (3/n)
  d 145>214 %           +47.6%                                 relative change. Unit %p gives the difference, x gives a multiple (two decimals by default), anything else the count difference
  d 248/2362>318/1546 %p   +10.1 pp                            the two rates may be written as fractions
  dci 248/2362>318/1546    +7.7–+12.5 pp                       95% interval of the difference of two rates (Newcombe)
  ref floor 10%         10%                                    a reference number or computed value, kinds below
  src S20               S20                                    link to that row of the sources table
  cite S20 X03 D14      rows of the sources table (inside tbody)
  glossary              dt and dd rows for the terms used in the body, from the glossary of the report language. Wrapped in a folded box

Industry terms in body text (the "find" words of the glossary) are wrapped once per section in a dotted-underline tooltip (span.term).
Macro output, charts, links, code, and the sources and glossary sections are not wrapped (references/visual.md section 11).
  r, rn, rci, ci, dci, rule3 and d take a decimal count at the end (r 4/214 2, d 248/2362>318/1546 %p 2).
  Write a difference (d ... %p) and its interval (dci) with the same decimals. The checker recomputes dci and flags a mismatch.
  Back-calculated numbers get a leading ~. rn ~16/~480 devices prints 3.3% (≈16/≈480 devices).
  Numerator only is ~5/57, denominator only 248/~2362. d and dci accept it too (d ~2362>1546 %), and the checker reads the mark.

ref kinds: target, floor, benchmark (industry value), ci (interval), calc (computed by a script),
           level (confidence level), param (design value), axis (axis tick), quote, reported (rate received without n), example (illustrative assumption)

Chart specs (a chart replaces the spec. Kinds: bars, funnel, interval, delta, stack, spark and others. Fields: scripts/charts.py --help):
  <script type="application/json" data-chart="bars">{"label":"WAU","unit":"users","points":[...]}</script>
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import charts  # noqa: E402
import cite  # noqa: E402
from stats import newcombe, wilson  # noqa: E402
import l10n  # noqa: E402

TEMPLATE = os.path.join(os.path.dirname(HERE), "assets", "template.html")
MARKS = (("<!-- body start -->", "<!-- body end -->"),)
NAMES = "glossary|rci|rn|rule3|ref|cite|src|dci|ci|r|d"
MACRO = re.compile(r"\{\{\s*(" + NAMES + r")(?:\s+([^{}]*?))?\s*\}\}")
CHART = re.compile(r'<script\s+type="application/json"\s+data-chart="([\w-]+)"\s*>(.*?)</script>', re.S)
REFS = {"target", "floor", "benchmark", "ci", "calc", "level", "param", "axis", "quote", "reported", "example"}


class Bad(Exception):
    pass


def comma(v):
    return l10n.smart(v)


def plain(v):
    return f"{v:.0f}" if float(v).is_integer() else f"{v:g}"


FRAC = re.compile(r"\s*([~≈]?)([\d,.]+)\s*/\s*([~≈]?)([\d,.]+)\s*")


def frac(text):
    m = FRAC.fullmatch(text)
    if not m:
        raise Bad(f"not a numerator/denominator: {text}")
    k, n = float(m.group(2).replace(",", "")), float(m.group(4).replace(",", ""))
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
    try:
        return float(text.replace(",", ""))
    except ValueError:
        raise Bad(f"not a number: {text}")


def change(args):
    m = re.fullmatch(r"(\S+?)>(\S+)\s+(\S+)(?:\s+(\d))?", args)
    if not m:
        raise Bad(f"d takes 'before>after unit': {args}")
    a, b, unit = value(m.group(1)), value(m.group(2)), m.group(3)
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
        diff = b - a
        shown = l10n.num(diff, 0 if float(diff).is_integer() else 1, sign=True) + html.escape(unit)
    g = lambda v: f"{v:.0f}" if float(v).is_integer() else f"{v:.6g}"
    return f'<span class="delta" data-from="{g(a)}" data-to="{g(b)}"{mark(approx(m.group(1), m.group(2)))}>{shown}</span>'


def expand(name, args, items):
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
            n = float(args.replace(",", ""))
        except ValueError:
            raise Bad(f"rule3 takes one sample size: {args}")
        if n <= 0:
            raise Bad("the sample size must be above 0")
        return f'<span data-ref="ci" data-bound="rule3">{l10n.pct(min(100.0, 300 / n), d)}</span>'
    if name == "d":
        return change(args)
    if name == "ref":
        kind, _, text = args.partition(" ")
        if kind not in REFS or not text.strip():
            raise Bad(f"ref takes 'kind text' and the kind is one of {', '.join(sorted(REFS))}: {args}")
        return f'<span data-ref="{kind}">{text.strip()}</span>'
    if name == "src":
        i = args.strip().upper()
        if i not in items:
            raise Bad(f"not an ID in the knowledge files: {args}")
        return f'<a class="cite" href="#src-{i}">{i}</a>'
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
        if any(w in plain_text for w in g["find"]):
            en = f' <span class="en">{html.escape(g["en"])}</span>' if g["en"] and g["en"] != g["term"] else ""
            out.append(f'<dt>{html.escape(g["term"])}</dt><dd>{html.escape(g["def"])}{en}</dd>')
    return "\n    ".join(out) or f'<dt>{l10n.t("fill.glossary_empty_dt")}</dt><dd>{l10n.t("fill.glossary_empty_dd")}</dd>'


VOID = {"br", "img", "meta", "link", "input", "hr", "wbr", "source", "col", "area", "base", "param", "track", "embed"}
NO_TERM_TAGS = {"script", "style", "svg", "code", "pre", "a", "button", "summary", "title", "q", "blockquote", "nav", "figure", "textarea", "select", "option", "head", "dt"}
NO_TERM_CLASS = {"term", "ratio", "delta", "badge", "certainty", "kpi-value", "metric-value", "theme", "conf-bars", "src", "glossary-box"}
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


ALWAYS_SECTIONS = {"verdict", "kpis", "decision", "conditions", "gaps", "sources", "glossary"}  # gap rows are filtered per tr[data-roles]
ALWAYS_WORDS = ("srm", "guardrail")  # trust warnings show for every role
BLOCK_CLASSES = {"metric", "trap", "card"}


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
        # The section jumps and role chips become one sticky bar right under the header
        jump = ""
        j = text.find('<nav class="jump"')
        if j >= 0:
            k = text.find("</nav>", j) + len("</nav>")
            jump = text[j:k]
            text = text[:j] + text[k:].lstrip("\n")
        # The display button moves to the right end of the bar so the header stays one line (first screen 810px)
        theme = re.search(r'\s*<button class="theme"[^>]*>.*?</button>', text[:text.find("<main")], re.S)
        if theme:
            text = text[:theme.start()] + text[theme.end():]
        h = text.find("</header>", 0, text.find("<main"))
        if h >= 0:
            h += len("</header>")
            # Top row: role chips and display button; then the status line; bottom row: section jumps. Each row scrolls sideways when full
            bar = ('\n<div class="bar" id="bar">\n<div class="bar-row bar-roles">\n  <div class="scroller">' + role_nav(rows, counts) + '</div>'
                   + ("\n  " + theme.group(0).strip() if theme else "")
                   + '\n</div>\n<p class="role-status" id="role-status" aria-live="polite"></p>\n'
                   + ('<div class="bar-row bar-jump">\n  <div class="scroller">' + jump + '</div>\n</div>\n' if jump else "")
                   + '</div>\n')
            text = text[:h] + bar + text[h:]
    return text, len(adds), missed

def fold_glossary(text):
    """Folds the glossary list into a details box ("N terms"). The template opens it for print."""
    def one(m):
        n = m.group(2).count("<dt>")
        return f'<details class="glossary-box"><summary>{html.escape(l10n.t("fill.glossary_box", n=n))}</summary>{m.group(1)}{m.group(2)}{m.group(3)}</details>'
    return re.sub(r'(?<!<summary>)(<dl class="glossary">)(.*?)(</dl>)(?!</details>)', one, text, count=1, flags=re.S)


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


def skeleton():
    """The template body with fixed labels in the report language."""
    sk = l10n.load()["sk"]
    body = shell()[1].strip("\n")
    return re.sub("\u27ea(\\w+)\u27eb", lambda m: sk.get(m.group(1), m.group(0)), body)


GLUE = re.compile(r"([)%])((?:</(?:span|a|b|strong|em)>)*)(?=[가-힣])")
CODE = re.compile(r"<(script|style)\b.*?</\1>", re.S)


def glue(text):
    """Korean only: puts U+2060 (word joiner) between a closing parenthesis or % and the particle after it, so the particle does not wrap alone. Skips script and style."""
    if not l10n.load()["check"].get("particle_glue"):
        return text
    out, last = [], 0
    for m in CODE.finditer(text):
        out.append(GLUE.sub(lambda g: g.group(1) + g.group(2) + "\u2060", text[last:m.start()]))
        out.append(m.group(0))
        last = m.end()
    out.append(GLUE.sub(lambda g: g.group(1) + g.group(2) + "\u2060", text[last:]))
    return "".join(out)


def localize(page):
    """Sets <html lang> and the fixed strings the page script reads."""
    L = l10n.load()
    js = dict(L["js"])
    js.setdefault("colon", " : " if L["code"].startswith("fr") else ": ")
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
    flags = {"--dry", "--skeleton"}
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
        print(skeleton())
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

    def chart_sub(m):
        kind = m.group(1)
        try:
            if kind not in charts.KINDS:
                raise Bad(f"unknown chart kind: {kind}")
            done = charts.render(kind, json.loads(m.group(2)))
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
        found = [(line_of(m.start()), m.group(0)[:50]) for m in re.finditer(r"\{\{[^{}]*\}\}", body) if not MACRO.fullmatch(m.group(0))]
        found += [(line_of(m.start()), m.group(0)[:50]) for m in re.finditer(r"\[\[[^\[\]]*\]\]", body)]
        return sorted(found)

    out = MACRO.sub(macro_sub, raw)
    out = CHART.sub(chart_sub, out)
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
    out = localize(out)
    out = fold_glossary(out)
    out, n_roles, missed = tag_roles(out)
    if n_roles:
        counts["role tags"] = n_roles
    for x in missed:
        print(f"block matched no role: {x}. Add words to the roles table in locales/{l10n.lang()}/strings.json or write data-roles")
    out, n_terms = wrap_terms(out)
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
