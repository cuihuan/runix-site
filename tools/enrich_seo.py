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
from stack import LAYERS, OS_MODULES, PRODUCTS, products_in  # noqa: E402
from docs_shell import GUIDES  # noqa: E402
from render_identity import brochure_url  # noqa: E402
SITE = "https://runixcloud.io"
LD_RE = re.compile(r'(<script type="application/ld\+json">\n?)(\s*\{.*?\})(\n?</script>)', re.S)
# Only operational hands-on quickstarts should carry HowTo JSON-LD.
HOWTO_SLUGS = {"router", "bench", "fs"}

DOC_GUIDE_META = {
    "router": {
        "howto_name": "How to integrate Runix Router (Runix LLM gateway)",
        "proficiency": "Beginner",
        "about": {
            "@type": "Thing",
            "name": "Runix Router",
            "alternateName": "Runix LLM gateway",
            "url": f"{SITE}/router",
        },
        "keywords": "Runix Router, Runix LLM gateway, OpenAI-compatible API gateway, LLM router, model failover, prompt caching, list-price token billing",
    },
    "bench": {
        "howto_name": "How to benchmark an OpenAI-compatible LLM gateway with Runix Bench",
        "proficiency": "Beginner",
        "about": {
            "@type": "Thing",
            "name": "Runix Bench",
            "alternateName": "Runix LLM gateway benchmark",
            "url": f"{SITE}/bench",
        },
        "keywords": "Runix Bench, LLM gateway benchmark, Runix LLM gateway, TTFT, prompt caching probe, OpenAI-compatible gateway testing",
    },
    "models": {
        "howto_name": "How a Runix Models four-tier, fine-tuning and single-tenant serving engagement works",
        "proficiency": "Intermediate",
        "about": {
            "@type": "Thing",
            "name": "Runix Models",
            "alternateName": "Runix Model Tiers",
            "url": f"{SITE}/models",
        },
        "keywords": "Runix Models, foundation models, open-weight model fine-tuning, LoRA, QLoRA, DPO, single-tenant LLM serving, edge small models",
    },
    "data": {
        "howto_name": "How a Runix Data domain dataset engagement runs",
        "proficiency": "Intermediate",
        "about": {
            "@type": "Thing",
            "name": "Runix Data",
            "alternateName": "Runix Domain Data",
            "url": f"{SITE}/data",
        },
        "keywords": "Runix Data, AI training datasets, SPDX training data provenance, fail-closed PII masking, source-level train-eval splits",
    },
    "fs": {
        "howto_name": "How to deploy and mount Runix FS over S3-compatible object storage",
        "proficiency": "Beginner",
        "about": {
            "@type": "Thing",
            "name": "Runix FS",
            "alternateName": "Runix AI File System",
            "url": f"{SITE}/fs",
        },
        "keywords": "Runix FS, AI file system, POSIX FUSE mount, S3 multi-tier cache, Kubernetes CSI driver, Curvine, KV cache offload",
    },
    "pipeline": {
        "howto_name": "How a Runix Pipeline six-stage data preparation engagement runs",
        "proficiency": "Intermediate",
        "about": {
            "@type": "Thing",
            "name": "Runix Pipeline",
            "alternateName": "Runix AI Data Pipeline",
            "url": f"{SITE}/pipeline",
        },
        "keywords": "Runix Pipeline, AI data pipeline, deduplication, fail-closed PII masking, schema extraction, data quality report",
    },
    "code": {
        "howto_name": "How to roll out Runix Code for an engineering team",
        "proficiency": "Intermediate",
        "about": {
            "@type": "Thing",
            "name": "Runix Code",
            "alternateName": "Runix AI Coding Agent",
            "url": f"{SITE}/code",
        },
        "keywords": "Runix Code, AI coding agent, agent harness, reviewable diffs, seat credit budgets, Runix LLM gateway",
    },
    "comic": {
        "howto_name": "How to produce a serialised comic drama with Runix Comic",
        "proficiency": "Beginner",
        "about": {
            "@type": "Thing",
            "name": "Runix Comic",
            "alternateName": "Runix AI Comic Studio",
            "url": f"{SITE}/comic",
        },
        "keywords": "Runix Comic, AI comic drama studio, pre-production storyboard, character consistency, Runix Lab",
    },
}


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


