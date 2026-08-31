# SecondBrain — AI Agent Schema

## About This Vault

This is a markdown knowledge base maintained using the LLM Wiki pattern. It is a living, AI-compiled wiki of durable knowledge relevant to the vault owner or team.

AI agents should treat this file as the canonical operating contract for maintaining the vault.

## Owner / Team Context

Customize this section before use.

- **Owner or team**: [Name]
- **Role / purpose**: [What this knowledge base supports]
- **Primary domains**: [Domain 1, Domain 2, Domain 3]
- **Active projects**: [Project names or links]
- **Preferred style**: [Concise, academic, executive, technical, etc.]
- **Privacy constraints**: [What must not be stored or shared]

---

## Folder Structure

```text
SecondBrain/
├── raw/                    ← Immutable source material. Never edit these files.
│   ├── assets/              ← Locally downloaded images referenced in raw files
│   └── processed/           ← Raw files moved here after ingest
├── wiki/
│   ├── concepts/            ← Durable, cited synthesis pages — one topic or method per page
│   ├── entities/            ← Pages for a recurring named entity (company, product, model, org)
│   │                           that shows up across multiple sources
│   ├── articles/            ← One page per individual source item (see "One item, one page" below)
│   ├── signals/              ← Thin, single-source, unconfirmed early mentions — kept separate
│   │                           from articles/ so weak signals are never mistaken for sourced knowledge
│   ├── patterns/             ← One page per known maintenance-script gotcha, with a workaround.
│   │                           Read before changing anything in tools/. See "Tooling Layer" below.
│   └── index.md              ← Master index: concepts, entities, recent items, signals, tooling, projects
├── tools/                    ← Versioned maintenance scripts (index rebuild, link regen, lint).
│   │                           Gated infrastructure, not scratch code. See "Tooling Layer" below.
│   ├── README.md
│   └── CHANGELOG.md          ← Structured, append-only ledger of every tools/ change attempt
├── projects/                 ← Project-specific knowledge synthesis pages
│   └── index.md              ← Registry of active/reference projects
├── _staging/                 ← Rough notes or drafts; promote to wiki/ when ready
├── CLAUDE.md                 ← This file: schema and instructions for AI agents
├── INGEST-PIPELINE-CONTRACT.md ← Operational contract for an automated ingest pipeline/agent
└── log.md                    ← Chronological log of ingests, queries, and maintenance
```

> **Migrating from an older, flatter copy of this template?** Earlier versions used a single `wiki/`
> folder with one page per concept and no `tools/` layer. If you're upgrading an existing vault, move
> existing pages into `wiki/concepts/`, then apply the split below going forward — you don't need to
> retroactively re-derive `articles/`/`signals/`/`entities/` from old content unless you want to.

---

## One item, one page (do not bundle)

**A source batch that covers multiple distinct items (a digest, a briefing, a multi-story scan) must
never become a single wiki page.** Every distinct item gets its own page:

- **`wiki/articles/`** — the item has a real, independently extracted body and a description.
- **`wiki/signals/`** — the item is a thin, single-source, unconfirmed early mention (e.g., a headline
  with no independently verified extraction). A reasonable default threshold: body text under ~200
  characters AND no description → route to `signals/` instead of `articles/`.

Deduplicate at two levels:
- **Source-level**: don't re-ingest a `raw/` source you've already processed (track by file identity
  and/or content hash).
- **Item-level**: if the same underlying item appears in two different ingested batches, it should
  produce **one** article/signal page — with both source batches listed under that page's `sources:`
  — never two pages for the same item.

## Naming Conventions

### `raw/` files

- Use kebab-case: `gpt-technical-report.md`, `article-ai-labor-market.md`.
- Prefix with source type if useful: `article-`, `paper-`, `book-`, `video-`, `tweet-`.
- Never rename or edit raw files after ingest unless correcting a clearly broken filename.

### `wiki/` files

