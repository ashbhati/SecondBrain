#!/usr/bin/env python3
"""Rebuild wiki/index.md in full from current vault ground truth.

This script always regenerates the ENTIRE file — unlike concept/entity page
regeneration (regen_links.py), which patches only the specific sections it
owns. index.md is meant to be 100% derived from frontmatter, so a full
rewrite is the correct, intended behavior here; any content that should
survive a rebuild (like the "Tooling" and "Projects" sections) must be part
of this script's own template, not preserved from the prior file.

Usage: python3 rebuild_index.py [VAULT_ROOT]
Defaults to ~/Projects/SecondBrain if no argument given; pass an explicit
path when running against a staged/local copy of the vault instead.
"""
import os, re, sys
import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Projects/SecondBrain")
ART_DIR = os.path.join(ROOT, "wiki", "articles")
SIG_DIR = os.path.join(ROOT, "wiki", "signals")
CONCEPT_DIR = os.path.join(ROOT, "wiki", "concepts")
ENTITY_DIR = os.path.join(ROOT, "wiki", "entities")

FM_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)
LINK_RE = re.compile(r'\[\[([^\]|]+)(?:\|[^\]]*)?\]\]')

def read_frontmatter_and_body(path):
    text = open(path, encoding="utf-8-sig").read()
    m = FM_RE.match(text)
    if not m:
        return None, text
    try:
        fm = yaml.safe_load(m.group(1))
    except Exception:
        fm = {}
    return fm, text[m.end():]

def slugs_from_links(items):
    out = []
    for it in items or []:
        mm = LINK_RE.search(it)
        if mm:
            out.append(mm.group(1))
    return out

def first_paragraph(body):
    lines = body.split("\n")
    i = 0
    while i < len(lines) and not lines[i].startswith("# "):
        i += 1
    i += 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    para = []
    while i < len(lines) and lines[i].strip() and not lines[i].startswith("#"):
        para.append(lines[i].strip())
        i += 1
    return " ".join(para)

def short_desc(para, limit=180):
    para = re.sub(r'^\*\*TL;DR:?\*\*\s*', '', para)
    m = re.search(r"^(.{20," + str(limit) + r"}?[.!?])(\s|$)", para)
    if m:
        return m.group(1)
    if len(para) > limit:
        return para[:limit].rsplit(" ", 1)[0] + "..."
    return para

for d in (ART_DIR, SIG_DIR, CONCEPT_DIR, ENTITY_DIR):
    os.makedirs(d, exist_ok=True)

# ---- ground truth counts ----
concept_articles = {}
entity_articles = {}
for fn in sorted(os.listdir(ART_DIR)):
    if not fn.endswith(".md"):
        continue
    slug = fn[:-3]
    fm, _ = read_frontmatter_and_body(os.path.join(ART_DIR, fn))
    if not fm:
        continue
    concepts_here = slugs_from_links(fm.get("concepts"))
    entities_here = slugs_from_links(fm.get("entities"))
    for c in concepts_here:
        concept_articles.setdefault(c, []).append(slug)
    for e in entities_here:
        entity_articles.setdefault(e, []).append(slug)

n_signals = len([f for f in os.listdir(SIG_DIR) if f.endswith(".md")])

# ---- concept table ----
concept_rows = []
for fn in sorted(os.listdir(CONCEPT_DIR)):
    if not fn.endswith(".md"):
        continue
    slug = fn[:-3]
    fm, body = read_frontmatter_and_body(os.path.join(CONCEPT_DIR, fn))
    n_articles = len(concept_articles.get(slug, []))
    if fm and fm.get("status") == "stub":
        ref_count = body.count("\n- [[")
        desc = f"Stub — no synthesized content yet; referenced by {ref_count} page(s)."
    else:
        desc = short_desc(first_paragraph(body))
    concept_rows.append((slug, desc, n_articles))
concept_rows.sort(key=lambda r: r[0])

# ---- entity list ----
entity_rows = []
for fn in sorted(os.listdir(ENTITY_DIR)):
    if not fn.endswith(".md"):
        continue
    slug = fn[:-3]
    fm, body = read_frontmatter_and_body(os.path.join(ENTITY_DIR, fn))
    display = fm.get("title", slug) if fm else slug
    n = len(entity_articles.get(slug, []))
    entity_rows.append((slug, display, n))
