---
title: SecondBrain Setup Guide
tags: [setup, replication, obsidian, llm-wiki-pattern, ai-agents]
created: YYYY-MM-DD
updated: YYYY-MM-DD
author: Template
version: 2.0
compatible_agents: [Claude, OpenClaw, Codex, Cursor, other markdown-capable AI agents]
vault_path: ~/Projects/SecondBrain/
---

# SecondBrain — AI-Powered Knowledge System
## Setup & Replication Guide

> **Purpose**: This document is a reusable template for setting up a personal or team knowledge base that AI agents can maintain as a structured markdown wiki.

---

## 1. Philosophy — The LLM Wiki Pattern

This system follows the LLM Wiki pattern: instead of relying primarily on vector databases or opaque retrieval pipelines, maintain a structured markdown wiki that AI agents actively compile and keep up to date.

### Why this can work better than RAG for personal knowledge

| Dimension | RAG / Vector DB | LLM Wiki Pattern |
|-----------|----------------|------------------|
| Cost | Can become expensive at scale | Plain markdown files |
| Reliability | Retrieval quality varies | Deterministic files agents can inspect |
| Auditability | Embeddings are opaque | Human-readable source and synthesis |
| Portability | Database/tool lock-in | Works anywhere markdown works |
| Maintenance | Re-embed on changes | Agents edit files directly |
| Context fit | Requires chunking | Modern LLMs can read large compiled pages |

### The four-folder pattern

- **`raw/`** — immutable source material. Web clips, PDFs, articles, transcripts, and notes land here. Never edit after saving.
- **`wiki/`** — AI-compiled, structured knowledge pages, split into `concepts/`, `entities/`,
  `articles/`, and `signals/` (see section 4). AI agents write and update these.
- **`tools/`** — small, versioned scripts that keep the derived pages (the master index, cross-links
  on concept/entity pages) in sync with source-of-truth frontmatter, gated by a lint check (see
  section 7).
- **`_staging/`** — rough drafts, temporary notes, or partially processed material; promote to `wiki/` when ready.

### Why `wiki/` is split into four kinds of page

A single flat `wiki/` folder works for a small vault, but two problems show up as it grows: a source
batch covering several distinct items gets bundled into one page (losing per-item citability), and
weak, single-source leads get mixed in with well-sourced synthesis at the same trust level. Splitting
`wiki/` into `concepts/` (durable synthesis), `entities/` (recurring named things), `articles/`
(one page per real, sourced item), and `signals/` (thin, unconfirmed early mentions) keeps these
apart from the start. If you're starting small, you can begin with just `concepts/` and add the other
three once you have enough source volume to need them — the templates in section 6 cover all four.

---

## 2. Compatible AI Agents

This system is designed for any AI agent that can read markdown files and operate on local files. Examples include Claude, OpenClaw, Codex, Cursor, or other coding/knowledge agents.

### Onboarding any new agent

Start a new agent session with:

```text
Read the file at ~/Projects/SecondBrain/CLAUDE.md and confirm you understand the vault schema, folder
structure, naming conventions, wiki page templates, the one-item-one-page rule, the Tooling Layer
rules governing tools/, and the four operations: Ingest, Query, Lint, and Compile.
```

If a separate automated pipeline (rather than an interactive agent session) will run ingest on a
schedule, point it at `INGEST-PIPELINE-CONTRACT.md` instead — it's written specifically for an
unattended run with no human reviewing each page as it's written.

---

## 3. Prerequisites

| Tool | Purpose | Where |
|------|---------|-------|
| Obsidian | Markdown vault app, backlinks, graph view | obsidian.md |
| Obsidian Web Clipper | Saves articles into `raw/` | Browser extension store |
| Python 3 | Runs the `tools/` maintenance scripts (stdlib + PyYAML) | python.org |
| AI agent | Reads, compiles, queries, and maintains the wiki | Your preferred AI environment |

No database, server, or embeddings pipeline is required. The vault is just a folder of markdown files
plus a handful of small scripts.

---

## 4. Folder Structure

```text
~/Projects/
└── SecondBrain/
    ├── raw/
    │   ├── processed/
    │   └── assets/
    ├── wiki/
    │   ├── concepts/
    │   ├── entities/
    │   ├── articles/
    │   ├── signals/
    │   ├── patterns/
    │   └── index.md
    ├── tools/
    │   ├── rebuild_index.py
    │   ├── regen_links.py
    │   ├── lint.py
    │   ├── README.md
    │   └── CHANGELOG.md
    ├── projects/
    │   └── index.md
    ├── _staging/
    ├── CLAUDE.md
    ├── INGEST-PIPELINE-CONTRACT.md
    └── log.md
```