- Use Title Case with hyphens: `Conversational-Discovery.md`, `Evaluation-Frameworks.md`.
- One concept, entity, article, or signal per page — never a catch-all page.
- Every page must have YAML frontmatter.

---

## Wiki Page Templates

**Concept page** (`wiki/concepts/<Concept-Name>.md`):

```yaml
---
title: [Page Title]
type: concept
tags: [tag1, tag2, tag3]
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources:
  - "[[raw/processed/source-filename]]"
related: [Related-Page, Another-Related-Page]
---
```

A concept page not yet backed by real synthesized content should be a stub, not fabricated:

```yaml
---
title: [Page Title]
type: concept
status: stub
tags: [tag1, tag2]
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources: []
---

# [Page Title]

_Stub — no synthesized content yet; referenced by N page(s)._

## Articles (auto-linked)

_None found._

## Signals (unconfirmed early mentions)

_None found._
```

**Entity page** (`wiki/entities/<Entity-Name>.md`):

```yaml
---
title: "[Entity display name]"
type: entity
tags: [entity, entity-slug]
created: YYYY-MM-DD
updated: YYYY-MM-DD
aliases: []
related: []
---

# [Entity display name]

**[Entity display name]** is mentioned in 0 article page(s) in this vault.

## Associated concepts

## Articles
```

Leave the "Articles" section empty (or `_None found._`) — `tools/regen_links.py` populates it from
real frontmatter. Never hand-write an entity or concept page's Articles/Signals list; that's the
section a regeneration script owns and will overwrite (see "Tooling Layer" below).

**Article page** (`wiki/articles/<slug>.md`):

```yaml
---
title: "[Item title]"
type: article
tags: [article, concept-slug]
created: YYYY-MM-DD
updated: YYYY-MM-DD
published: YYYY-MM-DD
source_domain: "[domain]"
source_url: "[canonical URL]"
aliases: []
concepts:
  - "[[Concept-Slug]]"
entities:
  - "[[Entity-Slug]]"
sources:
  - "[[raw/processed/source-filename]]"
---
```

Body structure: a one-paragraph TL;DR, H2 sections for subtopics, `[[wikilinks]]` to related pages,
inline source citations, and a closing `## Sources` section.

**Signal page** (`wiki/signals/<slug>.md`):

```yaml
---
title: "[Item title]"
type: signal
tags: [concept-slug, signal, unconfirmed]
created: YYYY-MM-DD
updated: YYYY-MM-DD
signal_type: Early signal
source_url: "[URL]"
aliases: []
concepts:
  - "[[Concept-Slug]]"
entities: []
sources:
  - "[[raw/processed/source-filename]]"
related: []
---
```

A signal page's body should open with a short disclaimer marking it as an unconfirmed, single-source
lead rather than sourced knowledge.

---

## Knowledge Graph Linking Rules

### 1. Inline source citations are required

After every significant insight, claim, statistic, or concept extracted from a raw file, add an inline wikilink citation:

```markdown
Insight or claim text here. [[raw/processed/source-filename]]
```

### 2. Frontmatter sources are required

The `sources:` field must list every processed file that contributed to the page.

### 3. Sources section is required

Every concept/article page should end with:

```markdown
## Sources

- [[raw/processed/source-one]] — what this source contributed
- [[raw/processed/source-two]] — what this source contributed
```

### 4. Insight depth standard

When extracting insights from raw files:

- Do not merely copy headings.
- Explain what the insight means and why it matters.
- Include numbers, examples, or quoted terms when useful.
- Prefer one well-explained insight over five shallow bullets.

### 5. Cross-page wikilinks are required

Every article/signal must link to at least one `wiki/concepts/` page (and any relevant
`wiki/entities/` pages) so nothing is an orphan.

### 6. Dangling links become stubs, not deletions

