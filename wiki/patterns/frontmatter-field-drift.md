---
title: "Pattern: frontmatter field-name drift across sources"
type: pattern
tags: [pattern, tooling, frontmatter]
---

# Frontmatter field-name drift across sources

**Symptom:** A regeneration or classification script undercounts or completely misses real content
from some pages, even though those pages clearly have the relevant data in their frontmatter.

**Root cause:** Different ingest sources (or different versions of the same pipeline over time) end
up using slightly different field names for conceptually the same thing — e.g. one batch writes
`published:` and another writes `date_published:` or `pubDate:`. A script written against only one
naming convention silently skips pages using another, with no error, since a missing dict key just
reads as empty rather than crashing.

**Workaround / rule:** When a script reads a frontmatter field, check what field names actually
appear across a representative sample of real pages first — don't assume one name from memory or
from a single example page. Where a field can reasonably have more than one name (e.g. `published`
vs. `created`), fall back through a short list rather than reading only the first option. If drift is
found, note it as a new gotcha here rather than just patching the one script silently.
