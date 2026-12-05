---
type: Guide
owner: your-login
---

# Promote to standards

Turns a note flagged `standards_candidate: true` into a proposal on the team's standards repo
(or wiki). Adapt the paths below to wherever your team keeps its standards.

1. Check it is still true and not already covered: search the standards repo and any shared
   agent skills that hold the team's rules.
2. Decide its home, following that repo's `CONTRIBUTING.md`:
   - a platform behaviour or a "how we do X" fact → the tech-stack reference;
   - a checkable rule → a rule proposal;
   - a new workflow → a guide or an agent skill.
3. Strip anything squad-specific or personal: repo paths, account names, colleague names,
   counts from one incident. Keep the general lesson and one anonymised example.
4. Draft the PR on a branch cut from the standards repo's default branch. Show the user the
   diff before pushing.
5. Once merged, shrink the vault note to one paragraph plus a link to the canonical home, and
   drop `standards_candidate`.
