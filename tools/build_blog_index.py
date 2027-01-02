#!/usr/bin/env python3
"""Rebuild the blog index, the home page's writing block and the blog half of
the sitemap from whatever is published.

Posts live in blog/. Posts waiting for their turn live in scheduled/ and are
excluded from the deploy, so this script is the single place that decides what
the site says exists.

The blog index presents:
  1. A Latest engineering notes strip (6 newest posts across all layers) so
     returning readers see fresh work immediately.
  2. One section per stack layer (Gateway first), showing the 2 newest posts
     as cards and remaining posts in a compact single-line archive list,
     cutting vertical scroll while preserving every link in static HTML.
  3. Progressive client-side keyword search and layer filter chips (100%
     no-JS compatible).

    python3 tools/build_blog_index.py
"""
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://runixcloud.io"

# (tag as written in the posts, section id, heading, the layer line, hub link)
GROUPS = [
    ("Gateway", "gateway", "Gateway", "Layer 04 &middot; one way in to every model", "/router"),
    ("Infrastructure", "infrastructure", "Infrastructure", "Layer 01 &middot; storage that keeps GPUs fed", "/fs"),
    ("Models", "models", "Models", "Layer 03 &middot; open-weight models, tuned and served", "/models"),
    ("Data", "data", "Data", "Layer 02 &middot; domain data, cleaned for training and evaluation", "/data"),
    ("Agents", "agents", "Agents", "Layer 05 &middot; domain agents and the harnesses that run them", "/agents"),
    ("Company", "company", "Company", "Announcements, and why the stack is drawn the way it is", "/about"),
]
TAG_FALLBACK = {"Creators": "Agents", "Announcement": "Company"}


def read_posts():
    posts = []
    for p in sorted((ROOT / "blog").glob("*.html")):
        if p.name == "index.html":
            continue
        s = p.read_text()
        meta = re.search(
            r'<div class="post-meta"><span class="cat">([^<]*)</span>'
            r"<span>(?:<time[^>]*>)?([^<]*)(?:</time>)?</span><span>·</span><span>([^<]*)</span></div>", s)
        tag = re.search(r'<meta property="article:tag" content="([^"]*)">', s)
        cat = meta.group(1)
        posts.append({
            "slug": p.stem,
            "cat": cat,
            "tag": tag.group(1) if tag else TAG_FALLBACK.get(cat, "Gateway"),
            "date": meta.group(2),
            "read": meta.group(3),
            "headline": re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S).group(1).strip(),
            "desc": re.search(r'<meta name="description" content="([^"]*)">', s).group(1),
            "iso": re.search(r'"datePublished": "([^"]*)"', s).group(1),
        })
    posts.sort(key=lambda x: (x["iso"], x["headline"]), reverse=True)
    return posts


def _search_blob(p):
    raw = f"{p['headline']} {p['desc']} {p['tag']} {p['cat']}"
    raw = html.unescape(re.sub(r"<[^>]+>", " ", raw)).lower()
    raw = re.sub(r"[^a-z0-9]+", " ", raw).strip()
    return raw


def card(p, show_layer=False):
    label = f"{p['tag']} &middot; {p['cat']}" if show_layer else p["cat"]
    search_blob = _search_blob(p)
    return (f"""      <div class="card" data-layer="{p['tag'].lower()}" data-search="{search_blob}">
        <div class="post-meta"><span class="cat">{label}</span><span>{p['date']}</span><span>·</span><span>{p['read']}</span></div>
        <h3><a href="/blog/{p['slug']}">{p['headline']}</a></h3>
        <p class="excerpt">{html.escape(p['desc'], quote=False)}</p>
        <a class="read-more" href="/blog/{p['slug']}" aria-hidden="true" tabindex="-1">Read post&nbsp;→</a>
      </div>""")


def compact_row(p):
    search_blob = _search_blob(p)
    return (
        f'      <li data-layer="{p["tag"].lower()}" data-search="{search_blob}">'
        f'<a href="/blog/{p["slug"]}">{p["headline"]}</a>'
        f'<span class="blog-compact-meta">{p["cat"]} &middot; {p["date"]} &middot; {p["read"]}</span></li>'
    )


def grouped(posts):
    by = {g[0]: [] for g in GROUPS}
    for p in posts:
        by.setdefault(p["tag"], []).append(p)
    return by


