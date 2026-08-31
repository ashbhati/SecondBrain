# Ingest Pipeline Contract — for an automated agent or scheduled pipeline

This file is the operational counterpart to `CLAUDE.md`, written for whichever tool runs ingest
*unattended* — a scheduled agent, a cron job calling an LLM, or a separate coding agent that
maintains the pipeline's code. `CLAUDE.md` is the vault's governing contract for any session or agent
editing this vault interactively; this file translates that contract into concrete steps for an
automated run with no human reviewing each page as it's written. If anything here ever conflicts with
`CLAUDE.md`, `CLAUDE.md` wins — update this file, not the other way around.

Read this in full before changing how the ingest pipeline writes into the vault. It assumes the
pipeline reads one or more source batches (a digest, a scan, an individual item) and needs to turn
each into wiki pages.

## 1. The one-item-per-page rule (the reason this file exists)

**A source batch that bundles multiple items must never become a single wiki page.** Every distinct
item inside an ingested batch gets its own page under `wiki/articles/` or `wiki/signals/` (never both
for the same item).

Routing an item to `wiki/articles/` vs. `wiki/signals/`:
- **`wiki/articles/`** — the item has a real, independently extracted body (not just a headline) and
  a description.
- **`wiki/signals/`** — the item is a thin, single-source, unconfirmed early mention: body text under
  ~200 characters AND no description. These are "watch list" leads, not sourced knowledge, and must
  stay visibly separate from articles.

## 2. Deduplication

- Source-level dedup (whole ingested files) should track file identity and/or content hash — don't
  re-ingest a source you've already recorded.
- Item-level dedup is the pipeline's job: dedupe by canonical source URL where one exists. If the
  same item appears in two different ingested batches, it produces **one** article/signal page, with
  both source batches listed under that page's `sources:` frontmatter list — never two pages.

## 3. Frontmatter schema (match these field names — `tools/lint.py` and `tools/regen_links.py` depend on them)

**Article page** (`wiki/articles/<slug>.md`):
```yaml
---
title: "<item title>"
type: article
tags: [article, <concept-slug-lowercase>, ...]
created: <YYYY-MM-DD>       # date this page was written
updated: <YYYY-MM-DD>
published: <YYYY-MM-DD>     # the item's own publish date, if known
source_domain: "<domain>"
source_url: "<canonical URL>"
aliases: []
concepts:
  - "[[Concept-Slug]]"        # one or more; see section 4 for how to choose these
entities:
  - "[[Entity-Slug]]"         # zero or more
sources:
  - "[[raw/processed/<source-file>.md]]"
---
```

**Signal page** (`wiki/signals/<slug>.md`):
```yaml
---
title: "<item title>"
type: signal
tags: [<concept-slug-lowercase>, signal, unconfirmed]
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
signal_type: Early signal
source_url: "<URL>"
aliases: []
concepts:
  - "[[Concept-Slug]]"        # at least one — a signal is never an orphan either
entities: []
sources:
  - "[[raw/processed/<source-file>.md]]"
related: []
---
```
Signal pages also carry a short unconfirmed-status disclaimer as the first line of body text.

**New entity stub** (`wiki/entities/<Entity-Slug>.md`) — only create when the mention threshold in
section 4 is met:
```yaml
---
title: "<Entity display name>"
type: entity
tags: [entity, <entity-slug-lowercase>]
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
aliases: []
related: []
---

# <Entity display name>

**<Entity display name>** is mentioned in 0 article page(s) in this vault.

## Associated concepts

## Articles
```
Leave the "Articles" section empty (or `_None found._`) — `tools/regen_links.py` populates it from
real frontmatter. Never hand-write article/signal lists into an entity or concept page.

**New concept stub** (`wiki/concepts/<Concept-Slug>.md`) — only create per the promotion rule in
section 4:
```yaml
---
title: <Concept display name>
type: concept
status: stub
tags: [<relevant keywords>]
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
sources: []
---

# <Concept display name>

_Stub — no synthesized content yet; referenced by N page(s)._

## Articles (auto-linked)

_None found._

## Signals (unconfirmed early mentions)

_None found._
```
A concept stub gets a real hand-written intro paragraph only once genuine sourced material
accumulates for it — that promotion is a periodic-audit decision (section 5), not something the
automated ingest run does on its own.

## 4. Assigning concepts and entities — check before you invent

