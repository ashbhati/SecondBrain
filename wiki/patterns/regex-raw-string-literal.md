---
title: "Pattern: a raw-string regex loses its prefix on reconstruction"
type: pattern
tags: [pattern, tooling, regex]
---

# A raw-string regex loses its prefix on reconstruction

**Symptom:** A regex that used to match stops matching after a script was rewritten (from memory, or
by hand-retyping a remembered version) — often silently, with no error, just wrong output on some
inputs and correct-looking output on others.

**Root cause:** A Python raw-string literal like `r"_(\d+)_"` is easy to mistype as `"r_(\d+)_"` (a
literal character `r` followed by a normal string) when typing quickly or reconstructing from memory
instead of copying the actual source. The two look almost identical at a glance, but the second one
is a completely different regex — it requires a literal `r` immediately before the underscore, which
real input usually doesn't have. This kind of bug hides well: it doesn't crash, it just quietly stops
matching, and any code path built on top of it (e.g. a text-replacement step) also silently no-ops.

**Workaround / rule:** Never reconstruct a working script from memory (this is `tools/`'s core rule —
see CLAUDE.md's "Tooling Layer" section). If a script needs a small fix, read the actual current
version and patch it narrowly. If a regex must be retyped, immediately test it against at least one
input that should match and one that shouldn't, rather than trusting it by inspection.