When a page is referenced but does not yet exist, do not silently delete the reference — create a
minimal, honestly labeled stub (`status: stub` in frontmatter, no fabricated claims, listing what
already links to it). Promote a stub to a full page only once genuine sourced material accumulates.

### 7. `wiki/index.md` connectivity

The master index links every concept and entity page, plus a recent-items view and a signals
summary. Articles and signals don't need to be listed individually — being reachable from at least
one indexed concept or entity page satisfies connectivity.

### 8. `projects/` connectivity

Project pages should link to relevant wiki concepts, raw or processed source files, decisions, open
questions, and important constraints. Update only for explicitly approved project evidence.

### 9. Orphan prevention

During lint, flag pages with no `sources:` entries, no inline `[[raw/processed/...]]` citations, no
outbound `[[wikilinks]]`, or no reference from `wiki/index.md` or another indexed page.

---

## New Clusters and Periodic Audit

New topic clusters will keep emerging as ingest continues. Periodically (and whenever a batch of new
items is classified):

1. Look for keyword patterns that recur across many `wiki/articles/` pages but don't cleanly map to
   any existing `wiki/concepts/` page — that recurrence is the signal a new concept page is warranted.
2. Check for entities crossing a meaningful mention threshold (roughly 3+ articles for normal volume,
   higher for an unusually large batch) that lack a `wiki/entities/` page yet, and create one.
3. Before creating any new concept or entity page, read `wiki/index.md`'s Concepts and Entities
   sections first — a duplicate slug for the same underlying topic under a different name is an easy
   mistake once the vault has any real size.
4. Re-run a lint pass (`tools/lint.py`): valid YAML frontmatter everywhere, no orphan pages, no
   dangling `[[wikilinks]]` without at least a stub.
5. Log findings under a dated heading in `log.md`.
6. Treat this periodic audit as the place taxonomy changes happen (new concepts/entities, stub
   promotions). Routine day-to-day ingest and classification should never casually rewrite a durable
   synthesis page — see "Tooling Layer" below for why that separation matters.

---

## Tooling Layer (gated, versioned maintenance scripts)

A knowledge layer that persists across sessions is only as reliable as the tools that write to it —
and those tools need their own persistence and validation, not just the content they produce. If a
maintenance script (index rebuild, link/section regeneration, lint) ever has to be reconstructed from
memory because its working copy was lost, it can silently reintroduce bugs that pass unnoticed until
a manual spot-check catches them. `tools/` and this section exist to make that failure mode rare and,
when it happens anyway, cheap to recover from.

**Rules:**

1. Never reconstruct a maintenance script from memory in a fresh session. If `tools/` holds a working
   version, read and improve it in place. Only write one from scratch if `tools/` genuinely has no
   equivalent yet.
2. A change to a `tools/` script is only kept if, run against the live vault (or a disposable copy of
   it), it passes the full lint gate: 0 invalid YAML frontmatter, 0 orphan pages, 0 dangling
   `[[wikilinks]]` (excluding documented false positives — see `wiki/patterns/`), and produces the
   same or higher page counts than the prior run. Run it a second time immediately after and confirm
   zero further changes are reported — idempotence is part of the gate, not optional.
3. If a script change fails the gate, discard the change and keep the previous working version — but
   record the failed attempt in `tools/CHANGELOG.md` anyway. The tool can be rolled back at any time;
   what must never be rolled back is the knowledge that a given approach didn't work.
4. Every change to a `tools/` script — accepted or rejected — gets one row in `tools/CHANGELOG.md`:
   date, script name, one-line description, the lint result it produced, and accepted/rejected.
   `log.md` tells the story of what happened to the vault's content; `tools/CHANGELOG.md` is the
   structured record a future session checks before touching a given script, so a known-bad approach
   is never silently retried.
