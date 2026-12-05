---
type: Guide
owner: your-login
---

# Update a project

Run at the end of meaningful work, or when the user says "update the project". Project notes are
private (`private/…`): not in git, so reconcile in place carefully.

1. Re-read the Project note now. Another session may have changed it since you last read it.
2. **Current state:** replace the bullets that changed. Delete what is no longer true. Date
   any fact that can go stale ("as of 2026-10-30, PR open, 19 checks green").
3. **Next actions:** tick done items, delete obsolete ones, add new ones. Each is concrete and
   names who, when it isn't me.
4. **Scope and constraints:** add a decision the user made, with their reason, so later
   sessions don't re-litigate it. A decision that applies beyond this Project becomes a shared
   Decision note ([[promote-to-shared]]).
5. **Move detail out:** a durable fact goes into a shared Reference, a repeatable operation into a
   shared Runbook, through [[promote-to-shared]]. Link them. Keep the Project under about 800
   words.
6. Set `updated:` to today, and `status:` if it changed.
7. Run `python3 scripts/lint.py` and `python3 scripts/build_index.py` (refreshes `home.md`).

Report to the user in two or three lines: what changed in the note, and what was promoted.
