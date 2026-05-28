---
title: SecondBrain Setup Guide
tags: [setup, replication, obsidian, llm-wiki-pattern, ai-agents]
created: YYYY-MM-DD
updated: YYYY-MM-DD
author: Template
version: 1.0
compatible_agents: [Claude, OpenClaw, Cursor, other markdown-capable AI agents]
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

### The three-folder pattern

- **`raw/`** — immutable source material. Web clips, PDFs, articles, transcripts, and notes land here. Never edit after saving.
- **`wiki/`** — AI-compiled, structured knowledge pages. AI agents write and update these.
- **`_staging/`** — rough drafts, temporary notes, or partially processed material; promote to `wiki/` when ready.

---

## 2. Compatible AI Agents

This system is designed for any AI agent that can read markdown files and operate on local files. Examples include Claude, OpenClaw, Cursor, or other coding/knowledge agents.

### Onboarding any new agent

Start a new agent session with:

```text
Read the file at ~/Projects/SecondBrain/CLAUDE.md and confirm you understand the vault schema, folder structure, naming conventions, wiki page template, and the four operations: Ingest, Query, Lint, and Compile.
```

---

## 3. Prerequisites

| Tool | Purpose | Where |
|------|---------|-------|
| Obsidian | Markdown vault app, backlinks, graph view | obsidian.md |
| Obsidian Web Clipper | Saves articles into `raw/` | Browser extension store |
| AI agent | Reads, compiles, queries, and maintains the wiki | Your preferred AI environment |

No database, server, or embeddings pipeline is required. The vault is just a folder of markdown files.

---

## 4. Folder Structure

```text
~/Projects/
└── SecondBrain/
    ├── raw/
    │   ├── processed/
    │   └── assets/
    ├── wiki/
    │   └── index.md
    ├── projects/
    │   └── index.md
    ├── _staging/
    ├── CLAUDE.md
    └── log.md
```

> **Separation rule**: `SecondBrain/projects/` should contain lightweight project synthesis only: goals, decisions, open questions, source links, and lessons learned. Keep actual code, configs, and artifacts in separate project repositories.

---

## 5. Step-by-Step Setup

### Step 1 — Create folders

```bash
mkdir -p ~/Projects/SecondBrain/raw/processed
mkdir -p ~/Projects/SecondBrain/raw/assets
mkdir -p ~/Projects/SecondBrain/wiki
mkdir -p ~/Projects/SecondBrain/projects
mkdir -p ~/Projects/SecondBrain/_staging
```

### Step 2 — Add `CLAUDE.md`

Copy the template `CLAUDE.md` into the vault root. Customize:

- Owner/team context
- Primary domains
- Preferred output style
- Any security or privacy rules
- Any project-specific pages or categories

### Step 3 — Create `log.md` and indexes

`log.md` tracks every ingest, query, lint, and maintenance operation.

```markdown
## YYYY-MM-DD — [Operation type]

**Operation**: Ingest / Query / Lint / Compile
**Files processed**: [list]
**Wiki pages updated/created**: [list]
**Notes**: [summary]
```

Create `wiki/index.md` as the master catalog of wiki pages, and `projects/index.md` as the project registry.

### Step 4 — Open in Obsidian

1. Open Obsidian.
2. Choose **Open folder as vault**.
3. Select `~/Projects/SecondBrain/`.
4. Let Obsidian index the markdown files.

### Step 5 — Configure Web Clipper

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

### Step 6 — Seed the wiki

Create a few initial wiki pages for your main knowledge domains. Each page must use the wiki page template below.

### Step 7 — Optional scheduled ingest

Ask your AI agent or automation system to run a scheduled ingest:

```text
Set up a scheduled task to ingest raw/ files in my SecondBrain vault every Monday at 8am. The agent should read CLAUDE.md first, process unprocessed files in raw/, update wiki pages, move processed files to raw/processed/, and append a log entry to log.md.
```

Run it once manually first so any permissions or approvals are resolved.

---

## 6. Wiki Page Template

Every wiki page must begin with YAML frontmatter and end with `## Related Pages` followed by `## Sources`.

```yaml
---
title: [Page Title]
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
2. Extract core concepts, claims, evidence, and implications.
3. Update existing wiki pages or create new ones.
4. Add inline citations after significant claims.
5. Update frontmatter `sources:` and `updated:`.
6. Update `wiki/index.md`.
7. Move processed raw files to `raw/processed/`.
8. Append a `log.md` entry.

### Query

1. Read `wiki/index.md` to identify relevant pages.
2. Read relevant wiki pages.
3. Answer from compiled knowledge and cite local wiki/source files.
4. Use web search only if the wiki lacks coverage or the question requires fresh information.
5. If the question exposes a knowledge gap, log it for a future ingest.

### Lint / Maintenance

Flag contradictions, orphan pages, uncited insights, stale content, missing concepts, dead wikilinks, and sources in frontmatter missing from `## Sources`.

### Compile

Periodically consolidate overlapping pages, improve indexes, and turn repeated raw notes into durable concepts.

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
- Do not create duplicate wiki pages; merge instead.
- Do not remove YAML frontmatter.
- Do not write major claims without inline source citations.
- Do not store secrets, credentials, private messages, or sensitive personal data in public/template vaults.
- Do not treat `_staging/` as durable knowledge.

---

## 10. Suggested Starter Pages

- `wiki/index.md`
- `wiki/AI-Memory.md`
- `wiki/Prompt-Engineering.md`
- `wiki/Product-Strategy.md`
- `wiki/Evaluation-Frameworks.md`
- `projects/index.md`

Customize these around your own work and interests.