FILTER_SCRIPT = """<script>
(function(){
  var inp = document.getElementById('blog-filter');
  var status = document.getElementById('blog-filter-count');
  var chips = Array.prototype.slice.call(document.querySelectorAll('.topic-chips a.pd-chip'));
  var latestSec = document.getElementById('sec-latest');
  var layerSecs = Array.prototype.slice.call(document.querySelectorAll('section[data-layer-sec]'));
  if (!inp || !status || !layerSecs.length) return;
  var tools = document.querySelector('.blog-tools');
  if (tools) tools.hidden = false;
  var activeLayer = 'all';
  var total = layerSecs.reduce(function(acc, sec){
    return acc + sec.querySelectorAll('[data-search]').length;
  }, 0);

  function norm(s){
    return s.toLowerCase().replace(/[^a-z0-9\\u3400-\\u9fff]+/g, ' ').trim();
  }

  var allText = status.textContent;
  var matchTpl = status.getAttribute('data-match-tpl') || '';
  function apply(){
    var rawQ = inp.value.trim().toLowerCase();
    var normQ = norm(rawQ);
    var filtering = (activeLayer !== 'all') || !!rawQ;
    if (latestSec) latestSec.hidden = filtering;
    var shown = 0;
    layerSecs.forEach(function(sec){
      var layer = sec.getAttribute('data-layer-sec');
      var layerOk = (activeLayer === 'all') || (layer === activeLayer);
      var items = Array.prototype.slice.call(sec.querySelectorAll('[data-search]'));
      var secShown = 0;
      items.forEach(function(el){
        var rawText = el.textContent.toLowerCase();
        var blob = (el.getAttribute('data-search') || '') + ' ' + norm(rawText);
        var hit = layerOk && (!rawQ || rawText.indexOf(rawQ) !== -1 || (normQ && blob.indexOf(normQ) !== -1));
        el.hidden = !hit;
        if (hit) { secShown++; shown++; }
      });
      var compact = sec.querySelector('.blog-compact');
      if (compact) compact.hidden = !compact.querySelector('li:not([hidden])');
      var grid = sec.querySelector('.blog-list');
      if (grid) grid.hidden = !grid.querySelector('.card:not([hidden])');
      sec.hidden = (secShown === 0);
    });
    if (!filtering) {
      status.textContent = allText;
    } else if (matchTpl) {
      status.textContent = matchTpl.replace('{shown}', shown).replace('{total}', total);
    } else if (rawQ && activeLayer !== 'all') {
      status.textContent = 'Showing ' + shown + ' posts in ' + activeLayer + ' matching "' + inp.value.trim() + '"';
    } else if (rawQ) {
      status.textContent = 'Showing ' + shown + ' of ' + total + ' posts matching "' + inp.value.trim() + '"';
    } else {
      status.textContent = 'Showing ' + shown + ' posts in ' + activeLayer;
    }
  }

  inp.addEventListener('input', apply);
  chips.forEach(function(chip){
    chip.addEventListener('click', function(ev){
      var layer = chip.getAttribute('data-filter-layer');
      if (!layer) return;
      ev.preventDefault();
      activeLayer = (activeLayer === layer && layer !== 'all') ? 'all' : layer;
      chips.forEach(function(c){
        var isAct = c.getAttribute('data-filter-layer') === activeLayer;
        c.classList.toggle('is-active', isAct);
        if (isAct) c.setAttribute('aria-current', 'true');
        else c.removeAttribute('aria-current');
      });
      apply();
    });
  });
})();
</script>"""


def write_index(posts):
    by = grouped(posts)
    chips = [
        f'<li><a class="pd-chip is-active" href="#latest" data-filter-layer="all" aria-current="true">All <i>{len(posts)}</i></a></li>'
    ]
    sections = []

    # 02 · Latest 6 newest posts across all layers
    latest = posts[:6]
    sections.append(f"""<section class="section alt" id="sec-latest">
  <div class="container">
    <div class="section-head center">
      <p class="sec-no">02 &middot; Latest</p>
      <h2 id="latest">Latest engineering notes</h2>
      <p>The six newest deep dives across the five-layer Runix stack.</p>
    </div>
    <div class="blog-list">
{chr(10).join(card(p, show_layer=True) for p in latest)}
    </div>
  </div>
</section>""")

    n = 2
    for i, (tag, sid, heading, line, hub) in enumerate(GROUPS):
        items = by.get(tag, [])
        if not items:
            continue
        chips.append(
            f'<li><a class="pd-chip" href="#{sid}" data-filter-layer="{tag.lower()}">{heading} <i>{len(items)}</i></a></li>'
        )
        n += 1
        alt = " alt" if i % 2 == 1 else ""
        featured = items[:2]
        archive = items[2:]
        archive_html = ""
        if archive:
            archive_html = (
                '\n    <ul class="blog-compact">\n'
                + "\n".join(compact_row(p) for p in archive)
                + "\n    </ul>"
            )
        sections.append(f"""<section class="section{alt}" data-layer-sec="{tag.lower()}">
  <div class="container">
    <div class="section-head center">
      <p class="sec-no">{n:02d} &middot; {heading}</p>
      <h2 id="{sid}">{heading}</h2>
      <p>{line}. {len(items)} post{'s' if len(items) != 1 else ''}, newest first. <a href="{hub}">{heading} on the stack</a>.</p>
    </div>
    <div class="blog-list">
{chr(10).join(card(p) for p in featured)}
    </div>{archive_html}
  </div>
</section>""")

    idx = ROOT / "blog/index.html"
    s = idx.read_text()
    s = re.sub(r"<!--count-->.*?<!--/count-->", f"<!--count-->{len(posts)} posts<!--/count-->", s, count=1, flags=re.S)
    tools_block = (
        '<!--chips-->'
        '<div class="blog-tools" hidden>'
        '<label class="visually-hidden" for="blog-filter">Filter engineering posts</label>'
        f'<input id="blog-filter" class="blog-search" type="search" placeholder="Search {len(posts)} posts (e.g. failover, caching, Curvine, LoRA, SPDX)..." autocomplete="off">'
        f'<p class="blog-filter-count" id="blog-filter-count" aria-live="polite">Showing all {len(posts)} posts across 6 layers</p>'
        '</div>'
        '<ul class="topic-chips" aria-label="Filter posts by layer">' + "".join(chips) + "</ul>"
        "<!--/chips-->"
    )
    s = re.sub(r"<!--chips-->.*?<!--/chips-->", tools_block, s, count=1, flags=re.S)
    posts_block = "<!--posts-->\n" + "\n\n".join(sections) + "\n" + FILTER_SCRIPT + "\n<!--/posts-->"
    s = re.sub(
        r"<!--posts-->.*?<!--/posts-->",
        lambda _m: posts_block,
        s, count=1, flags=re.S,
    )
    s = write_blog_schema(s, posts)
    idx.write_text(s)
    write_home(posts)


