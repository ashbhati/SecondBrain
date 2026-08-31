#!/usr/bin/env python3
"""Vault-wide lint gate: 0 invalid YAML frontmatter, 0 orphan pages, 0 dangling
[[wikilinks]], 0 filename collisions. Run this before AND after any change to
a tools/ script or a content batch; a change is only kept if this reports
clean (see CLAUDE.md's "Tooling Layer" section).

Uses an Obsidian-accurate link regex (match up to the first literal "]]",
not excluding single brackets) -- see wiki/patterns/wikilink-bracket-matching.md
for why a naive "[^\\]|]+"-style pattern produces false-positive dangling links
on titles containing a literal "[" or "]" (e.g. "[News] ..." or an arXiv-ID
title like "[2604.14228] ...").

Usage: python3 lint.py [VAULT_ROOT]
Exits 0 if clean, 1 if any real issue is found.
"""
import os, re, sys
import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Projects/SecondBrain")
WIKI = os.path.join(ROOT, "wiki")
PROJ = os.path.join(ROOT, "projects")

LINK_RE = re.compile(r'\[\[(.+?)\]\]', re.S)
FM_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)

# Known, reviewed false positives that are not real problems -- documented in
# wiki/patterns/. Add to this list only after confirming (per that pattern
# page's logic) that a flagged item is genuinely not a real link/orphan.
#
# The entries below are a worked example, not vault-specific noise: the
# pattern docs shipped with this template illustrate wikilink syntax using
# literal `[[...]]` inside code spans (real syntax examples, not real links),
# which the Obsidian-accurate regex correctly flags as looking like dangling
# links. That's expected -- see wiki/patterns/wikilink-bracket-matching.md.
KNOWN_FALSE_POSITIVES = {
    ("wiki/patterns/index.md", "link"),
    ("wiki/patterns/index.md", "target"),
    ("wiki/patterns/wikilink-bracket-matching.md", "link"),
    ("wiki/patterns/table-cell-pipe.md", "target"),
    ("wiki/patterns/table-cell-pipe.md", "{slug}"),
}

def collect_files():
    files = []
    for d in ["concepts", "entities", "articles", "signals"]:
        p = os.path.join(WIKI, d)
        if not os.path.isdir(p):
            continue
        for fn in sorted(os.listdir(p)):
            if fn.endswith(".md"):
                files.append(os.path.join(WIKI, d, fn))
    idx = os.path.join(WIKI, "index.md")
    if os.path.isfile(idx):
        files.append(idx)
    patterns_idx = os.path.join(WIKI, "patterns", "index.md")
    if os.path.isfile(patterns_idx):
        files.append(patterns_idx)
    patterns_dir = os.path.join(WIKI, "patterns")
    if os.path.isdir(patterns_dir):
        for fn in sorted(os.listdir(patterns_dir)):
            if fn.endswith(".md") and fn != "index.md":
                files.append(os.path.join(patterns_dir, fn))
    if os.path.isdir(PROJ):
        for fn in sorted(os.listdir(PROJ)):
            if fn.endswith(".md"):
                files.append(os.path.join(PROJ, fn))
    return files

def relpath(p):
    return os.path.relpath(p, ROOT)

def build_valid_slugs():
    valid = set()
    for d in ["concepts", "entities", "articles", "signals"]:
        p = os.path.join(WIKI, d)
        if not os.path.isdir(p):
            continue
        for fn in os.listdir(p):
            if fn.endswith(".md"):
                valid.add(fn[:-3])
    valid.add("index")
    patterns_dir = os.path.join(WIKI, "patterns")
    if os.path.isdir(patterns_dir):
        for fn in os.listdir(patterns_dir):
            if fn.endswith(".md"):
                valid.add(fn[:-3])
                valid.add("patterns/" + fn[:-3])
    if os.path.isdir(PROJ):
        for fn in os.listdir(PROJ):
            if fn.endswith(".md"):
                valid.add(fn[:-3])
                valid.add("projects/" + fn[:-3])
    return valid

def main():
    files = collect_files()
    valid = build_valid_slugs()

    yaml_errors = []
    dangling = {}
    referenced = set()

    for fp in files:
        text = open(fp, encoding="utf-8-sig").read()
        m = FM_RE.match(text)
        if m:
            try:
                yaml.safe_load(m.group(1))
            except Exception as e:
                yaml_errors.append((relpath(fp), str(e)))
        for lm in LINK_RE.finditer(text):
            # Treat a backslash-escaped pipe (used to keep a link's alias
            # separator from being read as a markdown table cell delimiter)
            # as literal content, not an alias separator, when splitting.
            raw_target = lm.group(1)
            unescaped = raw_target.replace("\\|", "|")
            target = unescaped.split("|")[0].strip()
            referenced.add(target)
            if target.startswith("raw/"):
                continue
            if target not in valid and (relpath(fp), target) not in KNOWN_FALSE_POSITIVES:
                dangling.setdefault(relpath(fp), []).append(target)

    def orphans(dirname):
        p = os.path.join(WIKI, dirname)
        if not os.path.isdir(p):
            return []
        return [fn[:-3] for fn in os.listdir(p) if fn.endswith(".md") and fn[:-3] not in referenced]

    orphan_articles = orphans("articles")
    orphan_signals = orphans("signals")
    orphan_concepts = orphans("concepts")
    orphan_entities = orphans("entities")

    # filename collisions across articles+signals (same slug used twice)
    art_slugs = set(fn[:-3] for fn in os.listdir(os.path.join(WIKI, "articles")) if fn.endswith(".md")) if os.path.isdir(os.path.join(WIKI, "articles")) else set()
    sig_slugs = set(fn[:-3] for fn in os.listdir(os.path.join(WIKI, "signals")) if fn.endswith(".md")) if os.path.isdir(os.path.join(WIKI, "signals")) else set()
    collisions = art_slugs & sig_slugs

    ok = True
    print(f"Files scanned: {len(files)}")

    print(f"YAML errors: {len(yaml_errors)}")
    for fp, e in yaml_errors[:20]:
        print("  ", fp, e)
    if yaml_errors:
        ok = False

    print(f"Dangling link files: {len(dangling)}")
    for fp, targets in list(dangling.items())[:20]:
        print("  ", fp, "->", targets)
    if dangling:
        ok = False

    print(f"Orphan articles: {len(orphan_articles)} {orphan_articles[:10]}")
    print(f"Orphan signals: {len(orphan_signals)} {orphan_signals[:10]}")
    print(f"Orphan concepts: {len(orphan_concepts)} {orphan_concepts[:10]}")
    print(f"Orphan entities: {len(orphan_entities)} {orphan_entities[:10]}")
    if orphan_articles or orphan_signals or orphan_concepts or orphan_entities:
        ok = False

    print(f"Filename collisions (article slug == signal slug): {len(collisions)} {sorted(collisions)[:10]}")
    if collisions:
        ok = False

    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
