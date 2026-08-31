#!/usr/bin/env python3
"""Regenerate ground-truth-derived Articles/Signals sections on every concept and
entity page from current article/signal frontmatter. Patches only the specific
section it owns on each page (never a blind full-file rewrite), and recognizes
its own prior output -- including an empty "_None found._" placeholder -- as
content to replace, so re-running this script is idempotent.

Per CLAUDE.md's "Tooling Layer" rules: read and patch this file in place rather
than reconstructing it from memory. A prior rewrite-from-memory of a script like
this one is exactly the kind of incident wiki/patterns/ and tools/CHANGELOG.md
exist to make visible and avoid repeating -- see wiki/patterns/index.md.

Usage: python3 regen_links.py [VAULT_ROOT]
"""
import os, re, json, sys
import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Projects/SecondBrain")
ART_DIR = os.path.join(ROOT, "wiki", "articles")
SIG_DIR = os.path.join(ROOT, "wiki", "signals")
CONCEPT_DIR = os.path.join(ROOT, "wiki", "concepts")
ENTITY_DIR = os.path.join(ROOT, "wiki", "entities")

FM_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)
LINK_RE = re.compile(r'\[\[([^\]|]+)(?:\|[^\]]*)?\]\]')

def read_frontmatter(path):
    text = open(path, encoding="utf-8-sig").read()
    m = FM_RE.match(text)
    if not m:
        return None
    try:
        return yaml.safe_load(m.group(1))
    except Exception as e:
        print("YAML ERROR", path, e)
        return None

def slugs_from_links(items):
    out = []
    for it in items or []:
        mm = LINK_RE.search(it)
        if mm:
            out.append(mm.group(1))
    return out

for d in (ART_DIR, SIG_DIR, CONCEPT_DIR, ENTITY_DIR):
    os.makedirs(d, exist_ok=True)

concept_articles = {}
entity_articles = {}
for fn in sorted(os.listdir(ART_DIR)):
    if not fn.endswith(".md"):
        continue
    slug = fn[:-3]
    fm = read_frontmatter(os.path.join(ART_DIR, fn))
    if not fm:
        continue
    title = fm.get("title", slug)
    published = fm.get("published") or fm.get("created") or ""
    domain = fm.get("source_domain", "")
    rec = {"slug": slug, "title": title, "date": str(published), "domain": domain}
    for c in slugs_from_links(fm.get("concepts")):
        concept_articles.setdefault(c, []).append(rec)
    for e in slugs_from_links(fm.get("entities")):
        entity_articles.setdefault(e, []).append(rec)

concept_signals = {}
entity_signals = {}
for fn in sorted(os.listdir(SIG_DIR)):
    if not fn.endswith(".md"):
        continue
    slug = fn[:-3]
    fm = read_frontmatter(os.path.join(SIG_DIR, fn))
    if not fm:
        continue
    title = fm.get("title", slug)
    created = fm.get("created", "")
    rec = {"slug": slug, "title": title, "date": str(created)}
    for c in slugs_from_links(fm.get("concepts")):
        concept_signals.setdefault(c, []).append(rec)
    for e in slugs_from_links(fm.get("entities")):
        entity_signals.setdefault(e, []).append(rec)

def sort_recs(recs):
    return sorted(recs, key=lambda r: r["date"], reverse=True)

def bullet_article(r):
    return f"- [[{r['slug']}|{r['title']}]] — {r['date']} — {r['domain']}"

def bullet_signal(r):
    return f"- [[{r['slug']}|{r['title']}]]"

def replace_section(text, heading_line_regex, body_builder, n=0):
    m = re.search(heading_line_regex, text, re.M)
    if not m:
        return text, False
    start = m.end()
    nxt = re.search(r"\n## ", text[start:])
    end = start + nxt.start() if nxt else len(text)
    section = text[start:end]
    # Recognize EITHER an existing bullet list OR our own empty-state
    # placeholder as "prior content to replace" -- missing the placeholder
    # case causes duplicate "_None found._" lines on every re-run.
    bm = re.search(r"\n(?:- \[\[|_None found\._)", section)
    if bm:
        pre = section[:bm.start()+1]
    else:
        pre = section.rstrip("\n") + "\n\n"
    body = "\n".join(body_builder()) if n else "_None found._"
    new_full_section = pre + body + "\n"
    return text[:start] + new_full_section + text[end:], True

report = []

for fn in sorted(os.listdir(CONCEPT_DIR)):
    if not fn.endswith(".md"):
        continue
    slug = fn[:-3]
    path = os.path.join(CONCEPT_DIR, fn)
    text = open(path, encoding="utf-8").read()
    changed = False

    if "## Articles (auto-linked)" in text:
        recs = sort_recs(concept_articles.get(slug, []))
        n = len(recs)
        def build(recs=recs):
            return [bullet_article(r) for r in recs]
        text2, found = replace_section(text, r"^## Articles \(auto-linked\)\n", build, n=n)
        cm = re.search(r"_(\d+)([^\n]*article page[^\n]*)_", text2)
        if cm and int(cm.group(1)) != n:
            text2 = text2[:cm.start()] + f"_{n}{cm.group(2)}_" + text2[cm.end():]
        if text2 != text:
            text = text2
            changed = True

    if "## Signals (unconfirmed early mentions)" in text:
        recs = sort_recs(concept_signals.get(slug, []))
        n = len(recs)
        def build(recs=recs):
            return [bullet_signal(r) for r in recs]
        text2, found = replace_section(text, r"^## Signals \(unconfirmed early mentions\)\n", build, n=n)
        cm = re.search(r"_(\d+)([^\n]*signal\(s\)[^\n]*)_", text2)
        if cm and int(cm.group(1)) != n:
            text2 = text2[:cm.start()] + f"_{n}{cm.group(2)}_" + text2[cm.end():]
        if text2 != text:
            text = text2
            changed = True

    if changed:
        open(path, "w", encoding="utf-8").write(text)
        report.append(("concept", slug, len(concept_articles.get(slug, [])), len(concept_signals.get(slug, []))))

for fn in sorted(os.listdir(ENTITY_DIR)):
    if not fn.endswith(".md"):
        continue
    slug = fn[:-3]
    path = os.path.join(ENTITY_DIR, fn)
    text = open(path, encoding="utf-8").read()
    changed = False

    recs = sort_recs(entity_articles.get(slug, []))
    n = len(recs)
    if "## Articles\n" in text or re.search(r"^## Articles$", text, re.M):
        def build(recs=recs):
            return [bullet_article(r) for r in recs]
        text2, found = replace_section(text, r"^## Articles\n", build, n=n)
        if text2 != text:
            text = text2
            changed = True
        cm = re.search(r"(is mentioned in )(\d+)( article page\(s\))", text)
        if cm and int(cm.group(2)) != n:
            text = text[:cm.start()] + cm.group(1) + str(n) + cm.group(3) + text[cm.end():]
            changed = True

    if "## Signals (unconfirmed early mentions)" in text:
        srecs = sort_recs(entity_signals.get(slug, []))
        sn = len(srecs)
        def build(recs=srecs):
            return [bullet_signal(r) for r in recs]
        text2, found = replace_section(text, r"^## Signals \(unconfirmed early mentions\)\n", build, n=sn)
        if text2 != text:
            text = text2
            changed = True

    if changed:
        open(path, "w", encoding="utf-8").write(text)
        report.append(("entity", slug, n, len(entity_signals.get(slug, []))))

print(json.dumps(report, indent=1, ensure_ascii=False))
print("TOTAL changed:", len(report))
