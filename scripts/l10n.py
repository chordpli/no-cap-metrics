#!/usr/bin/env python3
"""Report language support shared by fill.py, charts.py, periods.py and check. Standard library only.

A report has one language, set by <html lang>. Each language has a folder under locales/:
  locales/<code>/strings.json   fixed text of the template, charts and checks, number format, text rules
  locales/<code>/glossary.md    glossary table in that language (same columns as references/glossary.md)
Missing keys fall back to English (locales/en).

Numbers are shown in the language's format (decimal mark, digit grouping, percent sign spacing,
percentage-point and multiple units, range dash). canon() turns a shown string back into one plain
form (1,234.5 / 12.3% / +1.2%p / 1.32x / 3~5) so the checks read every language the same way.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCALES = os.path.join(ROOT, "locales")
DEFAULT = "en"
_cache = {}
_current = [DEFAULT]


def available():
    return sorted(d for d in os.listdir(LOCALES) if os.path.isfile(os.path.join(LOCALES, d, "strings.json")))


def norm_lang(code):
    """BCP 47 form: 'pt_br' -> 'pt-BR', 'FR' -> 'fr'. Unknown languages fall back to English strings but keep their code for <html lang>."""
    parts = (code or DEFAULT).strip().replace("_", "-").split("-")
    base = parts[0].lower() or DEFAULT
    return base + ("-" + parts[1].upper() if len(parts) > 1 and len(parts[1]) == 2 else "")


def chain(code):
    """Folders to merge, general first: en, then pt, then pt-BR."""
    base = code.split("-")[0]
    out = [DEFAULT]
    for c in (base, code):
        if c not in out:
            out.append(c)
    return out


def load(code=None):
    code = norm_lang(code or _current[0])
    if code in _cache:
        return _cache[code]
    data = {}
    for c in chain(code):
        p = os.path.join(LOCALES, c, "strings.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                for k, v in json.load(f).items():
                    if isinstance(v, dict) and isinstance(data.get(k), dict):
                        data[k] = {**data[k], **v}
                    else:
                        data[k] = v
    data["code"] = code
    _cache[code] = data
    return data


def use(code):
    """Set the language for the rest of this run."""
    _current[0] = norm_lang(code)
    return load()


def lang():
    return _current[0]


def t(key, **kw):
    """Fixed text by dotted key ('charts.table_view'). {name} slots are filled from kw."""
    node = load()
    for part in key.split("."):
        node = node.get(part) if isinstance(node, dict) else None
        if node is None:
            break
    if node is None:
        node = load(DEFAULT)
        for part in key.split("."):
            node = node.get(part, key) if isinstance(node, dict) else key
    s = node if isinstance(node, str) else key
    return s.format(**kw) if kw else s


def glossary_path(code=None):
    for c in reversed(chain(norm_lang(code or _current[0]))):
        p = os.path.join(LOCALES, c, "glossary.md")
        if os.path.exists(p):
            return p
    return os.path.join(LOCALES, DEFAULT, "glossary.md")


def glossary_rows(code=None):
    """Rows of the glossary table of the language: dicts with term (the preferred term), en, def, find, avoid, refs.
    A header row is the row right above the |---| separator, whatever its words."""
    lines = open(glossary_path(code), encoding="utf-8").read().splitlines()
    sep = lambda s: s.startswith("|") and set(s.replace("|", "").strip()) <= set("-: ")
    rows = []
    for i, line in enumerate(lines):
        if not line.startswith("|") or sep(line) or (i + 1 < len(lines) and sep(lines[i + 1])):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or not cells[0]:
            continue
        rows.append({"term": cells[0], "en": cells[1], "def": cells[2],
                     "find": [w.strip() for w in cells[3].split(",") if w.strip()] or [cells[0]],
                     "avoid": [w.strip() for w in cells[4].split(",") if w.strip()],
                     "refs": cells[5]})
    return rows


# number format -------------------------------------------------------------

def _fmt():
    return load()["number"]


def num(v, d=0, sign=False, group=True):
    """v with d decimals in the report language. sign=True puts + on positive values. Negative uses U+2212 when the language asks."""
    f = _fmt()
    s = f"{abs(v):,.{d}f}" if group else f"{abs(v):.{d}f}"
    s = s.replace(",", "\x00").replace(".", f["decimal"]).replace("\x00", f["group"] if group else "")
    if v < 0 and float(f"{abs(v):.{d}f}") != 0:
        s = f["minus"] + s
    elif sign:
        s = "+" + s
    return s


def smart(v):
    """Counts: no decimals for whole numbers, up to two otherwise."""
    if float(v).is_integer():
        return num(v, 0)
    s = num(v, 2)
    dec = _fmt()["decimal"]
    return s.rstrip("0").rstrip(dec) if dec in s else s


def pct(v, d=1, sign=False):
    """v is already in percent (13.6 -> '13.6%')."""
    return num(v, d, sign) + _fmt()["pct"]


def pp(v, d=1, sign=True):
    return num(v, d, sign) + _fmt()["pp"]


def times(v, d=2):
    return num(v, d) + _fmt()["times"]


def span(lo, hi, unit="", d=1, sign=False):
    """A range like 12.0~15.4% (ko) or 12.0–15.4% (en)."""
    f = _fmt()
    end = {"%": f["pct"], "%p": f["pp"]}.get(unit, unit)
    # a dash next to a minus sign reads badly, so signed ranges use a word ("−8.8 to −5.9")
    sep = f.get("range_signed", f["range"]) if (sign or lo < 0 or hi < 0) else f["range"]
    return f'{num(lo, d, sign)}{sep}{num(hi, d, sign)}{end}'


def ci_label():
    return _fmt()["ci"]


def money(v, unit):
    """Money in the language's short form. unit is the currency code in the spec ('KRW', or '원' in older specs)."""
    f = _fmt()
    cur = "KRW" if unit in ("원", "KRW") else unit
    rules = f.get("money", {}).get(cur) or f.get("money", {}).get("*")
    if not rules:
        return f"{num(v, 0)} {cur}"
    for step in rules:
        if abs(v) >= step["min"]:
            return step["fmt"].format(n=num(v / step["div"], step.get("d", 0)))
    return rules[-1]["fmt"].format(n=num(v, 0))