def write_home(posts):
    """The home page's writing section: one card per layer, two newest posts each."""
    home = ROOT / "index.html"
    if not home.exists():
        return
    s = home.read_text()
    if "<!--writing-->" not in s:
        return
    by = grouped(posts)
    cards = []
    for tag, sid, heading, line, hub in GROUPS:
        items = by.get(tag, [])
        if not items:
            continue
        lis = "".join(f'\n          <li><a href="/blog/{p["slug"]}">{p["headline"]}</a></li>' for p in items[:2])
        cards.append(f"""      <div class="card wcard">
        <p class="card-layer">{line.split(' &middot; ')[0] if ' &middot; ' in line else 'Company'}</p>
        <h3>{heading}</h3>
        <ul class="wlist">{lis}
        </ul>
        <a class="read-more" href="/blog/#{sid}">All {len(items)} {heading} post{'s' if len(items) != 1 else ''}&nbsp;&rarr;</a>
      </div>""")
    block = '<!--writing-->\n    <div class="wgrid">\n' + "\n".join(cards) + "\n    </div>\n    <!--/writing-->"
    s = re.sub(r"<!--writing-->.*?<!--/writing-->", block, s, count=1, flags=re.S)
    home.write_text(s)


def write_blog_schema(s, posts):
    """The Blog JSON-LD lists every published post, like the cards do."""
    import json
    m = re.search(r'(<script type="application/ld\+json">\n?)(\s*\{.*?"@type": "Blog".*?\})(\n?</script>)', s, re.S)
    if not m:
        return s
    data = json.loads(m.group(2))
    data["blogPost"] = [
        {"@type": "BlogPosting", "headline": html.unescape(re.sub(r"<[^>]+>", "", p["headline"])),
         "url": f"{BASE}/blog/{p['slug']}", "datePublished": p["iso"]}
        for p in posts
    ]
    return s[:m.start(2)] + json.dumps(data, ensure_ascii=False, indent=2) + s[m.end(2):]


def write_sitemap(posts):
    sm = ROOT / "sitemap.xml"
    t = sm.read_text()
    t = re.sub(r"\s*<url><loc>https://runixcloud\.io/blog/[^<]+</loc>.*?</url>", "", t)
    block = "".join(
        f'  <url><loc>{BASE}/blog/{p["slug"]}</loc><lastmod>{p["iso"]}</lastmod>'
        f"<priority>0.6</priority></url>\n" for p in posts)
    anchor = f'  <url><loc>{BASE}/terms</loc>'
    t = t.replace(anchor, block + anchor, 1)
    if posts:
        t = re.sub(rf"(<url><loc>{BASE}/blog/</loc><lastmod>)[^<]*(</lastmod>)",
                   rf"\g<1>{posts[0]['iso']}\g<2>", t, count=1)
    sm.write_text(t)


if __name__ == "__main__":
    posts = read_posts()
    write_index(posts)
    write_sitemap(posts)
    waiting = sorted(p.stem for p in (ROOT / "scheduled").glob("*.html")) if (ROOT / "scheduled").exists() else []
    print(f"published: {len(posts)}")
    by = grouped(posts)
    for tag, *_ in GROUPS:
        print(f"  {tag:15s} {len(by.get(tag, []))}")
    if waiting:
        print(f"waiting in scheduled/: {len(waiting)}")
