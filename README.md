# SecondBrain

A portable template for an AI-maintained markdown knowledge base using the LLM Wiki pattern.

The core idea: keep source material in `raw/`, let AI agents compile durable insights into `wiki/`, and preserve everything as plain Markdown so the system stays portable, auditable, and easy to inspect.

## What's included

- `SecondBrain-Setup-Guide.md` — setup and replication guide
- `CLAUDE.md` — agent schema/instructions for maintaining the vault
- `.gitignore` — ignores local Obsidian/cache artifacts

## Quick start

1. Copy this repository or use it as a template.
2. Create/open it as an Obsidian vault.
3. Customize `CLAUDE.md` with your own context, domains, and rules.
4. Add source files to `raw/`.
5. Ask your AI agent to read `CLAUDE.md` before ingesting or querying.

## Folder pattern

```text
SecondBrain/
├── raw/              # Immutable source material
│   ├── processed/    # Source files after ingest
│   └── assets/       # Images and attachments
├── wiki/             # AI-compiled knowledge pages
├── projects/         # Lightweight project synthesis notes
├── _staging/         # Drafts and rough notes
├── CLAUDE.md         # AI agent schema
└── log.md            # Chronological operations log
```

This repository intentionally contains no personal knowledge base content.
