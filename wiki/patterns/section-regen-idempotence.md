---
title: "Pattern: a section regenerator that isn't idempotent"
type: pattern
tags: [pattern, tooling, idempotence]
---

# A section regenerator that isn't idempotent

**Symptom:** Re-running a script that regenerates one section of a page (e.g. an "Articles" list on
a concept or entity page) duplicates a placeholder line — like `_None found._` — every time it runs,
instead of converging to a stable result.

**Root cause:** The script's "find where prior content ends" logic only recognized one shape of prior
output (e.g. an existing bullet list starting with `- [[`) as content to overwrite. It didn't also
recognize its own empty-state placeholder (`_None found._`) as prior output, so on a page with zero
matches, each run appended another placeholder line after the previous one instead of replacing it.

**Workaround / rule:** A section-regeneration script must recognize *every* shape of its own prior
output — including empty-state placeholders — as content to replace, not just the "happy path" shape
(a populated bullet list). Before trusting any regenerator, verify idempotence directly: run it twice
in a row and confirm the second run reports zero changes. This is part of the lint gate in CLAUDE.md's
"Tooling Layer" section, not an optional nice-to-have.