def month_day(d):
    return load()["dates"]["md"].format(m=d.month, d=d.day, mm=f"{d.month:02d}", dd=f"{d.day:02d}")


# reading shown numbers back -----------------------------------------------

def canon(text, code=None):
    """Turn numbers shown in a language into the plain form the checks read.
    1 234,5 (fr) or 1.234,5 (de) -> 1,234.5; '12,3 %' -> '12.3%'; '+1,2 pp' -> '+1.2%p'; '1,32×' -> '1.32x'; '3–5' -> '3~5'."""
    L = load(code) if code else load()
    f = L["number"]
    s = text.replace("−", "-")
    nb = "   "
    if f["group"] in (".",) and f["decimal"] == ",":
        s = re.sub(r"(?<=\d)\.(?=\d{3}(?!\d))", "", s)
        s = re.sub(r"(?<=\d),(?=\d)", ".", s)
    elif f["decimal"] == ",":
        s = re.sub(rf"(?<=\d)[{nb} ](?=\d{{3}}(?!\d))", "", s)
        s = re.sub(r"(?<=\d),(?=\d)", ".", s)
    pp_unit = f["pp"].strip()
    if pp_unit and pp_unit != "%p":
        s = re.sub(rf"(?<=\d)[{nb} ]?{re.escape(pp_unit)}", "%p", s)
    tm = f["times"].strip()
    if tm and tm != "x":
        s = re.sub(rf"(?<=\d)[{nb} ]?{re.escape(tm)}", "x", s)
    s = re.sub(rf"(?<=\d)[{nb} ]%", "%", s)
    rng = f["range"].strip()
    if rng and rng != "~":
        s = re.sub(rf"(?<=[\d%p])\s?{re.escape(rng)}\s?(?=[+\-]?\d)", "~", s)
    word = f.get("range_signed", "").strip()
    if word and word != "~":
        s = re.sub(rf"(?<=[\d%p])\s{re.escape(word)}\s(?=[+\-]?\d)", "~", s)
    return s


def script_of(text):
    """Rough language guess from the letters used, for bodies without a declared language."""
    if re.search(r"[가-힣]", text):
        return "ko"
    if re.search(r"[぀-ヿ]", text):
        return "ja"
    if re.search(r"[一-鿿]", text):
        return "zh"
    return DEFAULT
