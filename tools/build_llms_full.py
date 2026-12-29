#!/usr/bin/env python3
"""Generate /llms-full.txt for AI search engines and citation-oriented assistants.

While /llms.txt is a compact directory, /llms-full.txt provides a single
structured, fact-dense reference compiled directly from the live pages:
both operating legal entities, the five-layer product stack and statuses,
pricing overview, documentation index, full FAQ Q&As, glossary definitions,
and all published engineering posts.

Everything is extracted from the site's own HTML and config so /llms-full.txt
never drifts from what the pages say. Idempotent. Run from the site root:

    python3 tools/build_llms_full.py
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
sys.path.insert(0, str(ROOT / "tools"))

from stack import LAYERS, PRODUCTS, QUALIFIER, SITES, OS_MODULES, OS_BLUEPRINT, products_in  # noqa: E402
from render_identity import read_config, split_us_address, build_stack_offer_catalog, brochure_url  # noqa: E402
from solutions import SOLUTIONS  # noqa: E402
from i18n import CN_PATHS  # noqa: E402

SITE = "https://runixcloud.io"


def strip_tags(s):
    return " ".join(_html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def extract_faqs(path):
    doc = pathlib.Path(path).read_text(encoding="utf-8")
    out = []
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', doc, re.S):
        try:
            d = json.loads(blk)
        except Exception:
            continue
        if isinstance(d, dict) and d.get("@type") == "FAQPage":
            for q in d.get("mainEntity", []):
                name = (q.get("name") or "").strip()
                ans = ((q.get("acceptedAnswer") or {}).get("text") or "").strip()
                if name and ans:
                    out.append((name, ans))
    return out


def extract_glossary():
    doc = pathlib.Path("glossary.html").read_text(encoding="utf-8")
    out = []
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', doc, re.S):
        try:
            d = json.loads(blk)
        except Exception:
            continue
        if isinstance(d, dict) and d.get("@type") == "DefinedTermSet":
            for t in d.get("hasDefinedTerm", []):
                name = (t.get("name") or "").strip()
                desc = (t.get("description") or "").strip()
                url = (t.get("url") or "").strip()
                if name and desc:
                    out.append((name, desc, url))
    return out


def extract_docs():
    out = []
    for path in sorted(glob.glob("docs/*.html")):
        if os.path.basename(path).startswith("_") or path.endswith("index.html"):
            continue
        doc = pathlib.Path(path).read_text(encoding="utf-8")
        tm = re.search(r"<title>(.*?)</title>", doc, re.S)
        dm = re.search(r'<meta name="description" content="([^"]*)"', doc)
        title = strip_tags(tm.group(1)) if tm else path
        desc = _html.unescape(dm.group(1)) if dm else ""
        url = f"{SITE}/{path[:-5]}"
        out.append((title, url, desc))
    return out


def extract_posts():
    posts = []
    for path in sorted(glob.glob("blog/*.html")):
        if os.path.basename(path).startswith("_") or path.endswith("index.html"):
            continue
        doc = pathlib.Path(path).read_text(encoding="utf-8")
        tag_m = re.search(r'<meta property="article:tag" content="([^"]*)"', doc)
        layer = tag_m.group(1).strip() if tag_m else "Engineering"
        for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', doc, re.S):
            try:
                d = json.loads(blk)
            except Exception:
                continue
            if isinstance(d, dict) and d.get("@type") == "Article":
                posts.append({
                    "title": (d.get("headline") or "").strip(),
                    "url": f"{SITE}/{path[:-5]}",
                    "desc": " ".join((d.get("description") or "").split()),
                    "date": (d.get("datePublished") or "")[:10],
                    "layer": layer,
                })
                break
    posts.sort(key=lambda p: (p["date"], p["title"]), reverse=True)
    return posts


def build():
    cfg = read_config()
    hk = cfg.get("hk") or {}
    lines = [
        "# Runix Lab — Complete Reference (llms-full.txt)",
        "",
        "> Canonical site: https://runixcloud.io (English) · https://runixcloud.io/zh/ (Chinese)",
        "> Compact index: https://runixcloud.io/llms.txt",
        "> Chinese AI index: https://runixcloud.io/zh/llms.txt",
        "> Machine-readable entity graph (JSON-LD): https://runixcloud.io/entity.json",
        "> Official Company Profile PDFs: https://runixcloud.io/resources",
        "> Sitemaps: https://runixcloud.io/sitemap.xml (English) · https://runixcloud.io/sitemap-zh.xml (Chinese)",
        "> Companion open course (AI for Science): https://ai4s.runixcloud.io/ · https://ai4s.runixcloud.io/en/ · https://ai4s.runixcloud.io/llms.txt",
        "> RSS feed: https://runixcloud.io/feed.xml",
        "",
        "Runix Lab (brand: Runix / Runix Cloud; motto: Rebuild AI Unix) is an AI-native",
        "infrastructure company rebuilding the enterprise AI stack as one composable",
        "five-layer operating system: Layer 05 Agents (six peer domain agents: Code,",
        "Science, Robotics, Industry, Finance, Legal, plus Runix Comic), Layer 04 Gateway",
        "(Model Gateway / Runix Router, Benchmark Gateway / Runix Bench, Sandbox Gateway,",
        "Data Gateway), Layer 03 Models (Foundation, Open-Weight, Domain and Edge Models),",
        "Layer 02 Data (six domain datasets plus Data Lake and Data Pipeline), and Layer 01",
        "Infrastructure (Runix FS, Runix Cache, Runix Sandbox, Runix Multi-FS, Runix Payment",
        "and planned Runix CDN). Agents write, test and operate most engineering under human",
        "review.",
        "",
        "## Operating Legal Entities",
        "",
        "Runix Lab operates through two independent legal entities (not parent/subsidiary).",
        "Contracts, order forms, invoices and accounts are kept separate per entity, and your",
        "order form specifies which entity you contract with.",
        "",
        f"- **United States**: {cfg['legalCompanyName']}, incorporated in {cfg['registrationJurisdiction']} (July 21, 2026)",
        f"  - Company No.: {cfg['registrationNumber']}",
        f"  - Registered office: {cfg['businessAddress']}",
        f"  - Phone: {cfg['businessPhone']}",
        f"  - Support email: {cfg['supportEmail']}",
        f"  - Official Company Profile PDF (4 pages, Dec 2026): {brochure_url('Runix-AI-Inc-Company-Profile.pdf')}",
    ]
    if hk.get("legalCompanyName"):
        lines += [
            f"- **Hong Kong**: {hk['legalCompanyName']}, incorporated in {hk['registrationJurisdiction']} (December 11, 2026)",
            f"  - Business Registration Number (BRN): {hk['registrationNumber']}",
            f"  - Registered office: {hk['businessAddress']}",
            f"  - Contact email: {hk['contactEmail']}",
            f"  - Official Company Profile PDF (8 pages, Dec 2026): {brochure_url('Runix-Cloud-Limited-Company-Profile.pdf')}",
        ]

    lines += [
        "",
        "## Verified Operational & Open-Source Proof",
        "",
        "- **Metered Platform Scale**: 7,187,404 successful metered API requests recorded by Runix Router over nine consecutive days (November 19-27, 2026, UTC+8; daily average 798,600; single-day peak 1,387,292 on November 25, 2026). Disclosure: this snapshot reflects Runix Router platform activity prior to Runix Cloud Limited's December 11, 2026 incorporation and is not presented as Hong Kong company sales.",
        "- **Public GitHub Organization & Repositories**: https://github.com/Runix-lab (org), https://github.com/Runix-lab/runix-fs (Apache 2.0, built on CNCF Sandbox Curvine), https://github.com/Runix-lab/ai4s-for-programmers (CC BY-SA 4.0 / MIT, live at https://ai4s.runixcloud.io/). Independent founder-maintained community benchmarks and lists (strict editorial firewall; no vendor money; Runix Router excluded from rankings): https://github.com/cuihuan/llm-gateway-bench (MIT, canonical https://cuihuan.github.io/llm-gateway-bench/), https://github.com/cuihuan/awesome-ai-gateway (CC0).",
        "- **Explicit Non-Claims**: Runix Lab does not claim SOC 2, ISO 27001 or PCI-DSS certifications, does not publish uncontracted uptime percentages or latency guarantees, and does not sell GPUs or raw cloud compute.",
    ]

    lines += [
        "",
        "## Five-Layer Product Stack",
        "",
        "Statuses below are literal and match tools/stack.py.",
        "",
    ]
    for key, num, name, role in LAYERS:
        lines.append(f"### Layer {num:02d}: {name} ({_html.unescape(role)})")
        for m in OS_MODULES.get(key, []):
            mname = _html.unescape(m["name"]).replace("\u00a0", " ")
            mdesc = _html.unescape(m["desc"])
            lines.append(f"- **{mname}** [{m['tier_label']}]: {mdesc} {SITE}{m['href']}")
        bp_name, bp_desc = OS_BLUEPRINT[key]
        lines.append(f"- *OS Blueprint (Planned) / {_html.unescape(bp_name)}*: {_html.unescape(bp_desc)}")
        for pk in products_in(key):
            _page, href, pname, desc, _layer, status, _tag = PRODUCTS[pk]
            qual = QUALIFIER.get(pk, "")
            sub = SITES.get(pk)
            sub_str = f" · https://{sub}/" if sub else ""
            qual_str = f" ({qual})" if qual else ""
            lines.append(f"- Product page: **{pname}** — status: *{status}*{qual_str}. {desc}. {SITE}{href}{sub_str}")
        lines.append("")

    lines += [
        "## Solutions by Team",
        "",
        f"- [Solutions hub]({SITE}/solutions) — Six kinds of team, the problem each arrives with, the layers that fit, and how work starts.",
    ]
    for sol in SOLUTIONS:
        lines.append(f"- [{sol['name']}]({SITE}/{sol['slug']}) — {sol['description']}")
    lines += [
        "",
        "## Company, Trust, Regional & Legal Pages",
        "",
        f"- [Home]({SITE}/) — Five-layer AI operating system overview, product statuses, metered proof and company facts.",
        f"- [About Runix Lab]({SITE}/about) — Mission, US and Hong Kong independent legal entities, open-source repositories and contacts.",
        f"- [Resources & Company Profile PDFs]({SITE}/resources) — Direct-download US and HK brochures, registration table and procurement checklist.",
        f"- [Regions & Languages]({SITE}/region) — Global English (runixcloud.io), global Chinese (runixcloud.io/zh/) and contracting jurisdictions.",
        f"- [Roadmap]({SITE}/roadmap) — Literal status of every product, shipped milestones and what general availability adds.",
        f"- [Security]({SITE}/security) — Prompt handling, TLS 1.3/1.2 posture, key custody, retention and explicit certification non-claims.",
        f"- [Reliability]({SITE}/reliability) — Provider failover behaviour, OpenAI error envelopes, request IDs and streaming semantics.",
        f"- [Access]({SITE}/access) — Team-assisted onboarding, evaluation credits and enterprise MSA/DPA intake.",
        f"- [FAQ]({SITE}/faq) — Buyer questions on access, pricing, billing, data handling, contracting and certifications.",
        f"- [Pricing & Plans]({SITE}/plans) — Usage-based USD billing and written engagement quotes across all eight products.",
        f"- [Runix Code Plans]({SITE}/code-plans) — Team seats, per-key spend caps and cohort rollout plans for Runix Code.",
        f"- [Careers]({SITE}/careers) — Open roles and engineering culture at Runix Lab.",
        f"- [Blog index]({SITE}/blog/) — All published engineering notes across Gateway, Infrastructure, Models, Data and Agents.",
        f"- [Glossary]({SITE}/glossary) — 32 AI Unix technical terms with verification checklists.",
        f"- [Terms of Service]({SITE}/terms) · [Privacy Policy]({SITE}/privacy) · [Refund Policy]({SITE}/refund) · [Shipping & Delivery]({SITE}/delivery) · [Cancellation Policy]({SITE}/cancellation) · [Acceptable Use Policy]({SITE}/acceptable-use)",
        "",
        "## Chinese Edition (/zh/) & Companion Hosts",
        "",
        f"- **Global Chinese Edition ({len(CN_PATHS)} pages)**: {SITE}/zh/ · Chinese blog hub: {SITE}/zh/blog/ · Chinese docs hub: {SITE}/zh/docs/ · Chinese AI index: {SITE}/zh/llms.txt · Chinese sitemap: {SITE}/sitemap-zh.xml (bilingual coverage across all five layers, product pages, six domain data specs, five team solution hubs, {sum(1 for p in CN_PATHS if p.startswith('/docs/') and p != '/docs/')} core docs including {SITE}/zh/docs/pipeline and {SITE}/zh/docs/code, 32-term glossary at {SITE}/zh/glossary, model catalogue at {SITE}/zh/router-models, blog hub and {sum(1 for p in CN_PATHS if p.startswith('/blog/') and p != '/blog/')} flagship engineering articles).",
        "- **Runix Router API & Console**: https://router.runixcloud.io/ (OpenAI-compatible endpoint at `https://router.runixcloud.io/v1`; AI model reference at https://router.runixcloud.io/llms.txt).",
        "- **Runix Bench Live Leaderboard**: https://benchmark.runixcloud.io/ (scheduled external gateway probes across trust, price, stability, speed and prompt cache).",
        "- **AI for Science for Programmers (Open Course)**: https://ai4s.runixcloud.io/ (Chinese two-day curriculum, 6 Python labs, 35 checks) · https://ai4s.runixcloud.io/en/ (English overview) · https://ai4s.runixcloud.io/llms.txt (course AI index; CC BY-SA 4.0 / MIT).",
        "- **Product Subsites (canonical to runixcloud.io)**: https://fs.runixcloud.io/ · https://models.runixcloud.io/ · https://data.runixcloud.io/ · https://code.runixcloud.io/ · https://comic.runixcloud.io/",
        "",
        "## Documentation Guides",
        "",
        f"- [Docs hub]({SITE}/docs/) — All product guides grouped by layer.",
        f"- [Router models catalogue]({SITE}/router-models) — Every model Router routes to at vendor public list prices.",
    ]
    for title, url, desc in extract_docs():
        lines.append(f"- [{title}]({url}) — {desc}")

    seen_q = set()
    lines += [
        "",
        "## Frequently Asked Questions",
        "",
    ]
    for q, a in extract_faqs("faq.html"):
        seen_q.add(q.strip().lower())
        lines.append(f"### {q}")
        lines.append(a)
        lines.append("")

    lines += [
        "## Pricing & Contracting Questions",
        "",
    ]
    for q, a in extract_faqs("plans.html"):
        seen_q.add(q.strip().lower())
        lines.append(f"### {q}")
        lines.append(a)
        lines.append("")

    trust_faqs = []
    for src_page in ("about.html", "resources.html", "security.html", "reliability.html"):
        for q, a in extract_faqs(src_page):
            key = q.strip().lower()
            if key not in seen_q:
                seen_q.add(key)
                trust_faqs.append((q, a))
    if trust_faqs:
        lines += [
            "## Company, Resources, Security & Reliability Questions",
            "",
        ]
        for q, a in trust_faqs:
            lines.append(f"### {q}")
            lines.append(a)
            lines.append("")

    lines += [
        "## Infrastructure & Gateway Glossary",
        "",
    ]
    for name, desc, url in extract_glossary():
        lines.append(f"- **{name}** ({url}): {desc}")

    posts = extract_posts()
    lines += [
        "",
        f"## Engineering Articles ({len(posts)} published)",
        "",
    ]
    for p in posts:
        lines.append(f"- [{p['title']}]({p['url']}) ({p['date']} · {p['layer']}) — {p['desc']}")

    lines.append("")
    return "\n".join(lines)


def build_entity_json():
    """Compile a machine-readable JSON-LD entity graph (/entity.json) from
    assets/site-config.js and tools/stack.py for search engines and AI agents.

    Reuses build_stack_offer_catalog(include_availability_tier=True) so every
    module sits in a Schema.org-valid Offer (with additionalProperty on Offer,
    never on Service) and excludes Planned roadmap items from active offers.
    """
    cfg = read_config()
    hk = cfg.get("hk") or {}
    us_addr = {"@type": "PostalAddress"}
    if cfg.get("businessAddress"):
        us_addr.update(split_us_address(cfg["businessAddress"]))
    hk_street = (hk.get("businessAddress") or "").split(", Causeway Bay")[0] or "Unit 903, 9/F., Cameron Commercial Centre, 458-468 Hennessy Road"
    hk_brn = hk.get("registrationNumber") or ""

    graph = [
        {
            "@type": "Brand",
            "@id": f"{SITE}/#brand",
            "name": "Runix",
            "alternateName": ["Runix Lab", "Runix Cloud", "AI Unix"],
            "slogan": "Rebuild AI Unix",
            "url": f"{SITE}/",
            "logo": f"{SITE}/assets/logo.svg",
            "description": "Five-layer enterprise AI operating system spanning AI file system and infrastructure, domain data, unified model tiers, LLM gateway and domain agents.",
        },
        {
            "@type": "Organization",
            "@id": f"{SITE}/#org",
            "name": cfg["legalCompanyName"],
            "legalName": cfg["legalCompanyName"],
            "alternateName": ["Runix", "Runix Lab", "Runix Cloud", "AI Unix"],
            "slogan": "Rebuild AI Unix",
            "foundingDate": "2026-07-21",
            "brand": {"@id": f"{SITE}/#brand"},
            "url": f"{SITE}/",
            "logo": f"{SITE}/assets/logo.svg",
            "publishingPrinciples": f"{SITE}/resources",
            "areaServed": "Worldwide",
            "telephone": cfg["businessPhone"],
            "identifier": {
                "@type": "PropertyValue",
                "name": "Company registration number",
                "value": cfg["registrationNumber"],
            },
            "address": us_addr,
            "contactPoint": [
                {
                    "@type": "ContactPoint",
                    "email": cfg["supportEmail"],
                    "telephone": cfg["businessPhone"],
                    "contactType": "customer support",
                },
                {
                    "@type": "ContactPoint",
                    "email": cfg.get("salesEmail") or "sales@runixcloud.io",
                    "contactType": "sales",
                },
            ],
            "knowsAbout": [
                "AI Infrastructure",
                "AI Operating System",
                "LLM Gateway",
                "AI Gateway",
                "LLM Gateway Benchmarking",
                "LLM Observability",
                "OpenAI-Compatible API Router",
                "Prompt Caching",
                "AI File System",
                "POSIX Object Storage Cache",
                "KV Cache Offloading",
                "Open-Weight Model Fine-Tuning",
                "Domain AI Training Data",
                "Training Data Provenance",
                "AI for Science",
                "AI Agents",
                "Agent Harness",
            ],
            "sameAs": [
                "https://github.com/Runix-lab",
                "https://github.com/Runix-lab/runix-fs",
                "https://github.com/Runix-lab/ai4s-for-programmers",
                "https://router.runixcloud.io/",
                "https://benchmark.runixcloud.io/",
                "https://ai4s.runixcloud.io/",
            ],
            "hasOfferCatalog": build_stack_offer_catalog(include_availability_tier=True),
        },
        {
            "@type": "Organization",
            "@id": f"{SITE}/#org-hk",
            "name": hk.get("legalCompanyName") or "Runix Cloud Limited",
            "legalName": hk.get("legalCompanyName") or "Runix Cloud Limited",
            "alternateName": ["Runix Lab", "Runix Cloud", "Runix"],
            "foundingDate": "2026-12-11",
            "description": f"Independent Hong Kong operating entity of Runix Lab (BRN {hk_brn}), providing enterprise AI infrastructure contracting and invoicing for Hong Kong, Asia-Pacific and international customers.",
            "brand": {"@id": f"{SITE}/#brand"},
            "url": f"{SITE}/about",
            "logo": f"{SITE}/assets/logo.svg",
            "publishingPrinciples": f"{SITE}/resources",
            "areaServed": ["HK", "APAC", "Worldwide"],
            "knowsAbout": [
                "AI Infrastructure",
                "LLM Gateway",
                "AI File System",
                "Open-Weight Models",
                "Domain AI Training Data",
            ],
            "identifier": {
                "@type": "PropertyValue",
                "name": "Hong Kong Business Registration Number",
                "value": hk_brn,
            },
            "address": {
                "@type": "PostalAddress",
                "streetAddress": hk_street,
                "addressLocality": "Causeway Bay",
                "addressRegion": "Hong Kong",
                "addressCountry": "HK",
            },
            "contactPoint": [
                {
                    "@type": "ContactPoint",
                    "email": hk.get("contactEmail") or "contact@runixcloud.io",
                    "contactType": "customer support",
                }
            ],
            "sameAs": [
                "https://github.com/Runix-lab",
                f"{SITE}/zh/about",
            ],
        },
        {
            "@type": "WebSite",
            "@id": f"{SITE}/#website",
            "name": "Runix Lab",
            "alternateName": ["Runix", "Runix Cloud"],
            "url": f"{SITE}/",
            "inLanguage": ["en", "zh-CN"],
            "publisher": {"@id": f"{SITE}/#org"},
        },
        {
            "@type": "Blog",
            "@id": f"{SITE}/blog/#blog",
            "name": "Runix Lab Engineering Blog",
            "description": "Engineering guides on enterprise LLM gateways, AI file systems, open-weight model serving, auditable training data and domain agents.",
            "url": f"{SITE}/blog/",
            "inLanguage": ["en", "zh-CN"],
            "publisher": {"@id": f"{SITE}/#org"},
            "sameAs": [f"{SITE}/zh/blog/"],
        },
        {
            "@type": "Course",
            "@id": "https://ai4s.runixcloud.io/#course",
            "name": "AI for Science for Programmers",
            "description": "Free open-source two-day course teaching antibody, protein sequence, structure and biological data engineering to programmers, released under CC BY-SA 4.0 and MIT.",
            "url": "https://ai4s.runixcloud.io/",
            "inLanguage": ["zh-CN", "en"],
            "isAccessibleForFree": True,
            "license": "https://creativecommons.org/licenses/by-sa/4.0/",
            "provider": {"@id": f"{SITE}/#org"},
            "publisher": {"@id": f"{SITE}/#org"},
            "sameAs": [
                "https://ai4s.runixcloud.io/en/",
                "https://github.com/Runix-lab/ai4s-for-programmers",
            ],
        },
        {
            "@type": "DigitalDocument",
            "name": "Runix AI Inc — Company Profile (US)",
            "url": brochure_url("Runix-AI-Inc-Company-Profile.pdf"),
            "encodingFormat": "application/pdf",
            "datePublished": "2026-12",
            "inLanguage": "en",
            "publisher": {"@id": f"{SITE}/#org"},
        },
        {
            "@type": "DigitalDocument",
            "name": "Runix Cloud Limited — Company Profile (Hong Kong)",
            "url": brochure_url("Runix-Cloud-Limited-Company-Profile.pdf"),
            "encodingFormat": "application/pdf",
            "datePublished": "2026-12",
            "inLanguage": "en",
            "publisher": {"@id": f"{SITE}/#org-hk"},
        },
    ]
    payload = {
        "@context": "https://schema.org",
        "@graph": graph,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def main():
    out = build()
    p = ROOT / "llms-full.txt"
    before = p.read_text(encoding="utf-8") if p.exists() else ""
    if out != before:
        p.write_text(out, encoding="utf-8")
        print(f"llms-full.txt: written ({len(out)} bytes)")
    else:
        print("llms-full.txt: unchanged")

    ent = build_entity_json()
    ep = ROOT / "entity.json"
    ebefore = ep.read_text(encoding="utf-8") if ep.exists() else ""
    if ent != ebefore:
        ep.write_text(ent, encoding="utf-8")
        print(f"entity.json: written ({len(ent)} bytes)")
    else:
        print("entity.json: unchanged")


if __name__ == "__main__":
    main()
