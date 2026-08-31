# Tools

Versioned maintenance scripts for this vault: index rebuilding, link/section regeneration, and lint.
See CLAUDE.md's "Tooling Layer" section for the rules governing changes to anything in this
directory — in short: never reconstruct a script from memory, gate every change against a full lint
pass plus an idempotence check, and log every attempt (accepted or rejected) in `CHANGELOG.md` below.

Run any script from the vault root:

```
python3 tools/rebuild_index.py [VAULT_ROOT]
python3 tools/regen_links.py [VAULT_ROOT]
python3 tools/lint.py [VAULT_ROOT]
```

Each defaults to `~/Projects/SecondBrain` if no path is given.

## Scripts

- `rebuild_index.py` — regenerates `wiki/index.md` in full from current frontmatter: the Concepts
  table, the Entities list (rendered as a bullet list, not a table — see
  `wiki/patterns/table-cell-pipe.md` for why), and the Recent Articles list. Always a full-file
  rewrite; `index.md` is meant to be 100% derived, so nothing is "preserved" from the prior file
  except what's hardcoded into this script's own template (the Tooling and Projects sections).
- `regen_links.py` — regenerates the "Articles (auto-linked)" and "Signals (unconfirmed early
  mentions)" sections on every concept and entity page from current article/signal frontmatter
  (ground-truth regeneration, patching only the section each page owns — not a full-file rewrite and
  not hand-patching).
- `lint.py` — checks the vault-wide invariants: 0 invalid YAML frontmatter, 0 orphan pages, 0
  dangling `[[wikilinks]]`, 0 filename collisions. Run before AND after any change to a script here or
  a content batch; keep the change only if this reports clean. Carries a small, reviewed
  `KNOWN_FALSE_POSITIVES` allowlist for `[[...]]` used as illustrative syntax in prose (documentation
  pages, not real links) rather than a real dangling link — see the comment above that set in the
  script before adding to it.

See `wiki/patterns/` for known gotchas to check before modifying any of the above.

Run `python3 tools/regen_links.py` then `python3 tools/rebuild_index.py` then `python3 tools/lint.py`,
in that order, at the end of every ingest batch — see `CLAUDE.md` and `INGEST-PIPELINE-CONTRACT.md`.
