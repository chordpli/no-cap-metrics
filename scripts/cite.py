#!/usr/bin/env python3
"""Finds items in the knowledge files (references/knowledge/*.md) and makes rows for the sources table of a report.
Also reads references/knowledge-local/*.md if it exists: a local-only folder for sources you cannot publish (books,
internal documents). Its items join the public ones; an ID present in both adds its local sources to the public item.

The knowledge files run to about 2,900 lines together, so do not read them whole. Search by word and open only the items you need.
Do not copy source IDs by hand. Paste the lines this script prints.

Usage:
  python3 -I scripts/cite.py find retention cohort     IDs and titles of items containing the words (regular expressions)
  python3 -I scripts/cite.py list [file name]          all groups and item titles
  python3 -I scripts/cite.py brief D14 X03             title and the one-line principle
  python3 -I scripts/cite.py show D14 X03              full item
  python3 -I scripts/cite.py html D14 X03              <tr> rows for the sources table of a report (#sources tbody)
  python3 -I scripts/cite.py missing                   concepts with no original source found

Source line: - Source: <author or body>, <title> (<year>), [p.<page>, ]<URL> (accessed YYYY-MM-DD) <!-- check: phrase1 | phrase2 -->
The Korean knowledge files use the same fields with Korean names (- 원칙:, - 보고서에서:, - 출처:, 접근, 확인:); both are read.
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "references" / "knowledge"
# Optional, never published: principles whose sources cannot be shared (books, internal documents)
LOCAL = ROOT.parent / "knowledge-local"
HEAD = re.compile(r"^### ([A-Z]\d{2})\.\s*(.+?)\s*$")
PAGE = re.compile(r"\bp\.([\d\-]+)")
URL = re.compile(r"https?://[^\s)\]]+")
# field names of the knowledge files: Korean (current files) and English
RULE = ("- 원칙:", "- Principle:")
USE = ("- 보고서에서:", "- In the report:")
SOURCE = ("- 출처:", "- Source:")
NO_SOURCE = ("원문 출처 없음", "no original source")


def field(s, names):
    """The text after a field name, or None."""
    for n in names:
        if s.lower().startswith(n.lower()):
            return s[len(n):].strip()
    return None


def source(s):
    """Takes the text after the source field, drops the check phrase comment and returns bibliography, page and URL."""
    s = re.sub(r"<!--.*?-->", "", s).strip()
    page, url = PAGE.search(s), URL.search(s)
    bib = s.rstrip(",").strip()
    return {"bib": bib, "page": page.group(1) if page else "", "url": url.group(0) if url else ""}


def load():
    items, missing = {}, []
    for path in sorted(ROOT.glob("*.md")) + sorted(LOCAL.glob("*.md")):
        local = path.parent == LOCAL
        group, cur, in_missing = "", None, False
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                group, cur = line[3:].strip(), None
                in_missing = any(w.lower() in line.lower() for w in NO_SOURCE)
                continue
            if in_missing:
                if line.startswith("- "):
                    missing.append((path.name, line[2:].strip()))
                continue
            m = HEAD.match(line)
            if m and local and m.group(1) in items:
                # same ID as a public item: add the local sources to it and keep the public wording
                cur = items[m.group(1)]
                cur["lines"].append(f"  [local {path.name}] {line}")
                continue
            if m:
                name, _, gist = m.group(2).partition(": ")
                cur = {"id": m.group(1), "name": name.strip(), "gist": gist.strip(), "file": path.name,
                       "group": group, "lines": [line], "sources": [], "rule": "", "use": ""}
                items[cur["id"]] = cur
                continue
            if cur is None:
                continue
            if line.strip():
                cur["lines"].append(line)
            s = line.strip()
            if field(s, RULE) is not None:
                cur["rule"] = cur["rule"] or field(s, RULE)
            elif field(s, USE) is not None:
                cur["use"] = cur["use"] or field(s, USE)
            elif field(s, SOURCE) is not None:
                src = source(field(s, SOURCE))
                if src["bib"]:
                    cur["sources"].append(src)
    return items, missing


def bib_html(s):
    text = html.escape(s["bib"])
    if s["page"]:
        text = text.replace(f"p.{s['page']}", f'<span class="nw">p.{s["page"]}</span>')
    if s["url"]:
        u = html.escape(s["url"])
        text = text.replace(u, f'<span class="url">{u}</span>')
    return text


def row_html(it):
    """One row of the sources table. Shows the first two sources and only the count of the rest."""
    where = [bib_html(s) for s in it["sources"][:2]]
    more = len(it["sources"]) - 2
    tail = f" (+{more})" if more > 0 else ""
    return (f'<tr id="src-{it["id"]}"><th scope="row">{it["id"]}</th><td>{html.escape(it["name"])}</td>'
            f'<td>{"; ".join(where)}{tail}</td></tr>')


def pick(items, ids):
    out = []
    for i in ids:
        it = items.get(i.upper())
        if it is None:
            print(f"no such item: {i}", file=sys.stderr)
            continue
        out.append(it)
    return out


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    cmd, args = argv[0], argv[1:]
    items, missing = load()
    if cmd == "find":
        pats = [re.compile(a, re.I) for a in args]
        score = {i: sum(1 for p in pats if p.search(" ".join(it["lines"][:3]))) for i, it in items.items()}
        hits = [items[i] for i, n in score.items() if n == len(pats)]
        if not hits and len(pats) > 1 and max(score.values()):
            best = max(score.values())
            hits = [items[i] for i, n in score.items() if n == best][:15]
            print(f"no item has all {len(pats)} words. Items with {best} of them:")
        for it in hits:
            print(f"{it['id']}  {it['name']}: {it['gist']}  [{it['file']}]")
        print(f"\n{len(hits)} items. Open them with brief or show.")
        return 0
    if cmd == "list":
        last = None
        for it in items.values():
            if args and it["file"] not in args and it["file"][:-3] not in args:
                continue
            key = (it["file"], it["group"])
            if key != last:
                print(f"\n[{it['file']}] {it['group']}")
                last = key
            print(f"  {it['id']}  {it['name']}: {it['gist']}")
        return 0
    if cmd == "missing":
        for f, line in missing:
            print(f"[{f}] {line}")
        return 0
    chosen = pick(items, args)
    if cmd == "brief":
        for it in chosen:
            print(f"{it['id']}  {it['name']}: {it['gist']}\n    principle: {it['rule']}\n    in the report: {it['use']}")
    elif cmd == "show":
        for it in chosen:
            print("\n".join(it["lines"]) + "\n")
    elif cmd == "html":
        for it in chosen:
            print(row_html(it))
    else:
        print(__doc__)
        return 2
    return 0 if len(chosen) == len(args) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