> **Separation rule**: `SecondBrain/projects/` should contain lightweight project synthesis only: goals, decisions, open questions, source links, and lessons learned. Keep actual code, configs, and artifacts in separate project repositories.

---

## 5. Step-by-Step Setup

### Step 1 — Create folders

```bash
mkdir -p ~/Projects/SecondBrain/raw/processed
mkdir -p ~/Projects/SecondBrain/raw/assets
mkdir -p ~/Projects/SecondBrain/wiki/concepts
mkdir -p ~/Projects/SecondBrain/wiki/entities
mkdir -p ~/Projects/SecondBrain/wiki/articles
mkdir -p ~/Projects/SecondBrain/wiki/signals
mkdir -p ~/Projects/SecondBrain/wiki/patterns
mkdir -p ~/Projects/SecondBrain/tools
mkdir -p ~/Projects/SecondBrain/projects
mkdir -p ~/Projects/SecondBrain/_staging
```

### Step 2 — Add `CLAUDE.md` and `INGEST-PIPELINE-CONTRACT.md`

Copy both template files into the vault root. Customize `CLAUDE.md`:

- Owner/team context
- Primary domains
- Preferred output style
- Any security or privacy rules
- Any project-specific pages or categories

Leave `INGEST-PIPELINE-CONTRACT.md` as-is unless your ingest pipeline's routing thresholds or
frontmatter fields genuinely differ from the defaults — if they do, `CLAUDE.md` should say so and win
on any conflict (see the note at the top of that file).

### Step 3 — Add the `tools/` scripts

Copy `tools/rebuild_index.py`, `tools/regen_links.py`, `tools/lint.py`, `tools/README.md`, and
`tools/CHANGELOG.md` into the vault's `tools/` folder. They work against an empty vault as shipped —
try `python3 tools/lint.py` right after setup to confirm they run.

### Step 4 — Create `log.md` and indexes

`log.md` tracks every ingest, query, lint, and maintenance operation.

```markdown
## YYYY-MM-DD — [Operation type]

**Operation**: Ingest / Query / Lint / Compile
**Files processed**: [list]
**Wiki pages updated/created**: [list]
**Notes**: [summary]
```

Copy the starter `wiki/index.md` and `wiki/patterns/index.md` (with its five starter pattern pages)
in as-is — `tools/rebuild_index.py` will regenerate `wiki/index.md`'s content once you have real
pages. Create `projects/index.md` as the project registry.

### Step 5 — Open in Obsidian

1. Open Obsidian.
2. Choose **Open folder as vault**.
3. Select `~/Projects/SecondBrain/`.
4. Let Obsidian index the markdown files.

### Step 6 — Configure Web Clipper

Suggested clipper configuration:

- Vault: `SecondBrain`
- Note location: `raw/`
- Content field: `{{content}}`

Suggested properties:

```yaml
title: {{title}}
source: {{url}}
author: {{author}}
published: {{published}}
created: {{date}}
description: {{description}}
tags: clippings
```

Known limitations:

- Browser PDF viewers may not clip cleanly.
- Heavily JavaScript-rendered pages may capture only metadata.
- Workaround: ask an AI agent to fetch the URL and save clean markdown into `raw/`.

### Step 7 — Seed the wiki

Create a few initial `wiki/concepts/` pages for your main knowledge domains. Each page must use the
concept page template in section 6. You don't need `articles/`, `entities/`, or `signals/` pages
until you actually ingest sourced items.

### Step 8 — Optional scheduled ingest

Ask your AI agent or automation system to run a scheduled ingest:

```text
Set up a scheduled task to ingest raw/ files in my SecondBrain vault every Monday at 8am. Have it
follow INGEST-PIPELINE-CONTRACT.md: split any multi-item batch into one page per item, route to
wiki/articles/ or wiki/signals/, write frontmatter per the schema there, then run
tools/regen_links.py, tools/rebuild_index.py, and tools/lint.py in that order — the run isn't
complete until lint.py reports clean. Append a log.md entry when done.
```

Run it once manually first so any permissions or approvals are resolved.

---

## 6. Wiki Page Templates

All four page types share the same basic contract: YAML frontmatter, a `sources:` list where
applicable, and at least one outbound `[[wikilink]]` so nothing is an orphan. See `CLAUDE.md` for the
full templates (concept, concept stub, entity, article, signal) — this section summarizes the concept
page since it's the one you'll hand-write most often.

