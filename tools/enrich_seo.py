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
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
os.chdir(ROOT)
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))
from stack import OS_MODULES  # noqa: E402
from render_identity import brochure_url  # noqa: E402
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
    desc = _html.unescape(dm.group(1)) if dm else ""

    def patch_ld(m):
        try:
            d = json.loads(m.group(2))
        except Exception:
            return m.group(0)
        if not isinstance(d, dict) or d.get("@type") != "WebSite":
            return m.group(0)
        d["alternateName"] = ["Runix", "Runix Cloud", "AI Unix"]
        d["about"] = {"@id": f"{SITE}/#brand"}
        if desc:
            d["description"] = desc
        d["inLanguage"] = "en"
        return m.group(1) + json.dumps(d, ensure_ascii=False, indent=2) + m.group(3)

    doc = LD_RE.sub(patch_ld, doc)
    if doc != orig:
        p.write_text(doc, encoding="utf-8")
        return True
    return False


def layer_offer_catalog(layer_key, catalog_name):
    items = []
    for m in OS_MODULES.get(layer_key, []):
        if m.get("tier") == "planned":
            continue
        mname = _html.unescape(m["name"]).replace("\u00a0", " ")
        mdesc = _html.unescape(m["desc"])
        items.append({
            "@type": "Offer",
            "itemOffered": {
                "@type": "Service",
                "name": mname,
                "description": mdesc,
                "url": SITE + m["href"],
            },
        })
    return {
        "@type": "OfferCatalog",
        "name": catalog_name,
        "itemListElement": items,
    }


