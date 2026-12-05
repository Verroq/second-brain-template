#!/usr/bin/env python3
"""Check the vault's structural rules (see AGENTS.md and types.md), in both trees.

Errors fail the run; warnings are printed only. Standard library only, Python 3.9+.
Usage:
  python3 scripts/lint.py [--shared-only] [vault_root]
  python3 scripts/lint.py --stale DAYS     shared notes you own, unchanged for DAYS days
"""

import argparse
import datetime
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault import LINK, ROOT, git_config, in_tree, items, last_commit_date, layout_parts, links, load  # noqa: E402

TYPES = {
    "Chapter", "Domain", "Squad", "Responsibility", "Project", "Reference", "Runbook", "Decision",
    "Question", "Source", "Asset", "Guide",
}
# Roots of every belongs_to chain: Domains for domain work, the Chapter for cross-domain work.
ROOTS = {"Chapter", "Domain"}
STATUS = {
    "Project": {"Active", "Blocked", "Deferred", "Done"},
    "Decision": {"Accepted", "Superseded"},
    "Question": {"Open", "Answered"},
}
PRIVATE_ONLY = {"Project", "Question"}
PROJECT_WORD_LIMIT = 800

EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
HANDLE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]*$")
# First-person wording that has no place in a shared note.
FIRST_PERSON = re.compile(r"\b(I|I'm|I've|me|my|mine)\b|\bthe user\b")