def _clean_text(fragment):
    s = " ".join(_html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())
    s = re.sub(r"\s+([.,;:!?])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    return s


def _trim_sentence(text, limit=265):
    text = text.strip()
    if text.endswith(":"):
        prev = text.rfind(". ")
        if prev >= 60:
            text = text[: prev + 1].strip()
        else:
            text = text[:-1].rstrip() + "."
    if len(text) <= limit:
        return text
    cut = text[:limit]
    m = list(re.finditer(r"[.!?](?:\s|$)", cut))
    if m and m[-1].end() >= 80:
        return cut[: m[-1].end()].strip()
    return cut.rsplit(" ", 1)[0].rstrip(" ,;:") + "."


def extract_doc_steps(doc, url):
    art = re.search(r'<article\b[^>]*>(.*?)</article>', doc, re.S)
    if not art:
        return []
    body = art.group(1)
    # Stop before closing callout / sibling navigation
    for marker in ('<div class="callout"', '<nav class="doc-next"'):
        idx = body.find(marker)
        if idx >= 0:
            body = body[:idx]
    headings = list(re.finditer(r'<h2\b[^>]*id="([^"]+)"[^>]*>(.*?)</h2>', body, re.S))
    steps = []
    for i, m in enumerate(headings):
        anchor = m.group(1)
        name = _clean_text(m.group(2))
        sec_end = headings[i + 1].start() if i + 1 < len(headings) else len(body)
        chunk = body[m.end() : sec_end]
        chunk = re.sub(r"<(pre|script|style|nav)\b.*?</\1>", " ", chunk, flags=re.S)
        # Prefer the first substantive paragraph or list in document order
        first_p = re.search(r"<p\b[^>]*>(.*?)</p>", chunk, re.S)
        first_ul = re.search(r"<ul\b[^>]*>(.*?)</ul>", chunk, re.S)
        summary = ""
        if first_p and (not first_ul or first_p.start() < first_ul.start()):
            summary = _clean_text(first_p.group(1))
        elif first_ul:
            lis = [_clean_text(li) for li in re.findall(r"<li\b[^>]*>(.*?)</li>", first_ul.group(1), re.S)]
            summary = " ".join(x for x in lis[:2] if x)
        elif first_p:
            summary = _clean_text(first_p.group(1))
        if not summary:
            summary = _clean_text(chunk)
        summary = _trim_sentence(summary, limit=265)
        if name and summary:
            steps.append({
                "@type": "HowToStep",
                "position": len(steps) + 1,
                "name": name,
                "text": summary,
                "url": f"{url}#{anchor}",
            })
    return steps


def enrich_doc_guide(path):
    p = pathlib.Path(path)
    doc = orig = p.read_text(encoding="utf-8")
    url = canonical_of(doc, path)
    wc = article_word_count(doc)
    slug = p.stem
    meta = DOC_GUIDE_META.get(slug)
    dm = re.search(r'<meta name="description" content="([^"]*)"', doc)
    desc = _html.unescape(dm.group(1)) if dm else ""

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
        d["isPartOf"] = {"@id": f"{SITE}/docs/#collection"}
        if meta:
            d["proficiencyLevel"] = meta["proficiency"]
            d["about"] = meta["about"]
            d["keywords"] = meta["keywords"]
        return m.group(1) + json.dumps(d, ensure_ascii=False, indent=2) + m.group(3)

    doc = LD_RE.sub(patch_ld, doc)

    steps = extract_doc_steps(doc, url)
    if slug in HOWTO_SLUGS and meta and steps:
        howto = {
            "@context": "https://schema.org",
            "@type": "HowTo",
            "name": meta["howto_name"],
            "description": desc,
            "url": url,
            "inLanguage": "en",
            "publisher": {"@id": f"{SITE}/#org"},
            "step": steps,
        }
        howto_block = '<script type="application/ld+json">\n' + json.dumps(howto, ensure_ascii=False, indent=2) + "\n</script>\n"
        found_howto = False

        def patch_howto(m):
            nonlocal found_howto
            try:
                d = json.loads(m.group(2))
            except Exception:
                return m.group(0)
            if isinstance(d, dict) and d.get("@type") == "HowTo":
                found_howto = True
                return m.group(1) + json.dumps(howto, ensure_ascii=False, indent=2) + m.group(3)
            return m.group(0)

        doc = LD_RE.sub(patch_howto, doc)
        if not found_howto:
            # Insert right after the TechArticle JSON-LD block
            for m in LD_RE.finditer(doc):
                try:
                    d = json.loads(m.group(2))
                except Exception:
                    continue
                if isinstance(d, dict) and d.get("@type") == "TechArticle":
                    ins = m.end()
                    if doc[ins : ins + 1] == "\n":
                        ins += 1
                    doc = doc[:ins] + howto_block + doc[ins:]
                    break
    else:
        def strip_howto(m):
            try:
                d = json.loads(m.group(2))
            except Exception:
                return m.group(0)
            if isinstance(d, dict) and d.get("@type") == "HowTo":
                return ""
            return m.group(0)

        doc = LD_RE.sub(strip_howto, doc)
        doc = re.sub(r"\n{2,}(?=<script type=\"application/ld\+json\">)", "\n", doc)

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
    desc = _html.unescape(dm.group(1)) if dm else ""
    guide_items = []
    pos = 0
    for key, _num, _name, _role in LAYERS:
        for pk in products_in(key):
            href, gname = GUIDES[pk]
            pname = PRODUCTS[pk][2]
            pos += 1
            guide_items.append({
                "@type": "ListItem",
                "position": pos,
                "name": f"{pname}: {gname}",
                "url": f"{SITE}{href}",
            })
    col = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "@id": f"{SITE}/docs/#collection",
        "name": "Runix Lab Documentation",
        "description": desc,
        "url": f"{SITE}/docs/",
        "inLanguage": "en",
        "isPartOf": {"@id": f"{SITE}/#website"},
        "publisher": {"@id": f"{SITE}/#org"},
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(guide_items),
            "itemListElement": guide_items,
        },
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