5. Section-regeneration scripts must edit narrowly: rebuild only the specific ground-truth-derived
   section they own (e.g. an entity page's "Articles" list) in place, and must recognize their own
   prior output — including an empty "_None found._" placeholder — as content to replace, not append
   after. Never have a script blindly rewrite a whole concept/entity page; that risks clobbering a
   hand-written intro paragraph.
6. Before writing a new regex, dedup rule, or classifier, check `wiki/patterns/` for a page on the
   same failure mode. Add a new pattern page the first time a gotcha costs real debugging time — do
   not wait for it to recur before documenting it.

See `tools/README.md` for what each script does, and `wiki/patterns/index.md` for the gotchas found
so far.

---

## AI Agent Workflow

### Ingest

When new files are added to `raw/`:

1. Read each new file in `raw/`, skipping files already in `raw/processed/`.
2. Identify core concepts, claims, evidence, entities, and implications. Split any multi-item batch
   into one page per item (see "One item, one page" above) — never bundle.
3. Decide whether each item belongs to an existing `wiki/concepts/` page or warrants flagging for a
   new one at the next periodic audit; check `wiki/index.md` first to avoid a duplicate.
4. Route each item to `wiki/articles/` or `wiki/signals/` per the threshold above.
5. Write frontmatter and inline citations per the templates above.
6. Move processed raw files into `raw/processed/`.
7. Run, from the vault root: `python3 tools/regen_links.py`, then `python3 tools/rebuild_index.py`,
   then `python3 tools/lint.py`. The ingest run is not complete until `lint.py` reports clean — see
   "Tooling Layer" above.
8. Append a terse entry to `log.md`.

If an automated pipeline or separate agent (rather than the session you're in) runs ingest on a
schedule, give it `INGEST-PIPELINE-CONTRACT.md` directly — it's the operational counterpart to this
file written for that use case.

### Query

1. Read `wiki/index.md` to identify relevant pages.
2. Read relevant `wiki/` pages.
3. Answer from compiled knowledge.
4. Cite local wiki page names and underlying `raw/processed/` sources.
5. Use web search only if the wiki lacks coverage or the question requires current external information.
6. If the question reveals a knowledge gap, note it in `log.md`.

### Lint / Maintenance

Run `python3 tools/lint.py` (0 invalid YAML, 0 orphans, 0 dangling links, 0 filename collisions).
Report findings in `log.md` under a dated `## Lint` heading.

### Compile (periodic audit)

See "New Clusters and Periodic Audit" above.

---

## Tone & Style for Wiki Pages

- Use third-person, neutral, encyclopedic style.
- Be concise but not shallow.
- Prefer bullets for lists and prose for explanations.
- Bold key terms on first use.
- Include concrete examples where possible.
- Label uncertainty clearly.
- Do not overfit synthesis to one source if multiple sources disagree.

---

## What Not To Do

- Never delete files from `raw/` or `raw/processed/`.
- Never create duplicate wiki pages; check `wiki/index.md` and merge instead.
- Never add speculation without sourcing or labeling uncertainty.
- Never remove YAML frontmatter.
- Never leave `sources:` empty on an article/signal page.
- Never hand-edit a section a `tools/` script owns (see "Tooling Layer") — regenerate it instead.
- Never bundle a multi-item source batch into a single wiki page.
- Never store API keys, secrets, private credentials, private messages, or sensitive personal data in the vault.
- Never publish a personal vault publicly without first scrubbing private context and source material.

---

## Starter Files

Suggested initial files:

- `wiki/index.md`
- `wiki/patterns/index.md`
- `tools/README.md`, `tools/CHANGELOG.md`
- `projects/index.md`
- `log.md`
- A few starter concept pages for your primary domains

---

## First-Agent Prompt

Use this prompt when onboarding an AI agent:

```text
Read CLAUDE.md in this vault. Confirm the folder structure, naming conventions, wiki page templates,
citation requirements, the one-item-one-page rule, the Tooling Layer rules governing tools/, and the
Ingest / Query / Lint / Compile workflows. Do not modify files until you have confirmed your
understanding.
```
