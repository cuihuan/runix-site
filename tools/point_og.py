#!/usr/bin/env python3
"""Point each page at its own social card.

Every page declared the same og:image, so a shared link showed the same
untitled cover whatever it pointed to. This rewrites og:image and
twitter:image per page and versions each by the card's own content hash, so a
retitled page gets a new URL and the year-long immutable cache never serves a
card for a headline that changed.

The same card is written into the page's JSON-LD `image`. Google reads that
field, not og:image, when it picks the thumbnail for a rich result or Discover,
and every article was still declaring the untitled brand cover there long after
og:image had been fixed.

Pages with no card of their own (the home page keeps the brand cover) are left
alone. Idempotent: running twice changes nothing.
"""
import hashlib
import html as _html
import os
import pathlib
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SITE = "https://runixcloud.io"

# 404 has no og tags by design -- nobody shares a not-found page.
SKIP = {"404.html"}

ATTRS = ('property="og:image"', 'name="twitter:image"', 'property="og:image:secure_url"')

LD_BLOCK = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
# Matches only image values that already point at a social card. The caller
# skips pages that have no card of their own, which is what keeps the home
# page's Organization node on the brand cover.
LD_IMAGE = re.compile(r'("image":\s*")[^"]*/assets/og[^"]*(")')


def point_ld_image(doc, url):
    """Rewrite the JSON-LD image of every schema block to the page's own card."""
    def fix_block(m):
        return "<script type=\"application/ld+json\">" + LD_IMAGE.sub(
            lambda i: i.group(1) + url + i.group(2), m.group(1)) + "</script>"
    return LD_BLOCK.sub(fix_block, doc)


def sync_image_alt(doc):
    """Keep og:image:alt and twitter:image:alt present and aligned with the page title."""
    tm = re.search(r"<title>(.*?)</title>", doc, re.S)
    if not tm:
        return doc
    raw = " ".join(_html.unescape(tm.group(1)).split())
    alt = _html.escape(raw.replace('"', "'"), quote=False)

    og_tag = f'<meta property="og:image:alt" content="{alt}">'
    tw_tag = f'<meta name="twitter:image:alt" content="{alt}">'

    if 'property="og:image:alt"' in doc:
        doc = re.sub(r'<meta property="og:image:alt" content="[^"]*">', lambda _: og_tag, doc, count=1)
    elif 'property="og:image:height"' in doc:
        doc = re.sub(r'(<meta property="og:image:height" content="[^"]*">)',
                     lambda m: m.group(1) + "\n" + og_tag, doc, count=1)
    elif 'property="og:image"' in doc:
        doc = re.sub(r'(<meta property="og:image" content="[^"]*">)',
                     lambda m: m.group(1) + "\n" + og_tag, doc, count=1)

    if 'name="twitter:image:alt"' in doc:
        doc = re.sub(r'<meta name="twitter:image:alt" content="[^"]*">', lambda _: tw_tag, doc, count=1)
    elif 'name="twitter:image"' in doc:
        doc = re.sub(r'(<meta name="twitter:image" content="[^"]*">)',
                     lambda m: m.group(1) + "\n" + tw_tag, doc, count=1)
    return doc


def main():
    changed = 0
    missing = []
    for path in sorted(set(str(p) for p in [_p for _p in pathlib.Path(".").glob("*.html") if not _p.name.startswith("_")])
                       | set(str(p) for p in [_p for _p in pathlib.Path("blog").glob("*.html") if not _p.name.startswith("_")])
                       | set(str(p) for p in [_p for _p in pathlib.Path("docs").glob("*.html") if not _p.name.startswith("_")])):
        if path in SKIP:
            continue
        doc = before = pathlib.Path(path).read_text(encoding="utf-8")
        slug = path.replace("/", "-").replace(".html", "")
        card = pathlib.Path("assets/og") / f"{slug}.png"
        if card.exists():
            ver = hashlib.sha256(card.read_bytes()).hexdigest()[:8]
            url = f"{SITE}/assets/og/{slug}.png?v={ver}"
            for attr in ATTRS:
                doc = re.sub(rf'({re.escape(attr)} content=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), doc)
            if 'property="og:image"' not in doc:
                missing.append(path)
                continue
            doc = point_ld_image(doc, url)
        if 'property="og:image"' in doc:
            doc = sync_image_alt(doc)
        if doc != before:
            pathlib.Path(path).write_text(doc, encoding="utf-8")
            changed += 1
    if missing:
        for m in missing:
            print(f"  !! {m} has no og:image tag to point")
        return 1
    print(f"  pointed {changed} page(s) at their own card")
    return 0


if __name__ == "__main__":
    sys.exit(main())