**Before creating any new concept or entity page, read `wiki/index.md`'s Concepts and Entities
sections first.** A duplicate slug for the same underlying topic under a slightly different name is a
real, easy mistake once the vault has any real size — the index is the cheap check that prevents it.

- **Entities**: only create a new `wiki/entities/` page once a name crosses a meaningful mention
  threshold — roughly 3+ items for normal ingest volume, higher for an unusually large batch (a
  backfill or import spanning many periods at once). Below that threshold, still link the mention
  with `[[Entity-Slug]]` in the item's `entities:` list even if no entity page exists yet — the stub
  rule in `CLAUDE.md` applies (create a minimal `status: stub` page rather than leaving a dangling
  link or silently dropping the mention).
- **Concepts**: assign every article/signal to at least one existing `wiki/concepts/` page based on
  topical fit. Only propose a new concept cluster when a keyword/topic pattern recurs across many
  items that don't cleanly map to any existing concept — this is a periodic-audit decision (section
  5), not a per-item one. Do not create a new concept page for a single item.

## 5. Periodic audit vs. routine ingest — keep these separate

Routine ingest and classification should never casually rewrite a durable synthesis page. Reserve
taxonomy changes (new concept/entity pages, promoting a concept stub to a full page) for a periodic
audit pass, done explicitly and logged — see `CLAUDE.md`'s "New Clusters and Periodic Audit" section.

## 6. Required steps at the end of every ingest run

After writing new article/signal pages (and any new concept/entity stub pages) for a batch, run, in
this exact order, from the vault root:

```
python3 tools/regen_links.py
python3 tools/rebuild_index.py
python3 tools/lint.py
```

`regen_links.py` and `rebuild_index.py` are ground-truth regenerators — they read current frontmatter
and rewrite the derived sections/pages themselves; never hand-edit `wiki/index.md` or any
concept/entity page's "Articles"/"Signals" sections directly. `lint.py` is the gate: **the ingest run
is not complete until `lint.py` reports clean.** If it fails:
- A YAML error or dangling link usually traces back to a malformed frontmatter field from this run —
  fix the source page, don't touch `lint.py`'s logic to make the failure go away.
- An orphan page usually means a new article/signal was written without a `concepts:` entry, or with
  one that doesn't match an existing slug — fix the assignment, re-run all three scripts.
- If `lint.py` flags a genuine false positive (e.g. `[[...]]` used as prose/code-span syntax on a
  documentation page, not a real link), that's a `tools/` change — see section 7 — not something to
  route around inline.

Never skip this three-script sequence to save time on a large batch; it's fast relative to the ingest
itself and is the only thing standing between a bad batch and a silently broken vault.

## 7. If you ever need to change a script in `tools/`

Full rules are in `CLAUDE.md`'s "Tooling Layer" section — the summary:

1. Never reconstruct `rebuild_index.py`, `regen_links.py`, or `lint.py` from memory. Read the current
   version in `tools/` and patch it.
2. Before writing a new regex, dedup rule, or classifier, check `wiki/patterns/` for a page on the
   same failure mode.
3. A script change is only kept if it passes the full `lint.py` gate AND is idempotent (run it twice,
   the second run must report zero changes). Test against a disposable copy of the vault first, never
   the live one directly.
4. Every change attempt — accepted or rejected — gets one row in `tools/CHANGELOG.md`: date, script,
   one-line description, lint result, outcome. Log rejected attempts too; that's what stops a future
   run from silently retrying a known-bad approach.

## 8. Logging

Append one dated entry to `log.md` per ingest run (or per period, if the pipeline batches multiple
runs) summarizing: how many article/signal pages were written, any new concept/entity pages created
(with the threshold/reason), and the final `lint.py` result. Keep routine logging terse — a full
narrative is for the periodic-audit pass, not every ingest run.

## 9. Hard rules — never do these, regardless of batch size or urgency

- Never edit or delete anything under `raw/` after ingest — it's immutable source material.
- Never write a bundled multi-item page under `wiki/articles/` or `wiki/signals/` (section 1).
- Never touch `projects/` — that directory is updated only for explicitly approved project evidence,
  a human decision, not a pipeline one.
- Never fabricate a citation or invent content for a `status: stub` page.
- Never hand-edit a section that `tools/regen_links.py` or `tools/rebuild_index.py` owns (section 6)
  — regenerate it instead, even for a one-line fix.
- Never store credentials, runtime databases, logs, browser state, private messages, or other
  sensitive artifacts anywhere in this vault.
