"""Shared helpers for the vault scripts: find notes, parse frontmatter, tell the two trees apart.

Standard library only, Python 3.9+.
"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRIVATE = "private"  # gitignored, one engineer's notes
TEAM = "team"  # in git, the shared notes
# Plain Markdown without frontmatter: agent entry files and the two trees' READMEs.
EXEMPT = {"README.md", "AGENTS.md", "CLAUDE.md", f"{TEAM}/README.md", f"{PRIVATE}/README.md"}
# Built by build_index.py, gitignored, local to each engineer.
GENERATED = {"home.md", "repos.md"}

LINK = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")
LIST_ITEM = re.compile(r"[\w.-]+")


def parse(text):
    """Return (frontmatter dict of raw strings, body) or (None, text)."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    meta = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            meta[m.group(1)] = m.group(2).strip()
    return meta, text[end + 5:]


def links(value):
    return [t.strip() for t in LINK.findall(value or "")]


def items(value):
    """Items of an inline YAML list of bare words: `[a, b]` -> ['a', 'b']."""
    return LIST_ITEM.findall((value or "").strip("[]"))


def title(body):
    first = next((l for l in body.splitlines() if l.strip()), "")
    return first[2:].strip() if first.startswith("# ") else ""


def is_private(rel):
    return rel.parts[0] == PRIVATE


def in_tree(rel):
    """True for a note under team/ or private/; Guides sit outside both."""
    return rel.parts[0] in (TEAM, PRIVATE)


def layout_parts(rel):
    """Path parts with the team/ or private/ prefix removed: both trees share one layout."""
    return rel.parts[1:] if in_tree(rel) else rel.parts


def load(root=ROOT, include_private=True):
    """Return {stem: note} and a list of duplicate-stem errors. Hidden folders are skipped."""
    notes, dupes = {}, []
    for p in sorted(root.rglob("*.md")):
        rel = p.relative_to(root)
        if any(part.startswith(".") for part in rel.parts):
            continue
        if str(rel) in EXEMPT or str(rel) in GENERATED:
            continue
        if is_private(rel) and not include_private:
            continue
        text = p.read_text(encoding="utf-8")
        meta, body = parse(text)
        if p.stem in notes:
            dupes.append(f"{rel}: stem '{p.stem}' also used by {notes[p.stem]['rel']}")
            continue
        notes[p.stem] = {
            "rel": rel, "meta": meta, "body": body, "text": text,
            "private": is_private(rel), "title": title(body) if meta is not None else "",
        }
    return notes, dupes


def last_commit_date(root, rel):
    """YYYY-MM-DD of the last commit touching rel, or '' if uncommitted."""
    out = subprocess.run(
        ["git", "-C", str(root), "log", "-1", "--format=%cs", "--", str(rel)],
        capture_output=True, text=True,
    )
    return out.stdout.strip()


def git_config(root, key):
    out = subprocess.run(["git", "-C", str(root), "config", key], capture_output=True, text=True)
    return out.stdout.strip()
