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
├── raw/              ← Immutable source material. Never edit these files.
│   ├── assets/       ← Locally downloaded images referenced in raw files
│   └── processed/    ← Raw files moved here after ingest
├── wiki/             ← AI-compiled, structured knowledge pages
│   └── index.md      ← Master index of all wiki pages
├── projects/         ← Project-specific knowledge synthesis pages
│   └── index.md      ← Registry of active/reference projects
├── _staging/         ← Rough notes or drafts; promote to wiki/ when ready
├── CLAUDE.md         ← This file: schema and instructions for AI agents
└── log.md            ← Chronological log of ingests, queries, and maintenance
```

---

## Naming Conventions

### `raw/` files

- Use kebab-case: `gpt-technical-report.md`, `article-ai-labor-market.md`.
- Prefix with source type if useful: `article-`, `paper-`, `book-`, `video-`, `tweet-`.
- Never rename or edit raw files after ingest unless correcting a clearly broken filename.

### `wiki/` files

- Use Title Case with hyphens: `Conversational-Discovery.md`, `Evaluation-Frameworks.md`.
- One concept per page.
- Avoid catch-all pages.
- Every page must have YAML frontmatter.

---

## Wiki Page Template

Every wiki page must start with:

```yaml
---
title: [Page Title]
tags: [tag1, tag2, tag3]
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources:
  - "[[raw/processed/source-filename]]"
related: [Related-Page, Another-Related-Page]
---
```

Then write clean markdown with:

- A one-paragraph TL;DR summary at the top.
- H2 sections for major subtopics.
- `[[wikilinks]]` to other pages.
- Inline source citations using `[[raw/processed/filename]]` after each key claim.
- A `## Related Pages` section.
- A final `## Sources` section with full wikilinks and one-line descriptions.

---

## Knowledge Graph Linking Rules

### 1. Inline source citations are required

After every significant insight, claim, statistic, or concept extracted from a raw file, add an inline wikilink citation:

```markdown
Insight or claim text here. [[raw/processed/source-filename]]
```

### 2. Frontmatter sources are required

The `sources:` field must list every processed file that contributed to the page:

```yaml
sources:
  - "[[raw/processed/source-one]]"
  - "[[raw/processed/source-two]]"
related: [Related-Page]
```

### 3. Sources section is required

Every wiki page must end with:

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

Every wiki page should link to at least two other wiki pages when possible.

Examples:

- “This connects to [[Evaluation-Frameworks]] because...”
- “This is a key pattern in [[Agentic-Workflows]]...”

### 6. `wiki/index.md` connectivity

The master index must link every wiki page by name, include one-line descriptions, and be updated whenever a new page is created or a page gains major new sources.

### 7. `projects/` connectivity

Project pages should link to relevant wiki pages, raw or processed source files, decisions, open questions, and important constraints.

### 8. Orphan prevention

During lint, flag wiki pages that have no `sources:` entries, no inline `[[raw/processed/...]]` citations, no outbound `[[wikilinks]]`, or no reference from `wiki/index.md` or another page.

---

## AI Agent Workflow

### Ingest

When new files are added to `raw/`:

1. Read each new file in `raw/`, skipping files already in `raw/processed/`.
2. Identify core concepts, claims, evidence, and implications.
3. Decide whether each insight belongs on an existing wiki page or a new page.
4. Update or create wiki pages using the required template.
5. Add inline citations after every significant claim.
6. Update frontmatter `sources:` and `updated:`.
7. Update `wiki/index.md`.
8. Move processed raw files into `raw/processed/`.
9. Append an entry to `log.md`.

### Query

When asked a question:

1. Read `wiki/index.md` to identify relevant pages.
2. Read relevant `wiki/` pages.
3. Answer from compiled knowledge.
4. Cite local wiki page names and underlying `raw/processed/` sources.
5. Use web search only if the wiki lacks coverage or the question requires current external information.
6. If the question reveals a knowledge gap, note it in `log.md`.

### Lint / Maintenance

Scan `wiki/` for contradictions, orphans, uncited insights, stale content, missing concepts, dead links, unlinked sources, and invalid YAML frontmatter.

Report findings in `log.md` under a dated `## Lint` heading.

### Compile

Periodically consolidate the knowledge graph:

1. Merge duplicate or overlapping pages.
2. Split oversized pages into clearer concepts.
3. Improve cross-links.
4. Promote durable `_staging/` notes into `wiki/`.
5. Update indexes.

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
- Never create duplicate wiki pages; merge instead.
- Never add speculation without sourcing or labeling uncertainty.
- Never remove YAML frontmatter.
- Never leave `sources:` empty on a page updated via ingest.
- Never store API keys, secrets, private credentials, private messages, or sensitive personal data in the vault.
- Never publish a personal vault publicly without first scrubbing private context and source material.

---

## Starter Files

Suggested initial files:

- `wiki/index.md`
- `projects/index.md`
- `log.md`
- `wiki/AI-Memory.md`
- `wiki/Prompt-Engineering.md`
- `wiki/Product-Strategy.md`
- `wiki/Evaluation-Frameworks.md`

---

## First-Agent Prompt

Use this prompt when onboarding an AI agent:

```text
Read CLAUDE.md in this vault. Confirm the folder structure, naming conventions, wiki page template, citation requirements, and the Ingest / Query / Lint / Compile workflows. Do not modify files until you have confirmed your understanding.
```