def enrich_entity_and_product_pages():
    changed = 0

    def patch_first_type(path, target_type, mutator):
        nonlocal changed
        p = pathlib.Path(path)
        if not p.exists():
            return
        doc = orig = p.read_text(encoding="utf-8")

        def repl(m):
            try:
                d = json.loads(m.group(2))
            except Exception:
                return m.group(0)
            if not isinstance(d, dict) or d.get("@type") != target_type:
                return m.group(0)
            mutator(d, doc)
            return m.group(1) + json.dumps(d, ensure_ascii=False, indent=2) + m.group(3)

        doc = LD_RE.sub(repl, doc)
        if doc != orig:
            p.write_text(doc, encoding="utf-8")
            changed += 1

    def mut_about(d, _doc):
        d["inLanguage"] = "en"
        d["about"] = {"@id": f"{SITE}/#brand"}
        d["mainEntity"] = [{"@id": f"{SITE}/#org"}, {"@id": f"{SITE}/#org-hk"}]

    def mut_resources(d, _doc):
        d["inLanguage"] = "en"
        d["about"] = [{"@id": f"{SITE}/#org"}, {"@id": f"{SITE}/#org-hk"}]
        d["hasPart"] = [
            {
                "@type": "DigitalDocument",
                "name": "Runix AI Inc — Company Profile (US)",
                "description": "Four-page corporate and technical profile for Runix AI Inc (Wyoming, US, Company No. 2026-002036618), covering the five-layer AI operating system architecture, metered Runix Router scale and USD usage-based billing.",
                "url": brochure_url("Runix-AI-Inc-Company-Profile.pdf"),
                "encodingFormat": "application/pdf",
                "datePublished": "2026-12",
                "inLanguage": "en",
                "publisher": {"@id": f"{SITE}/#org"},
            },
            {
                "@type": "DigitalDocument",
                "name": "Runix Cloud Limited — Company Profile (Hong Kong)",
                "description": "Eight-page corporate and technical profile for Runix Cloud Limited (Hong Kong, BRN 81929192), covering incorporation details, five-layer AI infrastructure architecture, open-source proof and procurement documentation.",
                "url": brochure_url("Runix-Cloud-Limited-Company-Profile.pdf"),
                "encodingFormat": "application/pdf",
                "datePublished": "2026-12",
                "inLanguage": "en",
                "publisher": {"@id": f"{SITE}/#org-hk"},
            },
        ]

    def mut_router(d, doc):
        dm = re.search(r'<meta name="description" content="([^"]*)"', doc)
        if dm:
            d["description"] = _html.unescape(dm.group(1))
        d["inLanguage"] = "en"
        d["alternateName"] = ["Runix LLM Gateway", "Runix Model Gateway", "Runix AI Gateway"]
        d["serviceType"] = ["LLM Gateway", "Runix LLM Gateway", "AI Model Gateway", "OpenAI-Compatible API Router"]
        d["category"] = "AI Infrastructure / Gateway"
        d["brand"] = {"@id": f"{SITE}/#brand"}
        d["termsOfService"] = f"{SITE}/terms"
        d["hasOfferCatalog"] = layer_offer_catalog("gateway", "Layer 04: Runix Unified Gateway")

    def mut_models(d, doc):
        dm = re.search(r'<meta name="description" content="([^"]*)"', doc)
        if dm:
            d["description"] = _html.unescape(dm.group(1))
        d["inLanguage"] = "en"
        d["alternateName"] = ["Runix Model Tiers", "Runix AI Models", "Runix Open-Weight Models"]
        d["serviceType"] = [
            "Foundation Model Routing",
            "Open-Weight Model Fine-Tuning",
            "Single-Tenant LLM Serving",
            "Edge Model Deployment",
        ]
        d["category"] = "AI Infrastructure / Models"
        d["brand"] = {"@id": f"{SITE}/#brand"}
        d["areaServed"] = "Worldwide"
        d["hasOfferCatalog"] = layer_offer_catalog("models", "Layer 03: Runix Model Tiers")

    def mut_fs(d, _doc):
        d.pop("brand", None)
        d["alternateName"] = ["Runix AI File System", "Runix Cache"]
        d["creator"] = {"@id": f"{SITE}/#org"}
        d["softwareRequirements"] = "S3-compatible object storage (AWS S3, GCS, Azure Blob, MinIO)"
        d["featureList"] = [
            "POSIX FUSE mount over S3-compatible object storage",
            "Multi-tier Memory, SSD and HDD distributed cache",
            "Kubernetes CSI driver and Python, Java and Rust SDKs",
            "One-to-one object key mapping with zero bucket lock-in",
            "Built on Apache-2.0 CNCF Sandbox Curvine",
        ]

    def mut_data(d, _doc):
        d["alternateName"] = ["Runix Domain Data", "Runix Data Lake"]
        d["category"] = "AI Infrastructure / Domain Data"
        d["brand"] = {"@id": f"{SITE}/#brand"}
        d["areaServed"] = "Worldwide"
        d["hasOfferCatalog"] = layer_offer_catalog("data", "Layer 02: Runix Domain Data")

    def mut_security(d, doc):
        dm = re.search(r'<meta name="description" content="([^"]*)"', doc)
        if dm:
            d["description"] = _html.unescape(dm.group(1))
        d["inLanguage"] = "en"
        d["about"] = {"@id": f"{SITE}/#brand"}

    def mut_reliability(d, doc):
        dm = re.search(r'<meta name="description" content="([^"]*)"', doc)
        if dm:
            d["description"] = _html.unescape(dm.group(1))
        d["inLanguage"] = "en"
        d["about"] = {"@id": f"{SITE}/#brand"}

    patch_first_type("about.html", "AboutPage", mut_about)
    patch_first_type("resources.html", "CollectionPage", mut_resources)
    patch_first_type("security.html", "WebPage", mut_security)
    patch_first_type("reliability.html", "WebPage", mut_reliability)
    patch_first_type("router.html", "Service", mut_router)
    patch_first_type("models.html", "Service", mut_models)
    patch_first_type("fs.html", "SoftwareApplication", mut_fs)
    patch_first_type("data.html", "Service", mut_data)
    return changed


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
    changed += enrich_entity_and_product_pages()
    if enrich_docs_hub():
        changed += 1
    print(f"enrich seo: {changed} page(s) changed")


if __name__ == "__main__":
    main()
