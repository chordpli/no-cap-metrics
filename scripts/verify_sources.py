#!/usr/bin/env python3
"""Checks the source format of the knowledge files. Reads files only and never goes online.

Usage:
  python3 -I scripts/verify_sources.py [path...]   default: all of references/knowledge in this skill

Item format (under a ### title):
  - Principle: ...
  - In the report: ...
  - Source: <author or body>, <title> (<year>), [p.<page>, ]<URL> (accessed YYYY-MM-DD) <!-- check: phrase1 | phrase2 -->
  - Quote: "direct quote of at most 15 words (30 characters for Korean)" (optional)
The Korean knowledge files use the same fields with Korean names (- 원칙:, - 보고서에서:, - 출처:, - 원문:, 접근, 확인:); both are read.

Sources are papers (DOI, arXiv, free full text), official documents and standards, and free public writing only. No books.
Checks: a bibliography exists. There is a URL (https://...), and a DOI address has the form https://doi.org/10.xxxx/... An access date exists.
There are 2 or more check phrases. No book marks (double corner brackets, ISBN) and no local tags. Quotes are at most 15 words (30 characters for Korean).
A check phrase is a short phrase found in the body text when the URL is opened. This script does not open URLs, so open them yourself when a source changes.
"""
import pathlib
import re
import sys

URL = re.compile(r"https?://[^\s)<>]+")
DOI_URL = re.compile(r"^https?://(dx\.)?doi\.org/")
DOI_OK = re.compile(r"^https?://(dx\.)?doi\.org/10\.\d{4,9}/\S+$")
ACCESSED = re.compile(r"(?:접근|accessed)\s*\d{4}-\d{2}-\d{2}", re.I)
ANCHOR = re.compile(r"<!--\s*(?:확인|check):\s*(.*?)\s*-->", re.I)
QUOTE = re.compile(r"^- (?:원문|Quote):\s*[\"“](.*?)[\"”]\s*$", re.I)
BOOKISH = re.compile("[\u300e\u300f]|I" + "SBN|\\[lo" + "cal:")
MAX_QUOTE_WORDS = 15
MAX_QUOTE_CHARS = 30
# field names of the knowledge files: Korean (current files) and English
FIELDS = {"principle": ("- 원칙:", "- Principle:"), "in the report": ("- 보고서에서:", "- In the report:"),
          "source": ("- 출처:", "- Source:"), "quote": ("- 원문:", "- Quote:")}
NO_SOURCE = ("원문 출처 없음", "no original source")


def field(s):
    """(field key, text after the name) for a field line, or (None, None)."""
    for key, names in FIELDS.items():
        for n in names:
            if s.lower().startswith(n.lower()):
                return key, s[len(n):]
    return None, None


def too_long(q):
    """Too long: over 15 words in English, or over 30 characters without spaces for a quote containing Hangul."""
    if re.search(r"[가-힣]", q):
        n = len(re.sub(r"\s+", "", q))
        return (n, "characters") if n > MAX_QUOTE_CHARS else None
    n = len(q.split())
    return (n, "words") if n > MAX_QUOTE_WORDS else None


def parse(path: pathlib.Path):
    items, cur, skip = [], None, False
    for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            skip = any(w.lower() in line.lower() for w in NO_SOURCE)
            cur = None
            continue
        if line.startswith("### "):
            cur = None
            if not skip:
                cur = {"title": line[4:].strip(), "line": no, "has": set(), "sources": [], "quotes": []}
                items.append(cur)
            continue
        if cur is None:
            continue
        s = line.strip()
        key, rest = field(s)
        if key in ("principle", "in the report"):
            cur["has"].add(key)
        elif key == "source":
            a = ANCHOR.search(s)
            bib = ANCHOR.sub("", rest).strip()
            u = URL.search(bib)
            cur["sources"].append({
                "line": no,
                "bib": bib,
                "url": u.group(0).rstrip(".,;") if u else None,
                "accessed": bool(ACCESSED.search(bib)),
                "bookish": bool(BOOKISH.search(s)),
                "anchors": [x.strip() for x in a.group(1).split("|") if x.strip()] if a else [],
            })
        elif key == "quote":
            m = QUOTE.match(s)
            cur["quotes"].append({"line": no, "text": m.group(1) if m else None})
    return items


def main(argv):
    if any(a.startswith("-") for a in argv):
        print(__doc__)
        return 2
    targets = []
    for a in argv or [str(pathlib.Path(__file__).resolve().parent.parent / "references" / "knowledge")]:
        p = pathlib.Path(a)
        targets += sorted(p.glob("*.md")) if p.is_dir() else [p]
    fails, total = [], 0
    for path in targets:
        items = parse(path)
        hosts = {}
        for it in items:
            total += 1
            where = f"{path.name}:{it['line']} {it['title'][:40]}"
            for need in ("principle", "in the report"):
                if need not in it["has"]:
                    fails.append(f"{where}: the '{need}' line is missing")
            if not it["sources"]:
                fails.append(f"{where}: no source")
            for s in it["sources"]:
                at = f"{path.name}:{s['line']}"
                if len(s["bib"]) < 8:
                    fails.append(f"{at}: no bibliography (author, title (year), URL)")
                    continue
                if s["bookish"]:
                    fails.append(f"{at}: has a book mark (double corner brackets, book number) or a local tag. Use public sources only")
                if not s["url"]:
                    fails.append(f"{at}: no URL or DOI address (https://doi.org/10....)")
                    continue
                if DOI_URL.match(s["url"]) and not DOI_OK.match(s["url"]):
                    fails.append(f"{at}: not a DOI address form ({s['url'][:60]})")
                if not s["accessed"]:
                    fails.append(f"{at}: a URL source needs an access date '(accessed YYYY-MM-DD)'")
                if len(s["anchors"]) < 2:
                    fails.append(f"{at}: fewer than 2 check phrases")
                host = re.sub(r"^https?://(www\.)?", "", s["url"]).split("/")[0]
                hosts[host] = hosts.get(host, 0) + 1
            for qt in it["quotes"]:
                at = f"{path.name}:{qt['line']}"
                if qt["text"] is None:
                    fails.append(f"{at}: a quote line must be one sentence in quotation marks")
                    continue
                long = too_long(qt["text"])
                if long:
                    fails.append(f"{at}: the quote has {long[0]} {long[1]} (at most {MAX_QUOTE_WORDS} words in English, {MAX_QUOTE_CHARS} characters in Korean)")
        top = ", ".join(f"{h} {n}" for h, n in sorted(hosts.items(), key=lambda x: -x[1])[:5])
        print(f"{path.name}: {len(items)} items, {len(hosts)} source sites ({top})")
    if fails:
        print(f"\n{len(fails)} failures")
        for f in fails:
            print("- " + f)
        return 1
    print(f"\nPass: checked the source format of {total} items")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
