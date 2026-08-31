# Log

## YYYY-MM-DD — Initialize

**Operation**: Setup
**Files processed**: None
**Wiki pages updated/created**: `wiki/index.md`, `projects/index.md`
**Notes**: Initialized SecondBrain template vault.

## YYYY-MM-DD — Restructured to v2.0 (concepts/entities/articles/signals split + gated tools/ layer)

**Operation**: Compile / structural update
**Files processed**: None
**Wiki pages updated/created**: `wiki/index.md`, `wiki/patterns/index.md` (+ 5 starter pattern
pages), `tools/README.md`, `tools/CHANGELOG.md`
**Notes**: Split the flat `wiki/` folder into `concepts/`, `entities/`, `articles/`, and `signals/`
so multi-item source batches stop collapsing into a single bundled page, and weak single-source
mentions stay visibly separate from sourced synthesis. Added a gated `tools/` layer
(`rebuild_index.py`, `regen_links.py`, `lint.py`) so the master index and cross-links are regenerated
from frontmatter rather than hand-maintained, plus `CLAUDE.md`'s "Tooling Layer" section governing
changes to those scripts, `wiki/patterns/` documenting gotchas found along the way, and
`INGEST-PIPELINE-CONTRACT.md` for an automated/unattended ingest pipeline. See `CLAUDE.md`,
`INGEST-PIPELINE-CONTRACT.md`, and `tools/README.md` for the full contract.