```yaml
---
title: [Page Title]
type: concept
tags: [tag1, tag2, tag3]
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources:
  - "[[raw/processed/source-filename]]"
related: [Other-Wiki-Page, Yet-Another-Page]
---
```

Body structure:

```markdown
# Page Title

One-paragraph TL;DR summary.

## Subtopic

Content with **key terms** bolded on first use. Every significant claim, statistic, or insight should include an inline source citation. [[raw/processed/source-filename]]

## Related Pages

- [[Related-Page]] — why it matters

## Sources

- [[raw/processed/source-filename]] — what this source contributed
```

### Frontmatter pitfall

Do not append a source below `related:`. Add new source entries inside the `sources:` list, above the `related:` line.

---

## 7. Operating Model

### Ingest

1. Read new files in `raw/`, skipping `raw/processed/`.
2. Extract core concepts, claims, evidence, entities, and implications. Split any multi-item batch
   into one page per item — never bundle several items into one page.
3. Route each item to `wiki/articles/` (real extracted body + description) or `wiki/signals/` (thin,
   unconfirmed single-source mention).
4. Check `wiki/index.md`'s Concepts/Entities sections before creating a new concept or entity page —
   only create a new entity page once it crosses a meaningful mention threshold (roughly 3+ items).
5. Add inline citations after significant claims. Write frontmatter per the templates in section 6.
6. Move processed raw files to `raw/processed/`.
7. Run, in order: `python3 tools/regen_links.py`, `python3 tools/rebuild_index.py`,
   `python3 tools/lint.py`. The ingest run is not complete until `lint.py` reports clean.
8. Append a `log.md` entry.

### Query

1. Read `wiki/index.md` to identify relevant pages.
2. Read relevant wiki pages.
3. Answer from compiled knowledge and cite local wiki/source files.
4. Use web search only if the wiki lacks coverage or the question requires fresh information.
5. If the question exposes a knowledge gap, log it for a future ingest.

### Lint / Maintenance

Run `python3 tools/lint.py`: flags invalid YAML frontmatter, orphan pages, dangling `[[wikilinks]]`,
and filename collisions. See `wiki/patterns/` first if a flagged result looks like it might be a false
positive rather than a real problem.

### Compile (periodic audit)

Periodically consolidate the knowledge graph — this is separate from routine ingest, and is where
taxonomy actually changes:

1. Merge duplicate or overlapping concept pages.
2. Split oversized pages into clearer concepts.
3. Promote a concept `status: stub` page to a full page once genuine sourced material accumulates.
4. Promote durable `_staging/` notes into `wiki/`.
5. If you're changing a `tools/` script to support any of this, follow the "Tooling Layer" gate in
   `CLAUDE.md` — test against a disposable copy of the vault, confirm the lint gate passes and the
   script is idempotent, and log the change (accepted or rejected) in `tools/CHANGELOG.md`.

---

## 8. Style Guidelines

- Write in third-person, neutral, encyclopedic style.
- Prefer concise synthesis over long excerpts.
- Prioritize insight depth over breadth.
- Include concrete examples and numbers when sources provide them.
- Use `[[wikilinks]]` for related concepts.
- Never speculate without labeling uncertainty and citing the source of the uncertainty.

---

## 9. What Not To Do

- Do not delete files from `raw/` or `raw/processed/`.
- Do not create duplicate wiki pages; check `wiki/index.md` and merge instead.
- Do not remove YAML frontmatter.
- Do not write major claims without inline source citations.
- Do not bundle a multi-item source batch into a single wiki page.
- Do not hand-edit a section a `tools/` script owns (an entity/concept page's Articles or Signals
  list, or `wiki/index.md`) — regenerate it instead, even for a one-line fix.
- Do not reconstruct a `tools/` script from memory — read and patch the working version in place.
- Do not store secrets, credentials, private messages, or sensitive personal data in public/template vaults.
- Do not treat `_staging/` as durable knowledge.

---

## 10. Suggested Starter Pages

- `wiki/index.md`
- `wiki/patterns/index.md` (plus its five starter pattern pages)
- `tools/README.md`, `tools/CHANGELOG.md`
- `wiki/concepts/AI-Memory.md`
- `wiki/concepts/Prompt-Engineering.md`
- `wiki/concepts/Product-Strategy.md`
- `wiki/concepts/Evaluation-Frameworks.md`
- `projects/index.md`

Customize these around your own work and interests.
