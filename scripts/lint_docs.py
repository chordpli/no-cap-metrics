#!/usr/bin/env python3
"""Checks the skill's own documents for the terms its glossaries tell reports to avoid. Standard library only.

Usage:
  python3 -I scripts/lint_docs.py            README.md, SKILL.md, CHANGELOG.md, references/*.md (English) and docs/readme_ko.md (Korean)
  python3 -I scripts/lint_docs.py <file>...  only these files (the language comes from the file: *_ko.md or .ko. is Korean)

For each file it reports avoid words of the glossary of its language (locales/<code>/glossary.md) used in running text,
and, for Korean files, a space before a particle (holdout 으로). Words inside `code`, quotes, the glossaries
themselves and the per-language term rules (locales/<code>/style.md) are not counted: they name the words on purpose.
Exit code 1 when anything is found.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True  # the skill folder may be shared or read-only
sys.path.insert(0, str(HERE))
import l10n  # noqa: E402

SPACED = re.compile(r"[A-Za-z0-9%)\]`]\s+(?:은|는|을|를|으로|로|와|과|예요|이에요|에서|에게|에는|의|이라|이고)(?=[\s.,!?)\]:;]|$)")
QUOTED = re.compile(r"`[^`]*`|\"[^\"]*\"|“[^”]*”|'[^'\n]*'|「[^」]*」|\([^()]*\bavoid\b[^()]*\)", re.I)


def default_files():
    files = [ROOT / "README.md", ROOT / "SKILL.md", ROOT / "CHANGELOG.md"] + sorted((ROOT / "references").glob("*.md"))
    return [f for f in files if f.name != "glossary.md"] + [ROOT / "docs" / "readme_ko.md"]


def lang_of(path):
    return "ko" if path.name.endswith("_ko.md") or ".ko." in path.name else "en"


def text_lines(path):
    """(line number, text) of running text: no fenced code, no tables, no per-language term rules."""
    skip = False
    fence = False
    for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if line.startswith("## "):
            skip = path.name == "writing.md" and line.startswith("## 13.")
        if skip:
            continue
        yield no, QUOTED.sub(" ", line)


def word_rx(w):
    if re.match(r"[A-Za-z]", w):
        return re.compile(rf"(?<![A-Za-z-]){re.escape(w)}(?![A-Za-z-])", re.I)
    return re.compile(re.escape(w))


def lint(path):
    code = lang_of(path)
    l10n.use(code)
    avoid = [(word_rx(a), a, g["term"]) for g in l10n.glossary_rows() for a in g["avoid"]]
    found = []
    for no, text in text_lines(path):
        for rx, word, term in avoid:
            if rx.search(text):
                found.append(f"{path.relative_to(ROOT)}:{no}: '{word}' -> use '{term}'")
        if code == "ko":
            for m in SPACED.finditer(text):
                found.append(f"{path.relative_to(ROOT)}:{no}: space before a particle '{m.group(0).strip()}'")
    return found


def main(argv):
    if any(a in ("-h", "--help") for a in argv):
        print(__doc__)
        return 0
    files = [pathlib.Path(a).resolve() for a in argv] or default_files()
    found = [x for f in files for x in lint(f)]
    for x in found:
        print(x)
    print(f"{'Fail' if found else 'Pass'}: {len(found)} findings in {len(files)} files")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
