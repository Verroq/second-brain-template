---
type: Guide
owner: your-login
---

# Tidy the vault

Only when the user asks.

1. `git pull --rebase --autostash`, then `python3 scripts/build_index.py`.
2. **Private:** for each `Done` Project, check its lasting knowledge has a shared home
   ([[promote-to-shared]]); propose deleting the Project, delete only with the user's go-ahead.
   Flag private notes whose `updated:` is older than 60 days and whose status is not `Done`.
3. **Shared, notes you own:** `python3 scripts/lint.py --stale 120` lists them by last commit
   date. Ask the user whether each is still true; fix, mark `Superseded` or propose deleting.
4. Run `python3 scripts/lint.py`. Commit shared changes with `tidy: <summary>` and push.
