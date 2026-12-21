#!/usr/bin/env python3
"""Enrich semantic HTML and JSON-LD structured data across the site.

What this keeps consistent (idempotent, checked by tools/check_idempotent.sh):
  1. Every published blog post wraps its visible publication date in a
     semantic <time datetime="YYYY-MM-DD"> element matching Article.datePublished.
  2. Every blog Article JSON-LD carries url, inLanguage ("en"), articleSection
     (from article:tag) and exact body wordCount.
  3. Every docs TechArticle JSON-LD carries url, inLanguage ("en") and wordCount.
  4. The home page WebSite JSON-LD carries description and inLanguage ("en").
  5. The docs hub (/docs/) carries CollectionPage JSON-LD listing the guides.

Run from the site root: python3 tools/enrich_seo.py
"""
import glob
import html as _html
import json
import os
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
os.chdir(ROOT)
SITE = "https://runixcloud.io"
LD_RE = re.compile(r'(<script type="application/ld\+json">\n?)(\s*\{.*?\})(\n?</script>)', re.S)


def article_word_count(doc):
    m = re.search(r'<article\b[^>]*>(.*?)</article>', doc, re.S)
    if not m:
        return None
    body = m.group(1)
    body = re.sub(r"<aside\b.*?</aside>", " ", body, flags=re.S)
    body = re.sub(r"<nav\b.*?</nav>", " ", body, flags=re.S)
    body = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", " ", body, flags=re.S)
    text = _html.unescape(re.sub(r"<[^>]+>", " ", body))
    return len(text.split())


def canonical_of(doc, path):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', doc)
    if m:
        return m.group(1)
    slug = path[:-5]
    if slug == "index":
        return SITE + "/"
    if slug.endswith("/index"):
        return f"{SITE}/{slug[:-5]}"
    return f"{SITE}/{slug}"


def enrich_blog(path):
    p = pathlib.Path(path)
    doc = orig = p.read_text(encoding="utf-8")
    url = canonical_of(doc, path)
    wc = article_word_count(doc)
    tag_m = re.search(r'<meta property="article:tag" content="([^"]*)"', doc)
    section = tag_m.group(1).strip() if tag_m else None
    iso_pub = None

    def patch_ld(m):
        nonlocal iso_pub
        try:
            d = json.loads(m.group(2))
        except Exception:
            return m.group(0)
        if not isinstance(d, dict) or d.get("@type") != "Article":
            return m.group(0)
        iso_pub = (d.get("datePublished") or "")[:10]
        d["url"] = url
        d["inLanguage"] = "en"
        if section:
            d["articleSection"] = section
        if wc:
            d["wordCount"] = wc
        return m.group(1) + json.dumps(d, ensure_ascii=False, indent=2) + m.group(3)

    doc = LD_RE.sub(patch_ld, doc)

    if iso_pub and re.fullmatch(r"\d{4}-\d{2}-\d{2}", iso_pub):
        doc = re.sub(
            r'(<div class="post-meta"><span class="cat">[^<]*</span><span>)(?!<time\b)([^<]+)(</span>)',
            lambda m: f'{m.group(1)}<time datetime="{iso_pub}">{m.group(2)}</time>{m.group(3)}',
            doc,
            count=1,
        )

    if doc != orig:
        p.write_text(doc, encoding="utf-8")
        return True
    return False


def enrich_doc_guide(path):
    p = pathlib.Path(path)
    doc = orig = p.read_text(encoding="utf-8")
    url = canonical_of(doc, path)
    wc = article_word_count(doc)

    def patch_ld(m):
        try:
            d = json.loads(m.group(2))
        except Exception:
            return m.group(0)
        if not isinstance(d, dict) or d.get("@type") != "TechArticle":
            return m.group(0)
        d["url"] = url
        d["inLanguage"] = "en"
        if wc:
            d["wordCount"] = wc
        return m.group(1) + json.dumps(d, ensure_ascii=False, indent=2) + m.group(3)

    doc = LD_RE.sub(patch_ld, doc)
    if doc != orig:
        p.write_text(doc, encoding="utf-8")
        return True
    return False


def enrich_home():
    p = pathlib.Path("index.html")
    doc = orig = p.read_text(encoding="utf-8")
    dm = re.search(r'<meta name="description" content="([^"]*)"', doc)
    desc = dm.group(1) if dm else ""

    def patch_ld(m):
        try:
            d = json.loads(m.group(2))
        except Exception:
            return m.group(0)
        if not isinstance(d, dict) or d.get("@type") != "WebSite":
            return m.group(0)
        if desc:
            d["description"] = desc
        d["inLanguage"] = "en"
        return m.group(1) + json.dumps(d, ensure_ascii=False, indent=2) + m.group(3)

    doc = LD_RE.sub(patch_ld, doc)
    if doc != orig:
        p.write_text(doc, encoding="utf-8")
        return True
    return False


def enrich_docs_hub():
    p = pathlib.Path("docs/index.html")
    doc = orig = p.read_text(encoding="utf-8")
    dm = re.search(r'<meta name="description" content="([^"]*)"', doc)
    desc = dm.group(1) if dm else ""
    col = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Runix Lab Documentation",
        "description": desc,
        "url": f"{SITE}/docs/",
        "inLanguage": "en",
        "isPartOf": {"@id": f"{SITE}/#website"},
        "publisher": {"@id": f"{SITE}/#org"},
    }
    col_block = '<script type="application/ld+json">\n' + json.dumps(col, ensure_ascii=False, indent=2) + "\n</script>\n"

    found = False
    def patch_ld(m):
        nonlocal found
        try:
            d = json.loads(m.group(2))
        except Exception:
            return m.group(0)
        if isinstance(d, dict) and d.get("@type") == "CollectionPage":
            found = True
            return m.group(1) + json.dumps(col, ensure_ascii=False, indent=2) + m.group(3)
        return m.group(0)

    doc = LD_RE.sub(patch_ld, doc)
    if not found:
        first_ld = LD_RE.search(doc)
        if first_ld:
            doc = doc[: first_ld.start()] + col_block + doc[first_ld.start() :]

    if doc != orig:
        p.write_text(doc, encoding="utf-8")
        return True
    return False


def main():
    changed = 0
    for path in sorted(glob.glob("blog/*.html")):
        if os.path.basename(path).startswith("_") or path.endswith("index.html"):
            continue
        if enrich_blog(path):
            changed += 1
    for path in sorted(glob.glob("docs/*.html")):
        if os.path.basename(path).startswith("_") or path.endswith("index.html"):
            continue
        if enrich_doc_guide(path):
            changed += 1
    if enrich_home():
        changed += 1
    if enrich_docs_hub():
        changed += 1
    print(f"enrich seo: {changed} page(s) changed")


if __name__ == "__main__":
    main()
