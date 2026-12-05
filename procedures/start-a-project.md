---
type: Guide
owner: your-login
---

# Start a project

Run when the user starts a new epic, incident, rollout or investigation worth remembering.

1. Search first: `grep -ril "<ticket key or keyword>" ~/Projects/second-brain`. Update an existing
   note rather than creating a twin.
2. Pick the Responsibility. If none fits, propose one and ask before creating it (it is shared).
3. Create `private/domains/<domain>/<squad>/<repo>/<slug>.md`: its Responsibility's folder
   with `private/` in place of `team/` ("Folders" in [[types]]), from the template in [[types]],
   with `repos`, `jira`, `prs`, `touches:` for the Assets it acts on, and `updated:` today. Keep
   it small: outcome, current state, next actions.
4. Run `python3 scripts/lint.py` and `python3 scripts/build_index.py`: the Project then shows in
   your local `home.md` and `repos.md`. Nothing to commit: `private/` is not in git.
