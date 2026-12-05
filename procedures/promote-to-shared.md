---
type: Guide
owner: your-login
---

# Promote to shared

Turns a private finding (a Project's durable detail, an answered Question, a local draft) into a
shared note the team can rely on. Run it when a fact, operation or decision would save another
engineer time, or when the user asks.

1. **Check it is new:** `grep -ril "<keyword>" ~/Projects/second-brain/team`.
   If a shared note covers it and you own it, update it. If someone else owns it, open a PR on
   that note for them to review instead.
2. **Pick the type and place:** Reference, Runbook, Decision, Source or Asset, under an existing
   Responsibility, in the same folder under `team/` as the private note had under `private/` (`types.md`, "Folders"). A new
   Responsibility, Squad or Domain: ask first.
3. **Write it for the team:**
   - third person: no "I", "my account", "the user said"; state the fact, the evidence (date,
     environment, error text) and `How to apply`;
   - `owner:` your git login, no `updated:`;
   - no link into `private/`: name the ticket key or PR instead;
   - privacy as in `AGENTS.md`: aggregate counts only, colleagues by name and role only where
     needed, no secrets.
4. **Shrink the private note:** replace the promoted detail with a link to the new shared note.
5. `git pull --rebase --autostash`, `python3 scripts/lint.py`, `git add <the new note>`, commit
   `<repo or area>: <what>`, push.
