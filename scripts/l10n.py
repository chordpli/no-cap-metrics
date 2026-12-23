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
    return particles(s.format(**kw)) if kw else s


JOSA = {"이(가)": ("이", "가"), "과(와)": ("과", "와"), "(으)로": ("으로", "로"), "이에요(예요)": ("이에요", "예요")}
JOSA_RX = re.compile("|".join(map(re.escape, JOSA)))


def particles(s):
    """Korean particles follow the last sound of the word before them (450명으로, 1,440대로). A text that puts one right after
    a filled-in value holds both forms, as in '{n}(으)로', and this keeps the one that fits."""
    def pick(m):
        coda = _coda(s[:m.start()])
        return JOSA[m.group(0)][0 if coda == "c" or coda == "l" and m.group(0) != "(으)로" else 1]
    return JOSA_RX.sub(pick, s)


def _coda(text):
    """How the last spoken syllable ends: '' (a vowel), 'l' (ㄹ) or 'c' (another consonant). Tags, quotes and a closing parenthesis are not spoken."""
    text = re.sub(r"<[^>]*>|\u2060", "", text).rstrip(" \"'’”」』")
    text = re.sub(r"\s*\([^()]*\)$", "", text)
    last = text[-1:]
    if "가" <= last <= "힣":
        return {0: "", 8: "l"}.get((ord(last) - ord("가")) % 28, "c")
    if last.isdigit():
        return {"0": "c", "1": "l", "3": "c", "6": "c", "7": "l", "8": "l"}.get(last, "")
    if text.endswith("%p"):
        return ""  # 퍼센트포인트
    if last in "LR":  # an acronym is read letter by letter: 엘, 알
        return "l"
    return "l" if last == "l" else "c" if last and last in "MNmn" else ""


def term_rx(w, inflected=False):
    """A glossary word as a pattern. Latin words and numbers need word edges (D1 is not in D16); Korean, Japanese and Chinese do not use spaces.
    inflected also accepts an ending in small letters (cohorts, Kohorten)."""
    latin = "A-Za-zÀ-ÿ0-9"
    head = rf"(?<![{latin}])" if re.match(rf"[{latin}]", w) else ""
    tail = "" if not re.search(rf"[{latin}]$", w) else r"(?![A-ZÀ-Þ0-9])" if inflected and not w[-1].isdigit() else rf"(?![{latin}])"
    return re.compile(head + re.escape(w) + tail)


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
        find = [w.strip() for w in cells[3].split(",") if w.strip()]
        if not find or re.search("[,、]", cells[0]):  # a name with a comma in it cannot be listed in the comma-separated column
            find.append(cells[0])
        rows.append({"term": cells[0], "en": cells[1], "def": cells[2], "find": find,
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
    if float(f"{abs(v):.{d}f}") != 0:  # a change that rounds to zero has no direction to show
        s = f["minus"] + s if v < 0 else "+" + s if sign else s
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


def money(v, unit, d=None):
    """Money in the language's short form. unit is the currency code in the spec ('KRW', or '원' in older specs).
    A currency without a short form shows whole amounts, and cents under 100. d sets its decimals."""
    f = _fmt()
    cur = "KRW" if unit in ("원", "KRW") else unit
    rules = f.get("money", {}).get(cur) or f.get("money", {}).get("*")
    if not rules:
        return f"{num(v, d if d is not None else 0 if abs(v) >= 100 or float(v).is_integer() else 2)} {cur}"
    for step in rules:
        if abs(v) >= step["min"]:
            return step["fmt"].format(n=num(v / step["div"], step.get("d", 0)))
    return rules[-1]["fmt"].format(n=num(v, 0))


def read(text):
    """A number typed in a macro or a formula. The notation is the same in every report language: 1546 or 1,546, and a point before the decimals.
    Raises ValueError with what to type instead, because 1.546 in a German table is a count and 10,5 is not 105."""
    if not re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?", text):
        raise ValueError(f"cannot read the number {text}: type a point before the decimals and commas only between groups of three digits, like 10.5 or 1,546")
    if _fmt()["decimal"] == "," and re.fullmatch(r"[1-9]\d{0,2}(?:\.\d{3})+", text):
        raise ValueError(f"{text} can be read two ways: type {text.replace('.', '')} for the count, or {text}0 for the decimal number")
    return float(text.replace(",", ""))


PERCENT = re.compile(r"%|％|pct\.?|percent(?:age)?|per cent|prozent|pour ?cent|por cento|퍼센트|프로|パーセント", re.I)
POINTS = re.compile(r"%p|pp\.?|ppt|p\. ?p\.?|(?:percentage|percent|per cent|pct\.?|[%％])[ -]?(?:points?|pts?\.?|punkte?n?|포인트|ポイント)|prozentpunkte?n?|points? de pourcentage"
                    r"|pontos? p(?:er|or)centua(?:l|is)|퍼센트 ?포인트|パーセントポイント", re.I)
PERCENT_LIKE = re.compile(r"[%％]|\bpct\b|per ?cent(?:s|ages?)?\b|prozent|pour ?cent\b|por ?cento\b|percentua|퍼센트|パーセント", re.I)  # says percent in a way nobody listed
LOOSE_POINTS = re.compile(r"pts?|points?|punkte?n?|pontos?|포인트|ポイント", re.I)  # loyalty points and NPS points are counts, so these alone settle nothing


def share_unit(unit):
    """'%' or '%p' for a unit that means one of them, in words or signs; 'points' when it could; None for any other unit.
    A unit that speaks of percent in another way is refused, since its number would come out a hundred times too small."""
    kind = "%" if PERCENT.fullmatch(unit) else "%p" if POINTS.fullmatch(unit) else "points" if LOOSE_POINTS.fullmatch(unit) else None
    if kind is None and re.search(r"\bbps?\b|\bbasis[ -]?(?:points?|punkte?n?)\b", unit, re.I):
        raise ValueError(f"write the rates in percent and the unit %p, not {unit}: 250 bps is 2.5%")
    if kind is None and PERCENT_LIKE.search(unit):
        raise ValueError(f"write the unit {unit} as % or %p. The build puts it in the words of the report language")
    return kind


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
