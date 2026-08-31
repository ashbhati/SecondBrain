---
title: "Pattern: an unescaped wikilink pipe breaks a markdown table cell"
type: pattern
tags: [pattern, tooling, markdown]
---

# An unescaped wikilink pipe breaks a markdown table cell

**Symptom:** A markdown table cell that should render a single link — for example `[[target|display]]`
— gets reformatted (e.g. by Obsidian's table auto-format, or any strict markdown table parser) into
extra columns: the pipe inside the link is read as a cell delimiter, so what should be one cell splits
into two — the link's opening half lands in one cell, its closing half in the next. The link breaks,
and the table grows a column it shouldn't have.

**Root cause:** A markdown table row splits on every literal `|` character. A wikilink with a display
alias, `[[target|display]]`, contains a `|` that is meaningful to the wikilink syntax but looks
identical to a table cell delimiter to anything parsing the row strictly as a table (Obsidian's own
table formatter included). A naive index-rebuild script that writes something like
`f"| [[{slug}|{display}]] | {n} |"` without escaping the link's internal pipe works fine as long as
nothing re-flows the table — but breaks the moment something does.

**Workaround / rule:** Don't put a `[[target|display]]` link inside a markdown table cell at all —
render it as a plain bullet list entry instead (`- [[{slug}|{display}]] — {n} article page(s)`, as
`tools/rebuild_index.py`'s Entities section does). Escaping the pipe as `\|` looks like a fix, but
it isn't reliable enough to keep: a link-checker that splits a link's target/alias on `|` without
first un-escaping `\|` will misparse the escaped form as a bogus target, and there's no guarantee
every markdown renderer honors `\|` consistently either — it depends on renderer-specific behavior
this vault doesn't control. A bullet list has no delimiter collision at all, so it's the correct fix,
not just a workaround. Reserve table cells for plain text or a single-target link with no display
alias, since only the alias form has an internal `|` that can collide with the table syntax.

One more gotcha worth flagging explicitly, found while writing pattern pages like this one: if you
ever illustrate this bug in prose by splitting a wikilink's opening and closing bracket pairs across
two separate nearby snippets — showing a "before" fragment and an "after" fragment as if they were
independent examples — a non-greedy link-checker regex can read them as one bogus link spanning both.
Keep every wikilink example in prose self-contained and complete (a full, well-formed pair in one code
span), even when the whole point is to illustrate a splitting bug.
