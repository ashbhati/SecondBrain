---
title: "Pattern: naive [[link]] regex disagrees with Obsidian's real bracket matching"
type: pattern
tags: [pattern, tooling, lint]
---

# Naive [[link]] regex disagrees with Obsidian's real bracket matching

**Symptom:** A link-checker or orphan-detector reports a page as a "dangling link" or "orphan" even
though the link renders and navigates correctly in Obsidian, and the target page clearly exists.

**Root cause:** A regex like `\[\[([^\]|]+)(?:\|[^\]]*)?\]\]` excludes any single `]` character from
the captured link target. That's wrong whenever a real page slug itself contains a literal `[` or `]`
— for example a source titled `[Update] Quarterly Release Notes` or one starting with a bracketed ID
like `[2604.14228] ...`. The regex stops capturing at the first internal `]`, producing a truncated,
non-matching target. Obsidian's actual parser doesn't work this way: it scans for the next literal
`]]` (two characters), and treats everything before that — single brackets included — as the target.

**Workaround / rule:** A link-checker should match `\[\[(.+?)\]\]` (non-greedy, stop at the first
`]]`) rather than excluding single brackets from the target. This matches Obsidian's real behavior
and avoids false-positive dangling-link and orphan reports on pages whose titles happen to contain
brackets. One side effect worth knowing: this more permissive regex will also match a literal
`[[link]]` written as a syntax example inside a code span in prose (like the one in this sentence,
and the one in this vault's `wiki/patterns/index.md`) — that's a genuine, reviewed false positive, not
a bug in the regex, so it belongs in `tools/lint.py`'s `KNOWN_FALSE_POSITIVES` allowlist rather than a
reason to go back to the narrower, less accurate pattern.
