---
title: Tooling Patterns Index
type: index
---

# Tooling Patterns Index

One page per known gotcha or failure mode encountered while maintaining this vault's `tools/`
scripts, with a concrete workaround. Read this before writing or changing anything in `tools/` — see
CLAUDE.md's "Tooling Layer" section for the rules this index supports.

| Pattern | Symptom |
|---------|---------|
| [[regex-raw-string-literal]] | A regex silently stops matching after being retyped from memory. |
| [[section-regen-idempotence]] | Re-running a section-regeneration script duplicates a placeholder line every time instead of converging. |
| [[frontmatter-field-drift]] | Real content gets undercounted or missed because a source uses a different field name than expected. |
| [[wikilink-bracket-matching]] | A link-checker reports a real, working `[[link]]` as dangling. |
| [[table-cell-pipe]] | A `[[target\|display]]` link inside a markdown table cell gets split into broken extra columns. |

Add a new row here — and a new page — the first time a `tools/` gotcha costs real debugging time.
Don't wait for it to recur before documenting it.
