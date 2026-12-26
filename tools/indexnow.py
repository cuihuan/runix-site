#!/usr/bin/env python3
"""Notify search engines (Bing, Yandex, Naver, Seznam, Yep + Google WebSub) on deploy.

Submits changed URLs from both the English sitemap (`sitemap.xml`) and any
extra sitemaps passed via `--extra-sitemap` (such as `$STAGE/sitemap-zh.xml`),
and pings Google's WebSub (PubSubHubbub) hub for `/feed.xml`.

Usage:
    python3 tools/indexnow.py [--extra-sitemap path/to/sitemap-zh.xml]
    python3 tools/indexnow.py --all [--extra-sitemap path/to/sitemap-zh.xml]
    python3 tools/indexnow.py --dry-run
"""
import argparse
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zoneinfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

TZ = zoneinfo.ZoneInfo("Asia/Shanghai")
HOST = "runixcloud.io"
KEY = "dbac2c6ee9f40bfd3147a123d56e23c9"
FEED_URL = f"https://{HOST}/feed.xml"
PRIMARY_ENDPOINT = "https://api.indexnow.org/indexnow"
FALLBACK_ENDPOINTS = (
    ("Bing", "https://www.bing.com/indexnow"),
    ("Yandex", "https://yandex.com/indexnow"),
    ("Naver", "https://searchadvisor.naver.com/indexnow"),
)
WEBSUB_HUB = "https://pubsubhubbub.appspot.com/"
UA = "runix-site-indexnow/1.1 (+https://runixcloud.io/)"


def sitemap_entries(paths):
    """[(url, lastmod)] parsed across one or more XML sitemaps, deduplicated."""
    out = []
    seen = set()
    for path in paths:
        if not path or not os.path.isfile(path):
            continue
        xml = open(path, encoding="utf-8").read()
        for block in re.findall(r"<url>(.*?)</url>", xml, re.S):
            loc = re.search(r"<loc>([^<]+)</loc>", block)
            mod = re.search(r"<lastmod>([^<]+)</lastmod>", block)
            if not loc:
                continue
            url = loc.group(1).strip()
            if url in seen:
                continue
            seen.add(url)
            out.append((url, mod.group(1).strip() if mod else ""))
    return out


def submit_indexnow(endpoint, urls):
    body = json.dumps({
        "host": HOST,
        "key": KEY,
        "keyLocation": f"https://{HOST}/{KEY}.txt",
        "urlList": urls,
    }).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=body,
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": UA},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.status


def ping_websub():
    """Notify Google's WebSub (PubSubHubbub) hub that /feed.xml updated."""
    data = urllib.parse.urlencode({
        "hub.mode": "publish",
        "hub.url": FEED_URL,
    }).encode("utf-8")
    req = urllib.request.Request(
        WEBSUB_HUB,
        data=data,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": UA,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.status


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true", help="Submit every URL across all sitemaps")
    parser.add_argument("--dry-run", action="store_true", help="Print URLs without sending network requests")
    parser.add_argument("--extra-sitemap", action="append", default=[], help="Additional sitemap XML path (e.g. sitemap-zh.xml)")
    args = parser.parse_args()

    today = datetime.datetime.now(TZ).date().isoformat()
    sitemap_paths = ["sitemap.xml"] + args.extra_sitemap
    entries = sitemap_entries(sitemap_paths)
    if not entries:
        print("  !! sitemap.xml has no URLs — not submitting")
        return 1
    urls = [u for u, _m in entries] if args.all else [u for u, m in entries if m == today]

    if not urls:
        print(f"  nothing changed today ({today}) — nothing to submit")
        return 0
    if args.dry_run:
        print(f"  would submit {len(urls)} URL(s) to IndexNow + ping WebSub ({FEED_URL}):")
        for u in urls:
            print(f"    {u}")
        return 0

    try:
        status = submit_indexnow(PRIMARY_ENDPOINT, urls)
        print(f"  submitted {len(urls)} URL(s) to IndexNow (Bing/Yandex/Naver/Seznam/Yep) — HTTP {status}")
    except (urllib.error.HTTPError, urllib.error.URLError) as e:
        print(f"  !! primary IndexNow failed ({e}); trying direct engine endpoints")
        for name, ep in FALLBACK_ENDPOINTS:
            try:
                st = submit_indexnow(ep, urls)
                print(f"     {name}: HTTP {st}")
            except Exception as exc:
                print(f"     {name}: failed ({exc})")

    try:
        ws_status = ping_websub()
        print(f"  pinged Google WebSub hub ({WEBSUB_HUB}) for {FEED_URL} — HTTP {ws_status}")
    except Exception as exc:
        print(f"  !! WebSub ping failed (non-fatal): {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
