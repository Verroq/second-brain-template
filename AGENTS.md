# Second Brain: operating rules for agents

This vault is the shared work memory of an engineering team. Each engineer clones it, and their
AI coding sessions read it from every repository. It records data products, incident findings,
runbooks, decisions and facts that outlive one session or one repo. It is not a source of truth
for the team's standards.

Two trees, one layout:

- **Team** (`team/`, plus the Guides at the root and in `procedures/`): in git, read by every engineer on the team.
  Every note has one `owner`.
- **Private** (`private/`): gitignored, local to one engineer. Projects, Questions, personal rules
  and work in progress. Never committed, never pushed.

## Precedence

1. The user's current instruction.
2. The team's standards and instructions (a standards repo, shared agent skills, a wiki).
3. The current repo's `CLAUDE.md` / `AGENTS.md`.
4. This vault.

A note that contradicts 1–3 is stale: fix or retire the note, never the other way round.

## Point, don't copy

The vault never restates what has an owner elsewhere. It links or names the owner instead.

| Fact | Owner |
| --- | --- |
| Standards, rules, thresholds | The team's standards repo or wiki |
| Teams, squads, who owns what | The org chart or service catalog |
| Tech stack, project layout | The team's tech-stack documentation |
| Live state (who holds an environment, what is deployed) | The live system. Never record it |
| Ticket descriptions | The issue tracker (link the key) |
| PR content, code, configs | The repo: link the PR, path and commit |

## What goes where

- **Shared vault:** verified, reusable knowledge: Assets, References, Runbooks, Decisions,
  Sources, and the org notes they hang from. Written in the third person.
- **Private vault:** Projects, Questions, drafts, personal rules (`private/always-personal.md`). A
  finding starts here and moves to the shared tree through [[promote-to-shared]].
- **Per-repo agent memory:** only gotchas that are true for one repo and useless anywhere else.
- **The repo itself:** anything a teammate needs to work in that repo. Propose a repo change
  instead of a vault note.

## Retrieval

1. Start from `home.md`. In a repo, look the repo up in `repos.md` and open only the entry notes
   that match the task. Both are generated locally (`python3 scripts/build_index.py`) and cover
   the shared tree and your own `private/`. Rebuild them if they are missing.
2. Read frontmatter and headings first, then only the sections you need.
3. A note is a claim as of its last change: the last commit for a shared note
   (`git log -1 --format=%cs -- <file>`), `updated:` for a private one. Re-check live state (PR
   status, job runs, row counts, plans) before acting on it or repeating it as current.

## Notes

`types.md` defines the note types, their frontmatter and their templates. The hard rules:

- One note per file, kebab-case filename, **unique stem across both trees**. Links use stems.
  Find a note by stem: `find ~/Projects/second-brain -name '<stem>.md'`.
- First line after the frontmatter is the `# Title`. No `title:` key.
- Every note's `belongs_to` chain (Guides excepted) reaches a Domain or the Chapter, through a Squad and a
  Responsibility for domain work.
- Folders follow `domains/<domain>/<squad>/<repo>/` (`types.md`, "Folders"), under `team/` for
  shared notes and `private/` for your own. Cross-domain knowledge goes in `chapter/`.
- When a note acts on a data product, link its Asset in `touches:`. That link is how the impact
  of a change reaches other domains.
- Links are `[[stem]]` or `[[stem|label]]`, in the body or quoted in frontmatter.
- **A shared note never links into `private/`:** the link would be broken for everyone else.
  Name the ticket key or PR instead. Private notes link to shared ones freely.

## Ownership

- Every shared note has `owner: <git-login>`. Only the owner edits it.
- Not the owner? Open a PR on the vault for the owner to review, or write your own note that
  links to theirs. Never edit someone else's note in passing.
- Shared pages (`AGENTS.md`, `types.md`, `always.md`, `procedures/`, `scripts/`, Chapter,
  Domain and Squad notes) change only through a PR reviewed by their owner.
- Handing a note over: the current owner changes `owner:` in its own commit.
- The pre-commit hook enforces this against `git config vault.handle` (`README.md`, "Setup").

## Writing

**Standing scope, no need to ask:** anything in your own `private/`; and in the shared tree,
editing notes you own and creating Reference, Runbook, Decision, Source or Asset notes under an
existing Responsibility, with `owner:` set to your handle.
**Ask first:** creating a Responsibility, a Domain or a Squad, deleting a shared note, any
change to a shared page, anything outside `~/Projects/second-brain`.

At the end of meaningful work in a mapped repo, follow `procedures/update-project.md` for the
private Project note, and [[promote-to-shared]] for what the team should know.

## Several sessions and several engineers

- Own notes only: a session edits the notes it owns or creates. Two engineers never write the
  same shared file, so merges stay clean.
- Re-read a note right before editing it, and edit with exact-string replacements. Never
  rewrite a whole note from an older read.
- **Shared tree:** `git pull --rebase --autostash` before editing. Commit right after each edit:
  `git add <your files>` (never `-A` or `.`), then `git commit -m "<repo or area>: <what changed>"`.
  Push after committing, unless the user said not to. If `.git/index.lock` exists, another
  session is committing: wait a few seconds and retry. Never delete the lock.
- **Private tree:** not in git, so no history. Reconcile in place and set `updated:`.
- `home.md`, `repos.md` are generated and gitignored: never edit them by hand.

## Privacy

- No end-user data: no user, account, profile or device IDs, no end-user emails, no rows or
  excerpts from tables. Aggregate counts are fine.
- No secrets, tokens, encrypted config content or credentials.
- Colleagues: name and role only where the work needs it (who owns or applies something).
  No opinions about people, in either tree.
- Shared notes carry no first-person account of one engineer's session: state the fact, its
  evidence and how to apply it.
- Reading a note sends it to the model provider. Use only AI tools your organisation approves
  for work data, and host the vault where your organisation keeps its code.

## Feeding the team standards

Set `standards_candidate: true` on a shared note whose lesson should become a team standard.
`procedures/promote-to-standards.md` turns it into a proposal on the standards repo. Once
merged, the note shrinks to a link to the canonical home.

## Check

Run `python3 scripts/lint.py` after editing. Fix every error before committing. The pre-commit
hook runs it too.