entity_rows.sort(key=lambda r: -r[2])

# ---- recent articles ----
art_records = []
for fn in sorted(os.listdir(ART_DIR)):
    if not fn.endswith(".md"):
        continue
    slug = fn[:-3]
    fm, _ = read_frontmatter_and_body(os.path.join(ART_DIR, fn))
    if not fm:
        continue
    published = str(fm.get("published") or fm.get("created") or "")
    title = fm.get("title", slug)
    concepts_here = slugs_from_links(fm.get("concepts"))
    art_records.append((published, slug, title, concepts_here))
art_records.sort(key=lambda r: r[0], reverse=True)
top25 = art_records[:25]

# ---- render ----
lines = []
lines.append("# Wiki Index")
lines.append("")
lines.append("This is the master index for the vault. The wiki follows a layered graph: **concepts** "
              "(durable synthesis pages), **entities** (people, companies, products, or other named "
              "things that recur across sources), **articles** (one page per individual source item), "
              "and **signals** (thin, unconfirmed single-source early mentions). Every article and "
              "signal links back to at least one concept and, where detected, one or more entities, so "
              "the graph stays fully connected without needing to list every leaf page here directly.")
lines.append("")
lines.append(f"_{len(art_records)} article page(s), {len(entity_rows)} entity page(s), "
              f"{len(concept_rows)} concept page(s), {n_signals} signal page(s). Regenerated by "
              f"`tools/rebuild_index.py` — do not hand-edit this file. See `log.md` for the change "
              f"history._")
lines.append("")
lines.append("## Concepts")
lines.append("")
lines.append("| Page | Description | Articles |")
lines.append("|------|-------------|----------|")
for slug, desc, n in concept_rows:
    desc_cell = desc.replace("|", "\\|")
    lines.append(f"| [[{slug}]] | {desc_cell} | {n} |")
lines.append("")
lines.append("## Entities")
lines.append("")
lines.append("_Sorted by article count, most-mentioned first._")
lines.append("")
for slug, display, n in entity_rows:
    # NOTE: rendered as a bullet list, not a table. A [[slug|display]] link's
    # internal "|" collides with a markdown table's own cell delimiter, and
    # escaping it (\|) is not reliably honored by every renderer before the
    # wikilink is resolved -- a bullet list has no such ambiguity at all.
    # See wiki/patterns/table-cell-pipe.md.
    lines.append(f"- [[{slug}|{display}]] — {n} article page(s)")
lines.append("")
lines.append("_Entity pages live in `wiki/entities/`; open any article page above to reach its entity "
              "links, or browse the folder directly — filenames match each entity name._")
lines.append("")
lines.append("## Recent Articles")
lines.append("")
lines.append("_Most recently published article pages (see each concept page above for the full "
              "topic-organized list)._")
lines.append("")
for published, slug, title, concepts_here in top25:
    ctext = ", ".join(f"[[{c}]]" for c in concepts_here) if concepts_here else ""
    lines.append(f"- [[{slug}|{title}]] — {published} — {ctext}")
lines.append("")
lines.append("## Signals (unconfirmed early mentions)")
lines.append("")
lines.append(f"_{n_signals} single-source, unconfirmed early signal(s) live in `wiki/signals/`. These "
              f"are intentionally kept separate from articles above: they carry a headline and a link "
              f"but no verified extraction, so treat them as leads rather than sourced knowledge._")
lines.append("")
lines.append("## Tooling")
lines.append("")
lines.append("- [[patterns/index|Tooling patterns index]] — known maintenance-script gotchas and "
              "workarounds, read before changing anything in `tools/`. See CLAUDE.md's \"Tooling "
              "Layer\" section.")
lines.append("")
lines.append("## Projects")
lines.append("")
lines.append("- [[projects/index|Projects index]]")
lines.append("")

out = "\n".join(lines)
open(os.path.join(ROOT, "wiki", "index.md"), "w", encoding="utf-8").write(out)
print("Wrote wiki/index.md:", len(concept_rows), "concepts,", len(entity_rows), "entities,", len(top25),
      "recent articles,", n_signals, "signals")
