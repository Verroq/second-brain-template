# Team tree

The shared notes, in git and read by every engineer on the team. Each note has one `owner:` and
only that person edits it (the pre-commit hook checks). Layout and templates: `types.md`.

- `chapter/`: the Chapter note, `ways-of-working`, knowledge that holds in every domain.
- `domains/<domain>/<squad>/<repo>/`: Domain and Squad notes, then each repo's notes.

Your own work in progress lives in `private/`, same layout, gitignored.
