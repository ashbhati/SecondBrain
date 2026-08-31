# Tools Changelog

Structured, append-only ledger of changes to anything in `tools/`. One row per change attempt,
accepted or rejected — see `CLAUDE.md`'s "Tooling Layer" section for why rejected attempts are logged
too. This is separate from `log.md`, which tells the narrative story of what happened to the vault's
content; this file is the fast, structured record to check before touching a given script again.

| Date | Script | Change | Lint result | Outcome |
|------|--------|--------|-------------|---------|
| YYYY-MM-DD | `example.py` | One-line description of what changed and why. | Lint result (PASS/FAIL, key numbers). | Accepted / Rejected |

_Add one row per future change to any `tools/` script, including ones that fail the gate and get
discarded — the row is what prevents a future session from repeating a known-bad approach._
