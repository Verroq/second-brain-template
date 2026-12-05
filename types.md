---
type: Guide
owner: your-login
---

# Note types

Three types for the organisation, eight for content, plus `Guide` for the vault's own pages
(`types`, `always`, procedures). The **Tree** column says where a type lives: shared (in git,
read by the team) or private (`private/`, gitignored, one engineer's own).

| Type | What it is | `status` | Tree |
| --- | --- | --- | --- |
| Chapter | The team or chapter that owns the vault. Root of cross-domain work. | none | shared |
| Domain | A business or value domain. Root of the work in that domain. | none | shared |
| Squad | A squad of a domain, `belongs_to` its Domain. | none | shared |
| Responsibility | An ongoing area with one owner (a set of data products), `belongs_to` a Squad or the Chapter. | none | shared |
| Asset | A data product or table that other notes act on. Where impact shows. | none | shared |
| Project | A finite outcome: an epic, an incident, a rollout, a PR that needs follow-up. | `Active`, `Blocked`, `Deferred`, `Done` | private |
| Reference | A durable, verified fact or behaviour (a platform quirk, an access limit, a measured diff). | none | shared |
| Runbook | How to do a recurring operation safely. | none | shared |
| Decision | A choice made, with its reason and what would reopen it. | `Accepted`, `Superseded` | shared |
| Question | An open issue worth keeping until it is answered. | `Open`, `Answered` | private |
| Source | A summary of external material (wiki page, RFC, chat thread, review file) with its link. | none | shared |

The org units mirror your org chart, which owns them: a Domain or Squad note holds the
name, the repos and links, never people. Create a Squad note only when a note needs it.

## Folders

Folders mirror the hierarchy, so a path says where a note sits in the organisation:

```text
team/                                 shared tree, in git
  chapter/                            Chapter note, ways-of-working, cross-domain runbooks and references
  domains/<domain>/<domain>.md        Domain note
  domains/<domain>/<squad>/<squad>-squad.md
  domains/<domain>/<squad>/<repo>/    Responsibility, Assets, Decisions... for that repo
private/                              your tree, gitignored
  always-personal.md                  personal rules
  chapter/…, domains/…                Projects and Questions, same layout as team/
```

- A note with `repos:` lives in the folder of its first repo. A note without one lives next to
  its `belongs_to` parent. Knowledge that holds in every domain goes in `chapter/`.
- A Responsibility sits in its Squad's folder; every note sits under the Domain (or `chapter/`)
  its chain ends at. Guides stay outside both trees: at the root and in `procedures/`.
- `private/` repeats the layout of `team/`, so a note moves between trees by swapping the prefix.
  A shared note never links into `private/`.
- Links use stems, so moving a note never breaks a link. Find a note with
  `find ~/Projects/second-brain -name '<stem>.md'`.
- Domain, Squad and Chapter notes carry `hierarchy_root: true`, which Brain Graph needs to group
  under them.

## Frontmatter

```yaml
---
type: Reference
belongs_to: "[[my-responsibility]]"      # required except on a Domain, the Chapter or a Guide
owner: your-login                         # shared notes: required, git login of the one editor
repos: [my-repo]                          # optional: repos this note concerns
jira: [PROJ-123]                          # optional, ticket keys
prs: ["my-repo#42"]                       # optional
related_to: ["[[other-note]]"]            # optional, lateral links
touches: ["[[my-data-product]]"]          # optional: Assets this note changes or depends on
standards_candidate: true                 # optional, see AGENTS.md
---
```

- **Shared notes** carry `owner:` and no `updated:`: their date is the last commit
  (`git log -1 --format=%cs -- <file>`), so no frontmatter line changes on every edit.
- **Private notes** carry `updated: YYYY-MM-DD` (the date of the last real change) and no
  `owner:`: they are not in git, so the frontmatter is the only date they have.
- Private notes add `status:` as listed above and may link shared notes; the reverse is a lint
  error.

Asset notes add two keys, both optional: `consumed_by` lists the Squads outside the owner that
read it, and `depends_on` lists the Assets it reads. With `touches`, they are how a change shows
its impact: in Brain Graph, select an Asset to see every note, squad and domain linked to it.

## Project template

```markdown
# <Outcome in a few words>

<One paragraph: what done looks like and why it matters.>

## Current state
<Bullets, replaced each time, not appended. Dated where a fact can go stale.>

## Next actions
- [ ] <Concrete next step, with who if not me>

## Scope and constraints
<What is in and out, and decisions that must not be re-litigated.>

## Links
<Tickets, PRs, branches, chat threads, related notes.>
```

A Project lives in `private/`. Keep it under about 800 words. Move durable detail into a shared
Reference or Runbook ([[promote-to-shared]]) and link it. Mark a finished Project
`status: Done`; delete it only after its lasting knowledge has a home in the shared tree.

## Other templates

- **Reference:** `# Fact`, then the fact, the evidence (date, environment, command or error
  text), and `How to apply`.
- **Runbook:** `# Do X safely`, then when to use it, steps, checks, traps.
- **Decision:** `# Decision`, then context, the decision, why, alternatives rejected, what would
  reopen it.
- **Question:** `# Question?`, then why it matters, what is known, who can answer.
- **Source:** `# Title`, then link, date read, what is useful in it, caveats.
- **Asset:** `# <name> data product`, then what it is built from and where (stacks), who reads it,
  what it needs, and `Impact of a change` for the traps a changer must know.
