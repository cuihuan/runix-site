#!/usr/bin/env python3
"""Define the Organization and WebSite nodes on every page, not only the home page.

Every post, product page and guide points its author, publisher, provider or
isPartOf at https://runixcloud.io/#org or #website by @id. Those nodes were
defined on the home page alone, and a structured-data parser reads one page at
a time, so on 75 of 80 pages the author and publisher were entities with no
name (found by the 2026-10-07 SEO audit). This writes one compact @graph with
both nodes into the head of every page that references them and does not
define them, and a preconnect hint for the analytics origin every page loads.

Idempotent: a page that already defines the node is left alone. Run from the
site root; covers drafts in scheduled/ too, since they become pages.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from render_identity import read_config  # noqa: E402

SITE = "https://runixcloud.io"
_CFG = read_config()
_HK = _CFG.get("hk") or {}

GRAPH = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "Brand",
            "@id": f"{SITE}/#brand",
            "name": "Runix",
            "alternateName": ["Runix Lab", "Runix Cloud"],
            "slogan": "Rebuild AI Unix",
            "url": f"{SITE}/",
            "logo": f"{SITE}/assets/logo.svg",
        },
        {
            "@type": "Organization",
            "@id": f"{SITE}/#org",
            "name": _CFG.get("legalCompanyName") or "Runix AI Inc",
            "legalName": _CFG.get("legalCompanyName") or "Runix AI Inc",
            "alternateName": ["Runix", "Runix Lab", "Runix Cloud"],
            "brand": {"@id": f"{SITE}/#brand"},
            "identifier": {
                "@type": "PropertyValue",
                "name": "Company registration number",
                "value": _CFG.get("registrationNumber") or "",
            },
            "url": f"{SITE}/",
            "logo": f"{SITE}/assets/logo.svg",
            "sameAs": ["https://github.com/Runix-lab"],
        },
        {
            "@type": "Organization",
            "@id": f"{SITE}/#org-hk",
            "name": _HK.get("legalCompanyName") or "Runix Cloud Limited",
            "legalName": _HK.get("legalCompanyName") or "Runix Cloud Limited",
            "alternateName": ["Runix Lab", "Runix Cloud"],
            "brand": {"@id": f"{SITE}/#brand"},
            "identifier": {
                "@type": "PropertyValue",
                "name": "Hong Kong Business Registration Number",
                "value": _HK.get("registrationNumber") or "",
            },
            "url": f"{SITE}/about",
            "logo": f"{SITE}/assets/logo.svg",
            "sameAs": ["https://github.com/Runix-lab"],
        },
        {
            "@type": "WebSite",
            "@id": f"{SITE}/#website",
            "name": "Runix Lab",
            "alternateName": "Runix",
            "url": f"{SITE}/",
            "publisher": {"@id": f"{SITE}/#org"},
        },
    ],
}
PRECONNECT = '<link rel="preconnect" href="https://www.googletagmanager.com">'
MARK = '"@id": "https://runixcloud.io/#org"'


def strip_old_graph(s):
    """Remove any existing @graph block carrying #org so updates are idempotent."""
    head_end = s.index("</head>")
    head = s[:head_end]
    for m in list(re.finditer(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>\n?', head, re.S)):
        try:
            d = json.loads(m.group(1))
        except Exception:
            continue
        if isinstance(d, dict) and "@graph" in d:
            ids = {n.get("@id") for n in d["@graph"] if isinstance(n, dict)}
            if f"{SITE}/#org" in ids:
                s = s[: m.start()] + s[m.end() :]
                break
    return s


def defines_org(head):
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', head, re.S):
        try:
            d = json.loads(block)
        except Exception:
            continue
        nodes = d.get("@graph", [d]) if isinstance(d, dict) else []
        for n in nodes:
            if isinstance(n, dict) and n.get("@type") == "Organization" and n.get("@id") == f"{SITE}/#org":
                return True
    return False


pages = sorted(p for p in glob.glob("*.html") + glob.glob("docs/*.html") + glob.glob("blog/*.html") + glob.glob("scheduled/*.html")
               if not os.path.basename(p).startswith("_"))
changed = 0
for page in pages:
    s = open(page, encoding="utf-8").read()
    if "</head>" not in s:
        continue
    orig = s
    block = '<script type="application/ld+json">\n' + json.dumps(GRAPH, ensure_ascii=False, indent=2) + "\n</script>\n"
    # Replace any older @graph carrying #org, leaving index.html's standalone
    # Organization/WebSite blocks intact.
    if '"@graph"' in s[: s.index("</head>")]:
        s = strip_old_graph(s)
    head = s[: s.index("</head>")]
    # Every page gets the graph, referenced or not: the catalogue page copies
    # the Router page's head and would otherwise carry it on one run and not
    # the next (found by check_idempotent.sh).
    if not defines_org(head):
        own = list(re.finditer(r'<script type="application/ld\+json">.*?</script>\n?', head, re.S))
        if own:
            at = own[-1].end()
            s = s[:at] + block + s[at:]
        else:
            s = s.replace("</head>", block + "</head>", 1)
    if PRECONNECT not in s[: s.index("</head>")]:
        s = re.sub(r'(<script async src="https://www\.googletagmanager\.com/gtag/js[^>]*></script>)',
                   PRECONNECT + r"\n\1", s, count=1)
    if s != orig:
        open(page, "w", encoding="utf-8").write(s)
        changed += 1
print(f"  org graph and preconnect: {changed} of {len(pages)} page(s) changed")
