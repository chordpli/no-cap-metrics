#!/usr/bin/env python3
"""Decision ledger: remembers past reports across every project that uses this skill. Standard library only.

Every built report is recorded under a project, with its verdict, threshold and review date. Later reports read
what is due, record what really happened, and take the team's A/B success rate from those outcomes.

Usage:
  python3 -I scripts/ledger.py add report.en.html [--review 2026-12-20] [--metric "Sign-up CVR"] [--project acme/shop]
                                     records a built report. --review is the date its threshold should be judged
  python3 -I scripts/ledger.py outcome D20261207-1 --result win [--note "holdout confirmed +1.8 pp"] [--on 2026-12-21]
                                     what really happened: win, loss, flat or unknown. For an A/B test, "win" means a
                                     confirmed real improvement (rerun, holdout or post-launch data), not just "shipped"
  python3 -I scripts/ledger.py due [--all]               decisions past review (or 28 days old without a date), no outcome
  python3 -I scripts/ledger.py ls [--match checkout] [--last 10] [--all]
  python3 -I scripts/ledger.py rate [--match checkout] [--min 10]   the project's A/B success rate, for `stats.py fpr`
  python3 -I scripts/ledger.py projects                  every project: decisions, open outcomes, due, last report, folders
  python3 -I scripts/ledger.py rename reports acme/shop    fixes a project name; its folders follow the new name
  python3 -I scripts/ledger.py import old/decisions.jsonl --project acme/shop   moves a per-folder ledger in

Where it lives: --home <dir>, else $MDR_HOME, else the per-user data folder of the OS. One file per project in projects/.
  Windows  %APPDATA%\\no-cap-metrics
  macOS    ~/Library/Application Support/no-cap-metrics
  Linux    $XDG_DATA_HOME/no-cap-metrics, else ~/.local/share/no-cap-metrics
`projects` prints the folder in use.
Which project: --project (remembered for that folder from then on), else a remembered folder, else the git remote of the report folder (read from .git/config, owner/repo), else the folder
name. For commands without a report, the folder is --from <dir>, else the current folder. `projects` shows the names.
--ledger <file> uses one file instead of the home (the old per-folder layout); the project still tags each entry.
The ledger holds report text. It stays on this computer; keep it out of public repositories.
Run without arguments, it prints this help and exits with code 2 (like the other scripts).
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import sys
from html.parser import HTMLParser

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n  # noqa: E402
from stats import wilson  # noqa: E402

RESULTS = ("win", "loss", "flat", "unknown")
STALE_DAYS = 28
class Bad(Exception):
    pass


class Report(HTMLParser):
    """Collects the text of the fields the ledger keeps."""

    WANT = ("verdict-line", "reco-line", "threshold", "what")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = "en"
        self.title = None
        self.status = None
        self.kind = "metric"
        self.text = {k: [] for k in self.WANT}
        self.terms = []  # (dt text, dd text) of the measurement conditions
        self.stack = []  # (tag, field) per open element
        self.in_title = False
        self.dt = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag == "html" and a.get("lang"):
            self.lang = a["lang"]
        if tag == "title" and self.title is None:
            self.in_title = True
            self.title = ""
        if "verdict" in classes and a.get("data-status") and self.status is None:
            self.status = a["data-status"]
        if tag == "figure" and "diffs" in classes:
            self.kind = "ab"
        elif tag == "figure" and "bars" in classes and self.kind == "metric":
            self.kind = "period"
        field = next((c for c in classes if c in self.WANT), None)
        if field:
            self.text[field].append("")
        elif tag in ("dt", "dd"):
            field = tag
            if tag == "dt":
                self.dt = ""
            else:
                self.terms.append([self.dt or "", ""])
        else:
            field = self.stack[-1][1] if self.stack else None
            # the source link after a field and the threshold's own label are not part of the decision text
            if field in self.WANT and ((tag == "a" and "cite" in classes) or (tag == "b" and field == "threshold" and not self.text[field][-1].strip())):
                field = "skip"
        if tag not in ("br", "img", "meta", "link", "input", "hr", "wbr"):
            self.stack.append((tag, field))

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        while self.stack:
            t, _ = self.stack.pop()
            if t == tag:
                break

    def handle_data(self, data):
        if self.in_title:
            self.title += data
            return
        field = self.stack[-1][1] if self.stack else None
        if field in self.WANT:
            self.text[field][-1] += data
        elif field == "dt" and self.dt is not None:
            self.dt += data
        elif field == "dd" and self.terms:
            self.terms[-1][1] += data


def clean(s):
    return re.sub(r"\s+", " ", (s or "").replace("\u2060", "")).strip()


def day(s, what):
    try:
        return dt.date.fromisoformat(s)
    except (TypeError, ValueError):
        raise Bad(f"{what} must be a date like 2026-12-20 (got {s})")


# Project names

REMOTE = re.compile(r'^\s*\[remote "([^"]+)"\]\s*$')
URL = re.compile(r"^\s*url\s*=\s*(\S+)")


def git_remote(folder):
    """owner/repo of the nearest .git/config above folder, read as a file (no git command). origin wins."""
    for d in [folder, *folder.parents]:
        if (d / ".git").is_file():  # a linked worktree: name it after its folder
            return d.name, d
        cfg = d / ".git" / "config"
        if cfg.is_file():
            urls, cur = {}, None
            for line in cfg.read_text(encoding="utf-8", errors="replace").splitlines():
                m = REMOTE.match(line)
                if m:
                    cur = m.group(1)
                elif line.lstrip().startswith("["):
                    cur = None
                elif cur and URL.match(line):
                    urls.setdefault(cur, URL.match(line).group(1))
            url = urls.get("origin") or next(iter(urls.values()), None)
            if url:
                path = re.sub(r"\.git$", "", re.split(r"[:/]", url.split("@")[-1], maxsplit=1)[-1].strip("/"))
                parts = [x for x in path.split("/") if x]
                if len(parts) >= 2:
                    return "/".join(parts[-2:]), d
            return d.name, d
    return None, None


def folder_map(a):
    f = home(a) / "folders.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def remember_folder(a, folder, project):
    """A name given once with --project sticks to that folder, so later runs there need no flag."""
    if a.ledger:
        return
    m = folder_map(a)
    k = key(folder.resolve())
    if m.get(k) != project:
        m[k] = project
        f = home(a) / "folders.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def project_of(a, folder):
    """(name, root folder, how it was found)."""
    folder = folder.resolve()
    if a.project:
        return a.project.strip(), folder, "given"
    m = folder_map(a) if not a.ledger else {}
    for d in [folder, *folder.parents]:
        if key(d) in m:
            return m[key(d)], d, "remembered"
    name, root = git_remote(folder)
    if name:
        return name, root, "git"
    return folder.name, folder, "folder"


WINDOWS_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def slug(name):
    """A file name that is valid on Windows, macOS and Linux. Names that had to change get a short hash, so
    "acme/shop" and "acme-shop" never share a file. Each entry also keeps its exact project name."""
    name = name.strip()
    if not name:
        raise Bad("the project name is empty. Pass --project <name>")
    # lower case: macOS and Windows treat Foo.jsonl and foo.jsonl as one file
    s = re.sub(r"[^a-z0-9._-]+", "-", name.lower()).strip("-. ")[:60] or "project"
    if s.split(".")[0].upper() in WINDOWS_RESERVED:
        s = "p-" + s
    if s != name:
        s += "-" + hashlib.sha1(name.encode("utf-8")).hexdigest()[:6]
    return s


def key(folder):
    """Folder key for folders.json: case-insensitive on Windows, as the file system is."""
    return os.path.normcase(str(folder))


# Storage

APP = "no-cap-metrics"


def default_home():
    """The per-user data folder each OS expects."""
    if sys.platform == "win32":
        base = os.environ.get("APPDATA") or str(pathlib.Path.home() / "AppData" / "Roaming")
        return pathlib.Path(base) / APP
    if sys.platform == "darwin":
        return pathlib.Path.home() / "Library" / "Application Support" / APP
    return pathlib.Path(os.environ.get("XDG_DATA_HOME") or pathlib.Path.home() / ".local" / "share") / APP


def home(a):
    return pathlib.Path(a.home or os.environ.get("MDR_HOME") or default_home()).expanduser()


def files(a, project=None):
    """Ledger files to read: the one --ledger file, one project, or all projects."""
    if a.ledger:
        return [pathlib.Path(a.ledger)]
    d = home(a) / "projects"
    if project:
        return [d / f"{slug(project)}.jsonl"]
    return sorted(d.glob("*.jsonl")) if d.is_dir() else []


def target(a, project):
    return pathlib.Path(a.ledger) if a.ledger else home(a) / "projects" / f"{slug(project)}.jsonl"


def read(paths, project=None):
    entries, outcomes = [], {}
    for path in paths:
        if not path.exists():
            continue
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                raise Bad(f"{path}: line {i} is not JSON. Fix or remove that line; the ledger is append-only")
            row["_file"] = str(path)
            if row.get("type") == "outcome":
                outcomes[row["id"]] = row
            elif project is None or row.get("project") == project:
                entries.append(row)
    return entries, outcomes


def append(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    row = {k: v for k, v in row.items() if not k.startswith("_")}
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def new_id(a):
    """Unique across every project, so `outcome` needs only the id."""
    stamp = dt.date.today().strftime("%Y%m%d")
    taken = {e["id"] for e in read(files(a))[0]} | ({e["id"] for e in read([pathlib.Path(a.ledger)])[0]} if a.ledger else set())
    n = 1
    while f"D{stamp}-{n}" in taken:
        n += 1
    return f"D{stamp}-{n}"


def scope(a):
    """(project, files) for commands that read: --all means every project."""
    if getattr(a, "all", False):
        return None, files(a)
    name, _, _ = project_of(a, pathlib.Path(a.__dict__.get("from") or "."))
    return name, files(a, name)


# Commands

def cmd_add(a):
    src = pathlib.Path(a.report)
    if not src.is_file():
        raise Bad(f"no such report: {src}")
    p = Report()
    p.feed(src.read_text(encoding="utf-8"))
    if not p.status or not p.text["verdict-line"]:
        raise Bad(f"{src} has no verdict (.verdict with data-status and .verdict-line). Build it with fill.py first")
    project, root, how = project_of(a, src.parent)
    path = target(a, project)
    entries, _ = read([path])
    if any(e["report"] == str(src.resolve()) for e in entries):
        print(f"already recorded: {src.resolve()}. Use outcome to add what happened")
        return 0
    labels = l10n.load(p.lang)["sk"]
    decision = next((clean(v) for k, v in p.terms if clean(k) == labels.get("c_decision")), "")
    m = re.match(r"(\d{4}-\d{2}-\d{2})", src.name)
    row = {
        "id": new_id(a), "project": project, "root": str(root) if root else None,
        "added": dt.date.today().isoformat(), "report_date": m.group(1) if m else None,
        "report": str(src.resolve()), "lang": p.lang, "kind": p.kind, "title": clean(p.title),
        "metric": a.metric, "status": p.status, "verdict": clean(p.text["verdict-line"][0]),
        "recommendation": clean((p.text["reco-line"] or [""])[0]), "decision": decision,
        "threshold": clean((p.text["threshold"] or [""])[0]), "actions": [clean(x) for x in p.text["what"] if clean(x)],
        "review": day(a.review, "--review").isoformat() if a.review else None,
    }
    append(path, row)
    if how == "given":
        remember_folder(a, src.parent, project)
    print(f"recorded {row['id']}  {row['status']}  {row['kind']}  {row['title']}")
    found = {"given": "given", "remembered": "remembered for this folder", "git": "from the git remote", "folder": "from the folder name"}[how]
    print(f"project  {project}  ({found})")
    if how == "folder":
        print(f"  No git remote and no name given. If the name is wrong: ledger.py rename {project} <name>")
    print(f"ledger   {path.resolve()}")
    if not row["review"]:
        print(f"  No --review date. `due` lists it after {STALE_DAYS} days. Add the threshold's date next time.")
    return 0


def cmd_outcome(a):
    paths = files(a)
    entries, _ = read(paths)
    hit = next((e for e in entries if e["id"] == a.id), None)
    if hit is None:
        raise Bad(f"no decision {a.id} in {home(a) if not a.ledger else a.ledger}. `ls --all` shows the ids")
    row = {"type": "outcome", "id": a.id, "project": hit.get("project"), "result": a.result, "note": a.note,
           "on": day(a.on, "--on").isoformat() if a.on else dt.date.today().isoformat()}
    append(pathlib.Path(hit["_file"]), row)
    print(f"outcome  {a.id}  {a.result}  ({hit.get('project')})" + (f"  {a.note}" if a.note else ""))
    return 0


def matches(e, q):
    if not q:
        return True
    hay = " ".join(str(e.get(k) or "") for k in ("title", "metric", "decision", "verdict", "recommendation")).lower()
    return all(w in hay for w in q.lower().split())


def show(e, o, with_project):
    head = f"{e['id']}  {e.get('report_date') or e['added']}  {e['status']:<4}  {e['kind']:<6}  "
    print(head + (f"[{e.get('project')}]  " if with_project else "") + e["title"])
    if e.get("decision"):
        print(f"  decision   {e['decision']}")
    print(f"  verdict    {e['verdict']}")
    if e.get("threshold"):
        print(f"  threshold  {e['threshold']}" + (f"  (review {e['review']})" if e.get("review") else ""))
    print(f"  outcome    {o['result']} on {o['on']}" + (f"  {o['note']}" if o.get("note") else "") if o else "  outcome    not recorded")
    print(f"  report     {e['report']}")


def where(project):
    return f"project {project}" if project else "all projects"


def cmd_ls(a):
    project, paths = scope(a)
    entries, outcomes = read(paths, project)
    hits = [e for e in entries if matches(e, a.match)]
    hits.sort(key=lambda e: (e.get("report_date") or e["added"], e["id"]), reverse=True)
    if not hits:
        print(f"no past decisions{' matching ' + repr(a.match) if a.match else ''} in {where(project)}")
        return 0
    for e in hits[: a.last]:
        show(e, outcomes.get(e["id"]), project is None)
    return 0


def is_due(e, outcomes, today):
    if e["id"] in outcomes:
        return False
    if e.get("review"):
        return dt.date.fromisoformat(e["review"]) <= today
    return (today - dt.date.fromisoformat(e["added"])).days > STALE_DAYS


def cmd_due(a):
    project, paths = scope(a)
    entries, outcomes = read(paths, project)
    today = day(a.today, "--today") if a.today else dt.date.today()
    due = [e for e in entries if is_due(e, outcomes, today)]
    if not due:
        print(f"nothing due on {today.isoformat()} in {where(project)}")
    else:
        print(f"{len(due)} decision(s) past review with no outcome on {today.isoformat()} in {where(project)}. Check each threshold, then run `outcome`:")
        for e in due:
            show(e, None, project is None)
    if project is not None and not a.ledger:
        others, outs = read(files(a))
        rest = sum(1 for e in others if e.get("project") != project and is_due(e, outs, today))
        if rest:
            print(f"  {rest} more due in other projects. `due --all` lists them.")
    return 0


def cmd_rate(a):
    if a.min < 1:
        raise Bad(f"--min must be 1 or more (got {a.min})")
    project, paths = scope(a)
    entries, outcomes = read(paths, project)
    ab = [e for e in entries if e["kind"] == "ab" and matches(e, a.match)]
    judged = [outcomes[e["id"]]["result"] for e in ab if e["id"] in outcomes and outcomes[e["id"]]["result"] != "unknown"]
    k, n = judged.count("win"), len(judged)
    print(f"{where(project)}: A/B decisions {len(ab)}, with a known outcome {n}, wins {k}")
    if n < a.min:
        print(f"  Too few to use (fewer than {a.min}). Run `stats.py fpr` without --success-rate and mark the rate assumed.")
        print("  Success rates differ by product, so do not borrow another project's rate.")
        return 0
    lo, hi = wilson(k, n)
    if k in (0, n):
        print(f"success rate {100 * k / n:.0f}%  ({k}/{n})  95% CI {100 * lo:.1f}% ~ {100 * hi:.1f}%")
        print("  A rate of 0% or 100% cannot feed `fpr`. Use the published range (`stats.py fpr`) and mark it assumed.")
        return 0
    print(f"success rate {100 * k / n:.1f}%  ({k}/{n})  95% CI {100 * lo:.1f}% ~ {100 * hi:.1f}%")
    print(f"  Use: python3 -I scripts/stats.py fpr --success-rate {k / n:.3f}")
    print(f"  The interval is wide at small n. Also run it with the lower bound ({lo:.3f}) to see the worst case.")
    print(f"  Cite it as the team's own rate ({k} of {n} past A/B decisions in {where(project)}), not as an assumption.")
    return 0


def cmd_projects(a):
    entries, outcomes = read(files(a))
    today = day(a.today, "--today") if a.today else dt.date.today()
    if not entries:
        print(f"no projects yet in {home(a) if not a.ledger else a.ledger}")
        return 0
    by = {}
    for e in entries:
        by.setdefault(e.get("project") or "(none)", []).append(e)
    print(f"{len(by)} project(s) in {home(a) if not a.ledger else a.ledger}")
    for name in sorted(by):
        es = by[name]
        open_ = sum(1 for e in es if e["id"] not in outcomes)
        due = sum(1 for e in es if is_due(e, outcomes, today))
        ab = [e for e in es if e["kind"] == "ab" and e["id"] in outcomes and outcomes[e["id"]]["result"] != "unknown"]
        last = max(e.get("report_date") or e["added"] for e in es)
        roots = sorted({e["root"] for e in es if e.get("root")})
        print(f"{name}")
        print(f"  decisions {len(es)}, without outcome {open_}, due {due}, A/B with outcome {len(ab)}, last report {last}")
        for r in roots[:3]:
            print(f"  folder    {r}")
    return 0


def cmd_import(a):
    src = pathlib.Path(a.file)
    if not src.is_file():
        raise Bad(f"no such ledger: {src}")
    a.project = (a.project or "").strip()
    if not a.project:
        raise Bad("import needs --project, the name the old entries belong to")
    old, outs = read([src])
    path = target(a, a.project)
    have, _ = read([path])
    seen = {e["report"] for e in have}
    taken = {e["id"] for e in read(files(a))[0]}
    moved = 0
    renumbered = []
    for e in old:
        if e["report"] in seen:
            continue
        e["project"] = a.project
        old_id = e["id"]
        if old_id in taken:  # ids from another ledger can collide; keep the date, take the next free number
            stem = old_id.rsplit("-", 1)[0]
            n = 1
            while f"{stem}-{n}" in taken:
                n += 1
            e["id"] = f"{stem}-{n}"
            renumbered.append(f"{old_id} is now {e['id']}")
        taken.add(e["id"])
        seen.add(e["report"])  # the old file itself may list a report twice
        append(path, e)
        if old_id in outs:
            append(path, {**outs[old_id], "id": e["id"], "project": a.project})
        moved += 1
    print(f"imported {moved} decision(s) into {a.project} ({path.resolve()}). The old file was not changed.")
    for line in renumbered:
        print(f"  {line}")
    return 0


def cmd_rename(a):
    if a.ledger:
        raise Bad("rename works on the home ledger, not on a --ledger file")
    old, new = a.old.strip(), a.new.strip()
    if not new:
        raise Bad("the new name is empty")
    if old == new:
        print(f"{old} already has that name. Nothing changed")
        return 0
    src, dst = target(a, old), target(a, new)
    if not src.is_file():
        raise Bad(f"no project {old}. `projects` shows the names")
    rows = [json.loads(x) for x in src.read_text(encoding="utf-8").splitlines() if x.strip()]
    for r in rows:
        r["project"] = new
    same = dst.exists() and os.path.samefile(src, dst)
    kept = [] if same or not dst.exists() else dst.read_text(encoding="utf-8").splitlines()
    # write the merged file aside, then swap it in, so a crash or a shared file never loses the ledger
    tmp = dst.with_name(dst.name + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        for line in kept:
            if line.strip():
                f.write(line + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, dst)
    if not same and src.exists():
        src.unlink()
    m = folder_map(a)
    roots = {key(r["root"]) for r in rows if r.get("root")}
    for k in [k for k, v in m.items() if v == old] + sorted(roots):
        m[k] = new
    f = home(a) / "folders.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"renamed {old} to {new}: {sum(1 for r in rows if r.get('type') != 'outcome')} decision(s) moved to {dst.resolve()}")
    return 0


def main(argv):
    for stream in (sys.stdout, sys.stderr):  # Windows consoles default to a legacy code page
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if not argv:
        print(__doc__)
        return 2
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--home"); common.add_argument("--ledger"); common.add_argument("--project")
    reading = argparse.ArgumentParser(add_help=False)
    reading.add_argument("--from", dest="from"); reading.add_argument("--all", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("add", parents=[common]); s.add_argument("report"); s.add_argument("--review"); s.add_argument("--metric")
    s.set_defaults(fn=cmd_add)
    s = sub.add_parser("outcome", parents=[common]); s.add_argument("id"); s.add_argument("--result", required=True, choices=RESULTS)
    s.add_argument("--note"); s.add_argument("--on"); s.set_defaults(fn=cmd_outcome)
    s = sub.add_parser("ls", parents=[common, reading]); s.add_argument("--match"); s.add_argument("--last", type=int, default=10)
    s.set_defaults(fn=cmd_ls)
    s = sub.add_parser("due", parents=[common, reading]); s.add_argument("--today"); s.set_defaults(fn=cmd_due)
    s = sub.add_parser("rate", parents=[common, reading]); s.add_argument("--match"); s.add_argument("--min", type=int, default=10)
    s.set_defaults(fn=cmd_rate)
    s = sub.add_parser("projects", parents=[common]); s.add_argument("--today"); s.set_defaults(fn=cmd_projects)
    s = sub.add_parser("rename", parents=[common]); s.add_argument("old"); s.add_argument("new"); s.set_defaults(fn=cmd_rename)
    s = sub.add_parser("import", parents=[common]); s.add_argument("file"); s.set_defaults(fn=cmd_import)
    a = ap.parse_args(argv)
    if not a.cmd:
        print(__doc__)
        return 2
    try:
        return a.fn(a)
    except Bad as e:
        print(e)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
