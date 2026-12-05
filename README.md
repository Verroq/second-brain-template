# Second Brain for teams

A template for an engineering team's shared work memory: a folder of linked Markdown notes that
every engineer's AI coding sessions (Claude Code, or any agent that reads `AGENTS.md`) read and
update, whichever repo they run in. Several engineers push to it without merge conflicts.

- **What it holds:** data products and their impact, incident findings, runbooks, decisions and
  their reasons, facts that outlive one session or one repo. Each shared note has one `owner`.
- **What it doesn't:** the team's standards, org chart or tech stack. Those stay where they are
  owned, and notes link to them.
- **What stays private:** each engineer's Projects, Questions and personal rules live in
  `private/`, gitignored, on their own machine only.
- **Where it lives:** wherever your organisation hosts its code. It will hold work data: use it
  only with AI tools approved for that data.

Agents follow `AGENTS.md`. Note types and templates: `types.md`. The template ships with no
notes: `team/` holds the shared tree, `private/` (created by setup) holds yours.

## Adopting the template

1. Copy the template into a new, private repo on your organisation's git host.
2. Replace `your-login` in every `owner:` line with the first maintainer's login:
   `grep -rl '^owner: your-login$' --include='*.md' . | xargs sed -i.bak 's/^owner: your-login$/owner: <login>/' && find . -name '*.bak' -delete`
3. Create the first notes, following the templates in `types.md`: the Chapter note
   (`team/chapter/<team>.md`, `type: Chapter`), a `ways-of-working` Responsibility under it, then a
   Domain, Squad and Responsibility for each area you work in. Add your team's rules to
   `always.md`.

## Setup (each engineer)

1. Clone into `~/Projects/second-brain` and run `scripts/setup.sh <your-git-login>`. It sets
   `vault.handle`, installs the hooks (`core.hooksPath scripts/hooks`), turns on `pull.rebase` +
   `rebase.autoStash`, creates `private/` and builds `home.md` / `repos.md`.
2. Add this block to `~/.claude/CLAUDE.md`:

   ```markdown
   <!-- BEGIN SECOND BRAIN -->
   ## Second Brain

   The team vault is `~/Projects/second-brain`.

   @~/Projects/second-brain/always.md
   @~/Projects/second-brain/private/always-personal.md

   - When prior context would help, look the current repo up in `~/Projects/second-brain/repos.md`
     (a worktree under `<repo>/.claude/worktrees/` counts as its parent repo) and read only the
     entry notes that match the task. Rebuild it with `python3 scripts/build_index.py` if missing.
   - Before writing to the vault, read its `AGENTS.md` and follow it.
   - Projects and Questions go in `private/`; shared notes you create carry `owner:` your handle.
     Edit only shared notes you own; commit your own files and push.
   - The team's standards rank above the vault.
   - If the vault is missing or unreadable, say so and continue without it. Never create one.
   <!-- END SECOND BRAIN -->
   ```

## Working in it

- `git pull` before a session writes to the shared tree; the hooks rebuild the indexes.
- Write new knowledge in `private/` first; move what the team should know with
  `procedures/promote-to-shared.md`.
- Someone else's note: open a PR on the vault, they review it.
- `python3 scripts/lint.py` checks both trees; `--shared-only` checks what is in git (for CI);
  `--stale 120` lists your shared notes nobody touched for 120 days.
- `npx github:mfoll/brain-graph ~/Projects/second-brain`: the map, on http://localhost:5178,
  including your `private/` notes.

Requirements: git, Python 3.9+ (standard library only), a POSIX shell.

Adapted from [mfoll/second-brain-template](https://github.com/mfoll/second-brain-template).

---

## Reference for agents

### Layout

| Path | In git | Contents |
| --- | --- | --- |
| `AGENTS.md` | yes | Operating rules for agents. `CLAUDE.md` imports it with `@AGENTS.md`. |
| `always.md` | yes | Team rules every session needs, imported by `~/.claude/CLAUDE.md`. |
| `types.md` | yes | Note types, which tree each lives in, frontmatter, templates. |
| `procedures/` | yes | `start-a-project`, `update-project`, `promote-to-shared`, `promote-to-standards`, `tidy-vault`. |
| `team/chapter/` | yes | The Chapter note, `ways-of-working`, knowledge that holds in every domain. |
| `team/domains/<domain>/<squad>/<repo>/` | yes | Domain and Squad notes, then each repo's Responsibility, Assets, References, Runbooks, Decisions. |
| `scripts/` | yes | `lint.py`, `build_index.py`, `setup.sh`, `hooks/`, shared helpers in `vault.py`. |
| `home.md`, `repos.md` | no | Generated locally from frontmatter by `build_index.py`, shared tree plus your private notes. |
| `private/` | no | Your Projects, Questions, `always-personal.md`, same folder layout as `team/`. |

### Why it merges cleanly

- **One owner per shared note:** two engineers never edit the same file. The pre-commit hook
  refuses a change to a note whose `owner:` is not your `vault.handle`, and any path under
  `private/`. A reviewed exception: `VAULT_OWNER_OVERRIDE=1 git commit …`.
- **No `updated:` on shared notes:** git dates them, so no frontmatter line changes on every edit.
- **No hand-edited indexes:** `home.md` and `repos.md` are built from frontmatter on each machine.
- **No shared inbox:** a change to someone else's note is a PR.

### Commands

- `python3 scripts/lint.py [--shared-only] [--stale DAYS]`: exits 1 on errors. Checks
  frontmatter, types and statuses, `owner:` on shared notes and `updated:` on private ones, that
  Projects and Questions are private, the H1, unique stems across both trees, link targets, no
  link from a shared note into `private/`, `belongs_to` chains, and that folders match the
  hierarchy. Warns on long Projects, email addresses and first-person wording in shared notes.
- `python3 scripts/build_index.py`: rewrites `home.md` and `repos.md`.
