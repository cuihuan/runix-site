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
from render_identity import read_config  # noqa: E402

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
        "> Canonical site: https://runixcloud.io",
        "> Compact index: https://runixcloud.io/llms.txt",
        "> RSS feed: https://runixcloud.io/feed.xml",
        "",
        "Runix Lab is an AI-native company rebuilding AI infrastructure as one composable",
        "five-layer operating system (motto: Rebuild AI Unix): Infrastructure (Runix FS),",
        "Data (Runix Data, Runix Pipeline), Models (Runix Models), Gateway (Runix Router,",
        "Runix Bench), and Agents (Runix Code, Runix Comic).",
        "",
        "## Operating Legal Entities",
        "",
        "Runix Lab operates through two independent legal entities. Contracts, order forms,",
        "invoices and accounts are kept separate per entity, and your order form specifies",
        "which entity you contract with.",
        "",
        f"- **United States**: {cfg['legalCompanyName']}, incorporated in {cfg['registrationJurisdiction']}",
        f"  - Company No.: {cfg['registrationNumber']}",
        f"  - Registered office: {cfg['businessAddress']}",
        f"  - Phone: {cfg['businessPhone']}",
        f"  - Support email: {cfg['supportEmail']}",
    ]
    if hk.get("legalCompanyName"):
        lines += [
            f"- **Hong Kong**: {hk['legalCompanyName']}, incorporated in {hk['registrationJurisdiction']}",
            f"  - Business Registration Number (BRN): {hk['registrationNumber']}",
            f"  - Registered office: {hk['businessAddress']}",
            f"  - Contact email: {hk['contactEmail']}",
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
        "## Documentation Guides",
        "",
        f"- [Docs hub]({SITE}/docs/) — All product guides grouped by layer.",
        f"- [Router models catalogue]({SITE}/router-models) — Every model Router routes to at vendor public list prices.",
    ]
    for title, url, desc in extract_docs():
        lines.append(f"- [{title}]({url}) — {desc}")

    lines += [
        "",
        "## Frequently Asked Questions",
        "",
    ]
    for q, a in extract_faqs("faq.html"):
        lines.append(f"### {q}")
        lines.append(a)
        lines.append("")

    lines += [
        "## Pricing & Contracting Questions",
        "",
    ]
    for q, a in extract_faqs("plans.html"):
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


def main():
    out = build()
    p = ROOT / "llms-full.txt"
    before = p.read_text(encoding="utf-8") if p.exists() else ""
    if out != before:
        p.write_text(out, encoding="utf-8")
        print(f"llms-full.txt: written ({len(out)} bytes)")
    else:
        print("llms-full.txt: unchanged")


if __name__ == "__main__":
    main()