def stale(root, days):
    handle = git_config(root, "vault.handle")
    if not handle:
        print("error: set your handle first: git config vault.handle <github-login>")
        return 1
    notes, _ = load(root, include_private=False)
    cutoff = datetime.date.today() - datetime.timedelta(days=days)
    rows = []
    for n in notes.values():
        if (n["meta"] or {}).get("owner") != handle:
            continue
        date = last_commit_date(root, n["rel"])
        if date and datetime.date.fromisoformat(date) < cutoff:
            rows.append((date, n["rel"]))
    for date, rel in sorted(rows):
        print(f"{date}  {rel}")
    print(f"{len(rows)} notes owned by {handle} unchanged since before {cutoff}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=str(ROOT))
    ap.add_argument("--shared-only", action="store_true", help="skip private/ (CI, fresh clones)")
    ap.add_argument("--stale", type=int, metavar="DAYS")
    args = ap.parse_args()
    root = Path(args.root)
    if args.stale is not None:
        return stale(root, args.stale)

    notes, errors = load(root, include_private=not args.shared_only)
    warnings = []

    for stem, n in list(notes.items()):
        if n["meta"] is None:
            errors.append(f"{n['rel']}: missing frontmatter")
            del notes[stem]

    for stem, n in notes.items():
        rel, meta, body, private = n["rel"], n["meta"], n["body"], n["private"]
        kind = meta.get("type")
        if kind not in TYPES:
            errors.append(f"{rel}: type '{kind}' is not one of {sorted(TYPES)}")
        if "title" in meta:
            errors.append(f"{rel}: 'title:' is not allowed, the H1 is the title")
        if not n["title"]:
            errors.append(f"{rel}: first line after frontmatter must be '# Title'")
        if kind in STATUS and meta.get("status") not in STATUS[kind]:
            errors.append(f"{rel}: status '{meta.get('status')}' not in {sorted(STATUS[kind])}")
        if kind not in ROOTS | {"Guide"} and not links(meta.get("belongs_to")):
            errors.append(f"{rel}: 'belongs_to' must link a parent note")

        # The two trees: shared notes are dated by git and owned; private ones carry their date.
        if private:
            if not DATE.match(meta.get("updated", "")):
                errors.append(f"{rel}: a private note needs 'updated: YYYY-MM-DD'")
        else:
            if kind in PRIVATE_ONLY:
                errors.append(f"{rel}: a {kind} is private: move it under private/")
            if not HANDLE.match(meta.get("owner", "")):
                errors.append(f"{rel}: a shared note needs 'owner: <github-login>'")
            if "updated" in meta:
                errors.append(f"{rel}: shared notes have no 'updated:', git dates them")
            if kind != "Guide":
                for line in body.splitlines():
                    if FIRST_PERSON.search(LINK.sub("", re.sub(r"`[^`]*`", "", line))):
                        warnings.append(f"{rel}: first person in a shared note: {line.strip()[:70]}")
                        break

        if kind == "Project":
            words = len(body.split())
            if words > PROJECT_WORD_LIMIT:
                warnings.append(f"{rel}: {words} words, over the ~{PROJECT_WORD_LIMIT} target")
        # Links inside code are examples, not links.
        for target in links(re.sub(r"`[^`]*`", "", re.sub(r"```.*?```", "", n["text"], flags=re.S))):
            t = notes.get(target)
            if t is None:
                if private or not args.shared_only:
                    errors.append(f"{rel}: broken link [[{target}]]")
                else:
                    errors.append(f"{rel}: broken link [[{target}]] (or a link into private/)")
            elif t["private"] and not private:
                errors.append(f"{rel}: links [[{target}]] in private/: name its ticket key or PR instead")
        for email in EMAIL.findall(n["text"]):
            warnings.append(f"{rel}: email address '{email}': people get name and role only")

    # Every belongs_to chain must end at a Domain or the Chapter, without a cycle.
    for stem, n in notes.items():
        seen, cur = [], stem
        while True:
            seen.append(cur)
            node = notes.get(cur)
            if node is None:
                break  # broken link, already reported
            if node["meta"].get("type") in ROOTS:
                n["root"] = node
                break
            parent = links(node["meta"].get("belongs_to"))
            if not parent:
                break  # missing belongs_to, already reported
            cur = parent[0]
            if cur in seen:
                errors.append(f"{n['rel']}: belongs_to cycle {' -> '.join(seen + [cur])}")
                break

    # Folders mirror the hierarchy: domains/<domain>/<squad>/<repo>/, chapter/ for cross-domain
    # work, under team/ (shared) or private/. Guides stay outside both: at the root, procedures/.
    for stem, n in notes.items():
        rel, kind = n["rel"], n["meta"].get("type")
        parts = layout_parts(rel)
        if kind == "Guide":
            continue
        if not in_tree(rel):
            errors.append(f"{rel}: a {kind} lives under team/ (shared) or private/ (yours)")
            continue
        if kind == "Domain" and parts != ("domains", stem, f"{stem}.md"):
            errors.append(f"{rel}: a Domain lives at domains/{stem}/{stem}.md")
        if kind == "Chapter" and parts != ("chapter", f"{stem}.md"):
            errors.append(f"{rel}: the Chapter lives at chapter/{stem}.md")
        if kind == "Squad" and not (len(parts) == 4 and stem == f"{parts[2]}-squad"):
            errors.append(f"{rel}: a Squad lives at domains/<domain>/<squad>/<squad>-squad.md")
        root = n.get("root")
        if root is not None and kind not in ROOTS:
            home = layout_parts(root["rel"])[:-1]
            if parts[:len(home)] != home:
                errors.append(f"{rel}: its chain ends at {root['rel'].stem}, so it belongs under {'/'.join(home)}/")
        parent_links = links(n["meta"].get("belongs_to"))
        parent = notes.get(parent_links[0]) if parent_links else None
        if kind == "Squad" and parent and parts[:2] != layout_parts(parent["rel"])[:2]:
            errors.append(f"{rel}: a Squad sits in its Domain's folder")
        if kind == "Responsibility" and parent and parent["meta"].get("type") == "Squad":
            if parts[:3] != layout_parts(parent["rel"])[:3]:
                errors.append(f"{rel}: a Responsibility sits in its Squad's folder")
        repos = items(n["meta"].get("repos"))
        if repos and parts[0] == "domains" and repos[0] not in parts:
            warnings.append(f"{rel}: first repo '{repos[0]}' is not in its path (domains/<domain>/<squad>/<repo>/)")

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    shared = sum(1 for n in notes.values() if not n["private"])
    print(f"{shared} shared + {len(notes) - shared} private notes, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
