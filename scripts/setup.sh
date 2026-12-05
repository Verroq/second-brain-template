#!/bin/sh
# One-time setup of a fresh clone. Usage: scripts/setup.sh <your-git-login>
set -e
[ -n "$1" ] || { echo "usage: scripts/setup.sh <github-login>"; exit 1; }
cd "$(git rev-parse --show-toplevel)"
git config vault.handle "$1"
git config core.hooksPath scripts/hooks
git config pull.rebase true
git config rebase.autoStash true
chmod +x scripts/hooks/*
mkdir -p private/chapter private/domains
[ -f private/README.md ] || cat > private/README.md <<'NOTE'
# Private tree

Your own notes: Projects, Questions, drafts and personal rules. Gitignored: never committed,
never pushed, no history. Same layout as `team/`; a finding moves there through
`procedures/promote-to-shared.md`.
NOTE
[ -f private/always-personal.md ] || cat > private/always-personal.md <<NOTE
---
type: Guide
updated: $(date +%F)
---

# Always (personal)

My own rules, loaded next to the chapter's \`always.md\` through \`~/.claude/CLAUDE.md\`.
NOTE
python3 scripts/build_index.py
python3 scripts/lint.py | tail -1
echo "Done. Wire it into ~/.claude/CLAUDE.md as described in README.md, \"Setup\"."
