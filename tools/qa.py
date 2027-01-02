#!/usr/bin/env python3
"""Pre-deploy checks for the Runix marketing site.

Run from the site root: python3 tools/qa.py
Exits non-zero if anything fails, so it can gate a deploy.

Covers the mistakes that have actually bitten this site before: a link edit
that lands in the footer instead of the nav, a JSON-LD block that stops
parsing, a page that quietly loses its canonical, an anchor that points at an
id nobody kept. Absolute hrefs are resolved against the site root the way the
host serves them, including extensionless clean URLs.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

PAGES = sorted([_p for _p in glob.glob("*.html") if not os.path.basename(_p).startswith("_")] + [_p for _p in glob.glob("docs/*.html") if not os.path.basename(_p).startswith("_")] + [_p for _p in glob.glob("blog/*.html") if not os.path.basename(_p).startswith("_")])
# A page that tells crawlers not to index it has no business in the sitemap, so
# the sitemap check has to read the same signal a crawler does. This was keyed
# on the filename 404.html, which meant the next deliberately unindexed page --
# a post-payment confirmation, in this case -- was reported as missing from the
# sitemap for doing exactly the right thing. Reading the robots meta covers 404
# too, and covers whatever comes next without another name in this list.
def _noindex(path):
    head = open(path, encoding="utf-8").read()
    head = head[: head.index("</head>")] if "</head>" in head else head
    m = re.search(r'<meta\s+name=["\']robots["\'][^>]*content=["\']([^"\']*)', head, re.I)
    return bool(m and "noindex" in m.group(1).lower())

INDEXABLE = [p for p in PAGES if os.path.basename(p) != "404.html" and not _noindex(p)]
# Drafts are not deployed and not in the sitemap, but a draft with a broken
# schema block or a dead internal link only announces itself at publish time,
# which is the worst moment to find out. They get the structural checks.
DRAFTS = sorted([_p for _p in glob.glob("scheduled/*.html") if not os.path.basename(_p).startswith("_")])

failures = []
notes = []


def fail(page, msg):
    failures.append(f"{page}: {msg}")


sys.path.insert(0, os.path.join(ROOT, "tools"))
from i18n import CN_PATHS as _CN_PATHS, ZH_PREFIX as _ZH_PREFIX  # noqa: E402


def resolve(src_file, href):
    """Map an href to a file on disk, or None if it is external/unresolvable."""
    if href.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
        return None
    path = href.split("#", 1)[0].split("?", 1)[0]
    if not path:
        return src_file
    # Subpath Chinese edition (/zh/...) is rendered into the deploy stage from
    # i18n.CN_PAGES; map verified CN_PATHS to their real local HTML file so
    # #fragment anchor validation checks the target page, not src_file.
    if path == _ZH_PREFIX or path.startswith(_ZH_PREFIX + "/"):
        inner = path[len(_ZH_PREFIX):] or "/"
        if inner not in _CN_PATHS:
            return path
        path = inner
    base = "" if path.startswith("/") else os.path.dirname(src_file)
    target = os.path.normpath(os.path.join(base, path.lstrip("/")))
    for candidate in (target, target + ".html", os.path.join(target, "index.html")):
        if os.path.isfile(candidate):
            return candidate
    return target  # report as missing


ids_cache = {}


def ids_of(path):
    if path not in ids_cache:
        try:
            ids_cache[path] = set(re.findall(r'\bid="([^"]+)"', open(path).read()))
        except OSError:
            ids_cache[path] = set()
    return ids_cache[path]


for page in PAGES + DRAFTS:
    html = open(page).read()
    base = os.path.basename(page)

    # --- structure -----------------------------------------------------
    if html.count("<h1") != 1:
        fail(page, f"expected exactly one h1, found {html.count('<h1')}")
    if "<main id=\"main\"" not in html:
        fail(page, "missing <main id=\"main\"> landmark")
    if 'class="skip-link"' not in html:
        fail(page, "missing skip link")
    if 'aria-label="Primary"' not in html:
        fail(page, "nav missing aria-label")
    if ">☰<" in html:
        fail(page, "hamburger uses a glyph instead of the SVG icon")

    # --- head ----------------------------------------------------------
    if "<title>" not in html:
        fail(page, "missing <title>")
    else:
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).strip()
        if len(title) > 70:
            notes.append(f"{page}: title is {len(title)} chars (over ~70 may truncate in results)")
    if base != "404.html":
        for tag, pattern in (
            ("meta description", r'name="description"'),
            ("canonical", r'rel="canonical"'),
            ("og:title", r'property="og:title"'),
            ("og:image", r'property="og:image"'),
        ):
            if not re.search(pattern, html):
                fail(page, f"missing {tag}")
        desc = re.search(r'name="description" content="(.*?)"', html, re.S)
        if desc:
            # Search results truncate around 160 characters; past that the end of
            # the sentence — usually the reason to click — is never shown.
            text = re.sub(r"\s+", " ", desc.group(1)).strip()
            if len(text) > 160:
                fail(page, f"meta description is {len(text)} chars; truncates past ~160")

    # --- structured data ------------------------------------------------
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            json.loads(block)
        except Exception as exc:
            fail(page, f"invalid JSON-LD: {exc}")

    if base != "404.html" and not re.search(r'<script type="application/ld\+json">', html):
        fail(page, "no structured data")

    # An unbalanced script tag leaves JSON rendering as visible text.
    opens, closes = len(re.findall(r"<script\b", html)), html.count("</script>")
    if opens != closes:
        fail(page, f"unbalanced script tags ({opens} open, {closes} close)")
    head = html[: html.index("</head>")] if "</head>" in html else ""
    if re.search(r'"@context"', re.sub(r"<script\b.*?</script>", "", head, flags=re.S)):
        fail(page, "JSON-LD leaked outside a script block in the head")

    # --- content hygiene ------------------------------------------------
    if "PENDING" in html and page not in DRAFTS:
        fail(page, "publish.py date placeholder left in a live page")
    if re.search(r"lorem ipsum|TODO:|FIXME|XXX_PLACEHOLDER", html, re.I):
        fail(page, "placeholder text left in the page")
    # The range is escaped rather than written literally, so this file does not
    # contain the very characters it exists to reject — otherwise the tool trips
    # its own check the moment anyone points it at itself. Explicit language
    # switcher links (lang="zh-...") are allowed so visitors can switch to the
    # Chinese edition; stray CJK anywhere else still fails.
    _html_no_lang_switch = re.sub(r'<a\b[^>]*\blang="zh-[^"]*"[^>]*>.*?</a>', "", html, flags=re.S)
    if re.search(r"[\u4e00-\u9fff]", _html_no_lang_switch):
        fail(page, "CJK characters in an English-only site")
    for comment in re.findall(r"<!--(.*?)-->", html, re.S):
        if re.search(r"\.md\b|internal|margin|supply cost", comment, re.I):
            fail(page, "internal note left in an HTML comment")

    # --- links and anchors ----------------------------------------------
    for href in re.findall(r'href="([^"]+)"', html):
        target = resolve(page, href)
        if target is None:
            continue
        if not os.path.isfile(target):
            fail(page, f"link target missing: {href}")
            continue
        frag = href.split("#", 1)[1] if "#" in href else ""
        if frag and frag not in ids_of(target):
            fail(page, f"anchor not found: {href}")

    # --- images ----------------------------------------------------------
    for img in re.findall(r"<img\b[^>]*>", html):
        if 'alt=' not in img:
            fail(page, "img without alt")
# NOTE: the site currently has no <img> at all -- every graphic is inline SVG --
# so the loop above has nothing to iterate and tools/gate_coverage.py reports
# this check as never reached. That is dead by absence, not by defect: it will
# start running the moment an image is added, which is exactly when it is
# needed. Left in deliberately.

# --- a stated count must match what is on the page ------------------------
# /pipeline said "Six stages" and showed six cards while /docs/pipeline,
# /docs/ and llms.txt all said "five" — two different decompositions of the
# same process, and a prospect reading both pages sees a contradiction about
# how the product works. Nothing was watching the number.
NUMBER_WORDS = {"three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}
for page in PAGES:
    doc = open(page).read()
    for word, expected in NUMBER_WORDS.items():
        # Only when the count is in a heading — that is a page presenting the
        # list. The same phrase in prose is a reference to it, and counting the
        # headings that happen to follow gives a false positive (it did, on
        # /docs/, where the following headings are other products' cards).
        m = re.search(rf"<h[12][^>]*>[^<]*\b{word}\s+(?:pipeline\s+)?stages\b",
                      doc, re.I)
        if not m:
            continue
        section = doc[m.end():]
        end = section.find("</section>")
        window = section[:end if end > 0 else 4000]
        # Product pages list stages as cards, docs list them as bullets. Count
        # whichever the page used — counting only h3 missed the docs entirely.
        cards = len(re.findall(r"<h3[^>]*>", window))
        if not cards:
            first_list = re.search(r"<ul>(.*?)</ul>", window, re.S)
            cards = len(re.findall(r"<li\b", first_list.group(1))) if first_list else 0
        if cards and cards != expected:
            fail(page, f"heading says “{word} stages” but lists {cards}")

# --- versioned asset URLs -------------------------------------------------
# /assets/* is cached for a year as immutable. An asset referenced without a
# ?v= would therefore be pinned in browsers for a year with no way to replace
# it — the one failure mode that policy introduces.
for page in PAGES:
    doc = open(page).read()
    for ref in set(re.findall(r'(?:href|src)="([^"]*assets/[^"]+)"', doc)):
        if "?v=" not in ref:
            fail(page, f"asset referenced without a ?v= while /assets/* is "
                       f"immutable for a year: {ref}")

# --- every page's share card exists, is the size it claims, and is its own --
# og:image:width/height are hints social platforms lay out against before the
# image loads. If they stop matching the file, previews crop wrong -- and that
# only ever shows up when somebody shares a link, which is the worst time.
#
# This used to measure assets/og-cover.png for every page. Once each page got
# its own card that was the wrong file, and the check passed only because the
# cards happen to share the cover's dimensions -- coverage in appearance only.
# It now resolves each page's own declared og:image.
#
# The duplicate check is the defect that motivated the cards: fifty pages
# declaring one untitled image, so every shared link previewed identically.
import struct as _struct
_seen_og = {}
for page in PAGES:
    _doc = open(page).read()
    _m = re.search(r'property="og:image" content="([^"]+)"', _doc)
    if not _m:
        continue
    _ref = _m.group(1)
    _local = os.path.normpath(re.sub(r"\?.*$", "", _ref).replace("https://runixcloud.io/", ""))
    if not os.path.isfile(_local):
        fail(page, f"og:image points at {_ref}, which is not a file in this repo")
        continue
    _seen_og.setdefault(_local, []).append(page)
    _data = open(_local, "rb").read(24)
    if _data[:8] != b"\x89PNG\r\n\x1a\n":
        fail(page, f"og:image {_local} is not a PNG")
        continue
    _w, _h = _struct.unpack(">II", _data[16:24])
    _dw = re.search(r'og:image:width" content="(\d+)"', _doc)
    _dh = re.search(r'og:image:height" content="(\d+)"', _doc)
    if _dw and int(_dw.group(1)) != _w:
        fail(page, f"og:image:width says {_dw.group(1)} but {_local} is {_w}")
    if _dh and int(_dh.group(1)) != _h:
        fail(page, f"og:image:height says {_dh.group(1)} but {_local} is {_h}")
    _tw = re.search(r'name="twitter:image" content="([^"]+)"', _doc)
    if _tw and _tw.group(1) != _ref:
        fail(page, "twitter:image and og:image disagree, so previews differ by platform")

for _local, _pages in sorted(_seen_og.items()):
    # index.html deliberately keeps the brand cover.
    if len(_pages) > 1:
        fail(_pages[1], f"{len(_pages)} pages share the share card {_local} "
                        f"({', '.join(_pages[:3])}...) -- every preview looks the same")

import html as _html2

# --- examples do not name a model that will be retired --------------------
# A dated vendor model id in an example is a countdown. blog/llm-gateway-guide
# shipped "model": "claude-sonnet-4" in a sample request; that id was retired
# on 2026-06-15, so the example named something that no longer exists -- which
# is precisely what our own deprecation post warns about. Placeholders in
# generic examples; real ids only where they are the subject.
MODEL_ID_SUBJECT_PAGES = {"blog/model-deprecation-without-a-redeploy.html"}
_MODEL_ID = re.compile(
    r"\b(?:claude-[a-z0-9]+-[0-9][\w.-]*|gpt-[0-9][\w.-]*|gemini-[0-9][\w.-]*)\b", re.I)
for page in PAGES:
    if page in MODEL_ID_SUBJECT_PAGES:
        continue
    for _blk in re.findall(r"<pre[^>]*>(?:<code[^>]*>)?(.*?)(?:</code>)?</pre>",
                           open(page).read(), re.S):
        _code = _html2.unescape(re.sub(r"<[^>]+>", "", _blk))
        _m = _MODEL_ID.search(_code)
        if _m:
            fail(page, f"a code example names the model id \u201c{_m.group(0)}\u201d, which "
                       f"will be retired on someone else's schedule -- use a placeholder")

# --- code examples must survive being copied ------------------------------
# Every code block now has a Copy button, so a snippet that only works after a
# human edits it is worse than no snippet. The homepage shipped a JSON body
# with a "#" comment inside it -- valid-looking, and a parse error the moment
# anyone pasted it.
import html as _html2
import json as _json2
for page in PAGES:
    for _blk in re.findall(r"<pre[^>]*>(?:<code[^>]*>)?(.*?)(?:</code>)?</pre>",
                           open(page).read(), re.S):
        _code = _html2.unescape(re.sub(r"<[^>]+>", "", _blk))
        for _body in re.findall(r"-d\s+'(\{.*?\})'", _code, re.S):
            try:
                _json2.loads(_body)
            except _json2.JSONDecodeError as _exc:
                fail(page, f"a curl example's JSON body does not parse as written, "
                           f"so copying it fails: {_exc}")

# --- Python examples must run, not just parse -----------------------------
# The router quickstart passed api_key=RUNIX_API_KEY, which is valid Python and
# a NameError the moment anyone copies it. Same shape as the JSON comment: the
# snippet looks right and fails on paste.
import ast as _ast
for page in PAGES:
    for _blk in re.findall(r"<pre[^>]*>(?:<code[^>]*>)?(.*?)(?:</code>)?</pre>",
                           open(page).read(), re.S):
        _code = _html2.unescape(re.sub(r"<[^>]+>", "", _blk)).strip()
        if not re.search(r"^\s*(from|import)\s", _code, re.M):
            continue
        try:
            _tree = _ast.parse(_code)
        except SyntaxError as _exc:
            fail(page, f"a Python example does not parse: {_exc}")
            continue
        _assigned = {n.id for n in _ast.walk(_tree)
                     if isinstance(n, _ast.Name) and isinstance(n.ctx, _ast.Store)}
        _imported = set()
        for _n in _ast.walk(_tree):
            if isinstance(_n, (_ast.Import, _ast.ImportFrom)):
                for _a in _n.names:
                    _imported.add(_a.asname or _a.name.split(".")[0])
        _used = {n.id for n in _ast.walk(_tree)
                 if isinstance(n, _ast.Name) and isinstance(n.ctx, _ast.Load)}
        _undefined = _used - _assigned - _imported - set(dir(__builtins__))
        if _undefined:
            fail(page, f"a Python example uses undefined name(s) "
                       f"{sorted(_undefined)} — copying it raises NameError")

# --- the mobile nav has a no-script fallback ------------------------------
# Under 920px the nav links are display:none and only .open reveals them, and
# .open is added by script. Without this block a visitor with scripting off has
# no navigation at all except the footer.
for page in PAGES:
    doc = open(page).read()
    if 'class="nav-toggle"' in doc and "<noscript>" not in doc:
        fail(page, "mobile nav depends on script with no <noscript> fallback")

# --- every SVG is either decorative or labelled ---------------------------
# The site uses inline SVG for every icon and has no <img> at all, so this is
# where alternative text lives or fails to. A decorative icon needs
# aria-hidden, or a screen reader announces "graphic" for each of 43 of them;
# an informative one needs role="img" and a label, or it announces nothing.
for page in PAGES:
    for tag in re.findall(r"<svg\b[^>]*>", open(page).read()):
        if "aria-hidden" in tag:
            continue
        if 'role="img"' in tag and ("aria-labelledby" in tag or "aria-label" in tag):
            continue
        fail(page, f"svg is neither aria-hidden nor role=img with a label: {tag[:70]}")

# --- same link text must mean the same destination ------------------------
# A screen-reader user can list the links on a page. Fourteen entries all
# reading "Read more on this", each going somewhere different, is a page they
# cannot navigate — the glossary shipped exactly that. The same text pointing
# at the same place is fine and common; it is the divergence that fails.
GENERIC = {"read more", "read more on this", "learn more", "click here",
           "here", "this page", "more", "read post"}
for page in PAGES:
    doc = open(page).read()
    # </header> to <footer>, not <main>: the hero sits outside <main> on every
    # product page, so a <main>-scoped scan could not see hero buttons at all.
    # That is why the duplicate "Sign in to console" button on /router had to be
    # caught by a separate check rather than by this one.
    _i, _j = doc.find("</header>"), doc.rfind("<footer")
    body = doc[_i + 9:_j] if _i >= 0 and _j > _i else doc
    body = re.sub(r"<nav\b.*?</nav>", " ", body, flags=re.S | re.I)
    by_text = {}
    for tag, href, text in re.findall(r'(<a\b[^>]*href="([^"]+)"[^>]*>)(.*?)</a>', body, re.S):
        # A link removed from the accessibility tree is not in the link list a
        # screen-reader user reads, so it cannot collide with anything there.
        # It must also be unfocusable, which is checked separately below --
        # aria-hidden on a focusable element is its own violation.
        if 'aria-hidden="true"' in tag:
            continue
        label = " ".join(re.sub(r"<[^>]+>", " ", text).split()).lower()
        if not label:
            continue
        target = href.split("#")[0]
        # A mailto with a prefilled subject is the same destination — the same
        # inbox — so three "contact@..." links differing only in ?subject= are
        # not the failure this check is for.
        if target.startswith("mailto:"):
            target = target.split("?")[0]
        by_text.setdefault(label, set()).add(target)
    for label, targets in by_text.items():
        # There used to be an exemption here for "read post →". It was written
        # to quieten the blog index, where every card carried both a headline
        # link and a "Read post" link to the same post -- twenty-five identical
        # entries in the link list. The exemption hid the defect instead of
        # fixing it; the duplicates are now decorative and the exemption is gone.
        if len(targets) > 1:
            fail(page, f"link text “{label}” points at {len(targets)} different "
                       f"destinations: {sorted(targets)[:3]}")
        if label in GENERIC and len(by_text) > 1:
            notes.append(f"{page}: non-descriptive link text “{label}”")

# --- a ruled list does not rule off its last row ---------------------------
# A border-bottom on every row of a repeated element leaves a hairline under
# the final one, separating content from nothing. The site already drops it on
# .contact-card .row and .facts .frow; the pricing plans were the one list that
# did not, and it read as an unfinished card. This makes the convention a rule
# rather than something three selectors happen to agree on.
_css = open(os.path.join("assets", "style.css")).read()
_css_flat = re.sub(r"/\*.*?\*/", " ", _css, flags=re.S)
for _sel, _body in re.findall(r"([^{}]+)\{([^}]*)\}", _css_flat):
    _sel = " ".join(_sel.split())
    if "border-bottom" not in _body or ":last-child" in _sel or ":not(" in _sel:
        continue
    if re.search(r"border-bottom:\s*(none|0)", _body):
        continue
    # Only repeated children can have a "last" one worth exempting.
    if not re.search(r"\b(li|dt|dd|tr|\.row|\.frow|\.item)\s*$", _sel):
        continue
    if not re.search(re.escape(_sel) + r":last-child\s*\{[^}]*border-bottom:\s*(none|0)",
                     _css_flat):
        fail("assets/style.css",
             f"“{_sel}” rules every row including the last, leaving a hairline "
             f"under nothing -- add a :last-child reset")

# --- a hero CTA does not repeat a link already on the same screen ----------
# /router's hero offered four buttons, and the fourth pointed at exactly the
# URL the global "Sign in" in the header points at -- the same destination
# twice on one screen, four hundred pixels apart. Four equal-weight choices in
# a hero means no clear next step; one of them being a duplicate makes that
# worse for nothing. The check is deliberately narrow: same href as a header
# link, not merely similar intent. "See how billing works" also resolves to
# /pricing, but it answers a question a prospect actually has and reads
# nothing like the nav item, so it is not the same defect.
for page in PAGES:
    doc = open(page).read()
    _head = doc[:doc.find("</header>")] if "</header>" in doc else ""
    _nav_hrefs = set(re.findall(r'<a\b[^>]*href="([^"#]+)"', _head))
    # Each header link as (destination, label). The gate used to key on the
    # words "sign in"; the header lost its Sign in link on 2026-09-30 and the
    # gate could no longer fire at all (falsify_suite.sh caught it). The defect
    # is the same destination under the same words, whichever link it is.
    _nav_pairs = {(h, " ".join(re.sub(r"<[^>]+>", " ", t).split()).lower())
                  for h, t in re.findall(r'<a\b[^>]*href="([^"#]+)[^"]*"[^>]*>(.*?)</a>', _head, re.S)}
    # The hero is <section class="hero"> on the home page and
    # <div class="page-hero"> on every product page. The first version of this
    # check only matched the former, so it never ran on the page whose defect
    # motivated it -- the gate reported clean while the duplicate was still
    # there. Match the actual container, and take the button block inside it.
    _hero = re.search(r'<(section|div) class="[^"]*\b(?:page-)?hero\b[^"]*"', doc)
    if not _hero or not _nav_hrefs:
        continue
    # The hero's extent is found by counting nested tags, not by the first
    # closing tag after it. The non-greedy match this replaced ended the hero
    # at the first </div> -- which, once the layer locator went in above the
    # heading on 2026-09-30, was the locator's, so the buttons fell outside the
    # scope and this gate went quiet on every product page. falsify_suite.sh
    # caught it.
    _tag, _depth, _end = _hero.group(1), 0, len(doc)
    for _t in re.finditer(r"<(/?)" + _tag + r"\b", doc[_hero.start():]):
        _depth += -1 if _t.group(1) else 1
        if _depth == 0:
            _end = _hero.start() + _t.end()
            break
    _hero = re.match(r".*", doc[_hero.start():_end], re.S)
    # Match the whole anchor, not just its opening tag. The first version
    # tested the label against the opening tag, where the label is not -- so
    # the condition was always false and the gate could never fire.
    for _a in re.findall(r'<a\b[^>]*class="[^"]*\bbtn\b[^"]*"[^>]*>.*?</a>',
                         _hero.group(0), re.S):
        # The destination without its fragment, like the header's: a pattern
        # that required the closing quote right after it never matched an
        # href with a #, so /about#contact could not be compared at all.
        _h = re.search(r'href="([^"#]+)', _a)
        _label = " ".join(re.sub(r"<[^>]+>", " ", _a).split()).lower()
        if _h and (_h.group(1), _label) in _nav_pairs:
            fail(page, f"a hero button points at {_h.group(1)}, which the header "
                       f"already links to on the same screen, in the same words")

# --- the pipeline stage count is one number, not a per-page opinion --------
# /pipeline lists the stages; every other page states how many there are in
# prose. That number diverged twice: the product page said six while docs and
# llms.txt said five (with a stale #the-five-stages anchor), and after that was
# fixed /about was still saying five. Derive the number from the page that
# actually lists them and make every prose claim agree.
# "two" and "three" were missing, and the comic guide says "three
# production stages" -- so the check was blind to the only value the site
# actually uses. Falsifying it by hand did not reveal that, because the
# value I injected happened to be one of the words that was present.
# tools/gate_coverage.py found it: the condition was never evaluated.
_WORD = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
         "seven": 7, "eight": 8}
_pipe = open("pipeline.html").read() if os.path.isfile("pipeline.html") else ""
_m = re.search(r"<h2[^>]*>[^<]*stages[^<]*</h2>(.*?)(?=<h2|</section>)", _pipe, re.S | re.I)
if _m:
    _real = len(re.findall(r"<h3\b", _m.group(1)))
    if _real:
        for page in PAGES + ["llms.txt"]:
            if not os.path.isfile(page):
                continue
            _txt = open(page).read()
            # "The three stages" on the comic guide is the comic's stages, not
            # Pipeline's. A bare "the N stages" only means Pipeline on a page
            # about Pipeline; anywhere else the claim has to name it, which the
            # optional "pipeline" in the pattern already requires.
            if "pipeline" not in page.lower() and page != "llms.txt":
                _txt = "\n".join(l for l in _txt.split("\n") if "pipeline" in l.lower())
# A count claim is "the six stages", not any sentence containing a number and
# the word stages. Widening the number map surfaced two false positives that
# say exactly why: "The last two stages above are what you receive" counts a
# subset, and "a confusing bug three stages later" is a distance. Requiring the
# number to sit directly after "the" excludes both -- "the last two" puts a word
# in between, and "bug three stages later" has no article at all.
            for _w in re.findall(r"\bthe\s+(" + "|".join(_WORD) + r")\s+(?:pipeline\s+)?stages\b", _txt, re.I):
                if _WORD[_w.lower()] != _real:
                    fail(page, f"says “{_w} stages” but /pipeline lists {_real}")

# --- counted claims are derived, not typed --------------------------------
# The pipeline stage count above is one instance of a class: a number stated in
# prose on several pages, with the thing being counted living on one page. Two
# of tonight's defects were this shape, and the second was residue from fixing
# the first. Each entry below sources its number from the page that actually
# lists the items.
_COUNTED = [
    # (source page, section heading pattern, item tag, prose pattern, label)
    # The item tag differs per page -- /pipeline uses <h3> per stage, the comic
    # guide uses <li>. Getting it wrong produces a section with zero items,
    # which is now an error rather than a skip, so a mis-pointed check announces
    # itself instead of passing.
    # The stages are listed in the docs guide, not on the product page. The
    # first version of this pointed at comic.html, which has no stages section,
    # so the gate silently did nothing -- it reported clean because it never
    # ran. A source page that does not match must be an error, not a skip;
    # see the assertion below.
    ("docs/comic.html", r"<h2[^>]*>[^<]*stages[^<]*</h2>", "li",
     r"\bthe\s+(" + "|".join(_WORD) + r")\s+production\s+stages\b", "production stages"),
]
for _src, _sec, _tag, _prose, _label in _COUNTED:
    if not os.path.isfile(_src):
        continue
    _m = re.search(_sec + r"(.*?)(?=<h2|</section>)", open(_src).read(), re.S | re.I)
    if not _m:
        fail(_src, f"is the source of truth for {_label} but has no section "
                   f"matching it -- this check would silently do nothing")
        continue
    _real = len(re.findall(rf"<{_tag}\b", _m.group(1)))
    if not _real:
        fail(_src, f"has a {_label} section with no items -- this check would "
                   f"silently do nothing")
        continue
    for page in PAGES + ["llms.txt"]:
        if not os.path.isfile(page):
            continue
        for _w in re.findall(_prose, open(page).read(), re.I):
            if _WORD[_w.lower()] != _real:
                fail(page, f"says “{_w} {_label}” but {_src} lists {_real}")

# --- the products the site claims to have are the products it has ----------
# "four products" appears in prose; the products themselves are pages. If one
# ships or is dropped, the sentence is the thing that gets forgotten.
# The list of products is tools/stack.py's, the one definition the nav, the
# home page's stack and the product pages' locators are drawn from.
sys.path.insert(0, os.path.join(ROOT, "tools"))
from stack import PRODUCTS as _STACK, LAYERS as _LAYERS  # noqa: E402
_PRODUCT_PAGES = [v[0] for v in _STACK.values() if os.path.isfile(v[0])]
for page in PAGES + ["llms.txt"]:
    if not os.path.isfile(page):
        continue
    for _w in re.findall(r"\b(" + "|".join(_WORD) + r")\s+products\b", open(page).read(), re.I):
        if _WORD[_w.lower()] != len(_PRODUCT_PAGES):
            fail(page, f"says “{_w} products” but the site has "
                       f"{len(_PRODUCT_PAGES)} product pages")

# --- naming one of our own pages in prose means linking it -----------------
# The FAQ answered "do you have SOC 2?" with "the Security page describes the
# controls that are actually in place" and did not link the Security page. An
# answer that points somewhere should take you there.
#
# Blog posts are excluded on purpose, not for convenience: the deprecation post
# says "the FAQ answers: No. Retirement dates aren't extendable", and that is
# Anthropic's FAQ. Auto-linking it would have sent readers to our own page and
# attributed someone else's policy to us.
_NAMED_PAGES = {
    "the Security page": "/security",
    "the reliability page": "/reliability",
    "the pricing page": "/plans",
    "the access page": "/access",
}
for page in PAGES:
    if page.startswith("blog/"):
        continue
    doc = open(page).read()
    _self = "/" + (page[:-5].replace("/index", "") if page != "index.html" else "")
    _vis = re.sub(r"<script\b.*?</script>", " ", doc, flags=re.S)
    _vis = re.sub(r"<a\b.*?</a>", " ", _vis, flags=re.S)
    for _phrase, _target in _NAMED_PAGES.items():
        if _target.rstrip("/") == _self.rstrip("/"):
            continue
        # Case-insensitive on purpose: the FAQ writes "The Security page" at the
        # start of a sentence. The first version of this matched only the
        # lower-case article, so it could not fire on the very sentence that
        # motivated it.
        if re.search(re.escape(_phrase), re.sub(r"<[^>]+>", " ", _vis), re.I):
            fail(page, f"names “{_phrase}” in prose without linking it to {_target}")

# --- an article tells one story about when it was written ------------------
# Three surfaces carry a date: the visible byline, Article.datePublished /
# dateModified, and the sitemap's lastmod. Search engines read all three. They
# are produced by different code -- the page template, fix_schema.py and
# update_lastmod.py -- so nothing but a check keeps them agreeing.
import datetime as _dt
_MONTHS = ("January February March April May June July August September "
           "October November December").split()
_lastmod = dict(re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>",
                           open("sitemap.xml").read())) if os.path.isfile("sitemap.xml") else {}
for page in PAGES:
    if not page.startswith("blog/") or page.endswith("index.html"):
        continue
    doc = open(page).read()
    _art = None
    for _m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', doc, re.S):
        try:
            _d = json.loads(_m.group(1))
        except Exception:
            continue
        if isinstance(_d, dict) and _d.get("@type") == "Article":
            _art = _d
    if not _art:
        fail(page, "a post with no Article schema")
        continue
    _dp, _dm = (_art.get("datePublished") or "")[:10], (_art.get("dateModified") or "")[:10]
    if not _dm:
        fail(page, "Article has no dateModified")
    _vis = re.search(r"<span>(?:<time[^>]*>)?((?:" + "|".join(_MONTHS) + r") \d+, \d{4})(?:</time>)?</span>", doc)
    if _vis:
        _visd = _dt.datetime.strptime(_vis.group(1), "%B %d, %Y").strftime("%Y-%m-%d")
        if _dp and _dp != _visd:
            fail(page, f"byline says {_visd} but Article.datePublished says {_dp}")
    if _dm and _dp and _dm < _dp:
        fail(page, f"dateModified {_dm} is before datePublished {_dp}")
    _lm = _lastmod.get("https://runixcloud.io/" + page[:-5], "")[:10]
    if _dm and _lm and _dm != _lm:
        fail(page, f"Article.dateModified {_dm} but sitemap lastmod {_lm}")

# --- a shared link previews completely, or it previews as a bare URL --------
# The per-page cards are worth nothing if the tags that carry them are
# incomplete: twitter:card must be summary_large_image for a 1200x630 image to
# render large rather than as a thumbnail, and og:type/og:site_name are what
# stop some clients falling back to the raw URL. All 50 real pages have the
# full set today; this keeps it that way. 404 is exempt -- nobody shares one.
_SOCIAL = ("og:title", "og:description", "og:image", "og:url", "og:type",
           "og:site_name", "og:image:width", "og:image:height",
           "twitter:card", "twitter:title", "twitter:description", "twitter:image")
for page in PAGES:
    if os.path.basename(page) == "404.html":
        continue
    _head = open(page).read().split("</head>")[0]
    for _t in _SOCIAL:
        if f'"{_t}"' not in _head:
            fail(page, f"no {_t} -- a shared link will preview incompletely")
    _c = re.search(r'name="twitter:card" content="([^"]+)"', _head)
    if _c and _c.group(1) != "summary_large_image":
        fail(page, f'twitter:card is "{_c.group(1)}" -- a 1200x630 card needs '
                   f'summary_large_image or it renders as a thumbnail')

# --- a link's accessible name is a name, not a paragraph -------------------
# The four product cards on the home page were whole-card links, so each one's
# accessible name was the entire card: heading, description, three bullets,
# status line -- around fifty words. A screen-reader user listing the links on
# the home page heard four fifty-word entries. An aria-label carrying the
# card's own visible call to action fixes it and satisfies 2.5.3, because the
# name is exactly the text a speech-input user would say.
for page in PAGES:
    doc = open(page).read()
    for _tag, _body in re.findall(r'(<a\b[^>]*>)(.*?)</a>', doc, re.S):
        if 'aria-hidden="true"' in _tag or "aria-label" in _tag:
            continue
        _t = " ".join(re.sub(r"<[^>]+>", " ", _body).split())
        if len(_t.split()) > 15:
            fail(page, f"a link's accessible name is {len(_t.split())} words "
                       f"(“{_t[:40]}…”) -- give it an aria-label")

# --- the heading outline has no gaps ---------------------------------------
# Screen readers navigate by heading level; an h2 followed by an h4 tells the
# user a level exists that does not, and they lose the shape of the page. Six
# pages shipped with skips earlier tonight and were fixed; all 51 are clean
# now. This holds it, because adding a page is exactly when it breaks and
# nothing about a rendered page shows it.
#
# Scanned </header> to <footer> rather than <main>, since the hero carries the
# h1 and lives outside <main> on every product page -- a <main>-scoped scan
# would start the outline at the first h2 and never see a gap after the h1.
for page in PAGES:
    doc = open(page).read()
    _i, _j = doc.find("</header>"), doc.rfind("<footer")
    _body = doc[_i:_j] if _i >= 0 and _j > _i else doc
    _prev = 0
    for _m in re.finditer(r"<h([1-6])\b", _body):
        _lv = int(_m.group(1))
        if _prev and _lv > _prev + 1:
            fail(page, f"heading outline jumps from h{_prev} to h{_lv}")
            break
        _prev = _lv

# --- the skip link must not skip the page's title --------------------------
# "Skip to content" targets #main. On fifteen pages the hero sat between
# </header> and <main>, so the feature built for keyboard and screen-reader
# users skipped the h1, the opening description and every button, landing in
# the second section. On /router it skipped "One compliant endpoint for every
# model" entirely. Also why five checks tonight had a <main>-shaped blind spot.
for page in PAGES:
    doc = open(page).read()
    _m, _e, _h = doc.find("<main"), doc.find("</main>"), doc.find("<h1")
    if _h < 0:
        continue
    if not (_m >= 0 and _m < _h < _e):
        fail(page, "the h1 is outside <main>, so “skip to content” skips the "
                   "title of the page")

# --- every landmark has a name if there is more than one of its kind -------
# An <aside> is a complementary landmark. Twenty-five posts had one with no
# name, so a screen-reader user navigating by landmark reached a region
# announced only as "complementary". Each already had a "Related reading"
# heading; pointing at it names the landmark without duplicating the string.
# The same applies to a second <nav> on a page.
for page in PAGES:
    doc = open(page).read()
    for _tag in re.findall(r"<aside\b[^>]*>", doc):
        if "aria-label" not in _tag:
            fail(page, "an <aside> with no name -- it announces only as "
                       "“complementary”")
    # Every <nav> needs a name, and two on a page must not share one -- a
    # screen reader lists them by name and cannot tell apart two called the
    # same thing. Four docs pages carry three navs each.
    #
    # Both labelling mechanisms count. A first version of this collected only
    # aria-label and read the docs pages' aria-labelledby navs as unnamed,
    # reporting a defect that was not there; they are named "On this page" and
    # "More documentation" via the headings they already show.
    _nav_names = []
    for _n in re.findall(r"<nav\b[^>]*>", doc):
        _l = re.search(r'aria-label="([^"]+)"', _n)
        if _l:
            _nav_names.append(_l.group(1))
            continue
        _lb = re.search(r'aria-labelledby="([^"]+)"', _n)
        if _lb:
            _t = re.search(rf'id="{re.escape(_lb.group(1))}"[^>]*>([^<]*)<', doc)
            _nav_names.append(_t.group(1).strip() if _t else f"#{_lb.group(1)}")
            if not _t:
                fail(page, f"a nav is labelled by #{_lb.group(1)}, which does "
                           f"not exist on the page")
            continue
        fail(page, "a navigation landmark with no name")
    if len(_nav_names) != len(set(_nav_names)):
        _dup = [n for n in _nav_names if _nav_names.count(n) > 1][0]
        fail(page, f"two navigation landmarks share the name “{_dup}”")
    for _tag, _n in (("main", doc.count("<main")), ("header", doc.count("<header")),
                     ("footer", doc.count("<footer"))):
        if _n != 1:
            fail(page, f"{_n} <{_tag}> element(s) -- there must be exactly one")

# --- no attribute value carries a literal backslash -------------------------
# A replacement string written as r'scope=\"col\"' puts real backslashes into
# the markup, which a browser parses as a malformed attribute. That shipped to
# four pages tonight and every source-level check passed, because they grep for
# `scope=` and that still matched. The falsification harness caught it by
# reporting that the string it was told to edit did not exist.
for page in PAGES:
    doc = open(page).read()
    for _t in re.findall(r"<[a-zA-Z][^>]*>", doc):
        if '=\\"' in _t:
            fail(page, f"an attribute value has a literal backslash: "
                       f"{_t[:60]}")
            break

# --- a table's header cells say which way they head -------------------------
# Without scope, a screen reader cannot associate a cell with its column, so a
# row is read as a list of values with no idea what any of them mean. All four
# tables on the site shipped without it, and without a name.
#
# The name is an aria-label rather than a visible <caption>: every one of these
# tables already has a sentence introducing it, so a caption would repeat it on
# screen. A caption also renders inside the table's border, which read as an
# extra header row when tried.
for page in PAGES:
    doc = open(page).read()
    for _t in re.findall(r"<table\b.*?</table>", doc, re.S):
        _open = re.match(r"<table\b[^>]*>", _t).group(0)
        _ths = re.findall(r"<th\b([^>]*)>", _t)
        if not _ths:
            fail(page, "a table with no header cells")
            continue
        _bare = [h for h in _ths if "scope=" not in h]
        if _bare:
            fail(page, f"{len(_bare)} of {len(_ths)} header cell(s) have no "
                       f"scope -- a row reads as values with no headings")
        if "aria-label" not in _open and "<caption" not in _t:
            fail(page, "a table with no accessible name")

# --- a relative asset path resolves from the URL, not the file ------------
# Pages at the site root write assets/style.css, pages one level down write
# ../assets/style.css, and 404.html writes /assets/style.css because it is
# served from whatever path the visitor mistyped. Get the number of ../ wrong
# and the page ships without styling, which no source-level check notices and
# no test exercises -- the file exists, the reference is just pointing
# somewhere else.
#
# Resolve each reference against the URL the page is published at, exactly as a
# browser does, and require the result to be a file in this repository.
import posixpath as _pp
for page in PAGES:
    doc = open(page).read()
    _url = "/" + (page[:-5].replace("/index", "") if page != "index.html" else "")
    _dir = _pp.dirname(_url) or "/"
    for _ref in re.findall(r'(?:href|src)="((?!https?:|data:|mailto:|#)[^"]+\.(?:css|js|woff2|svg|png))(?:\?[^"]*)?"', doc):
        _resolved = _ref if _ref.startswith("/") else _pp.normpath(_pp.join(_dir, _ref))
        _local = _resolved.lstrip("/")
        if not os.path.isfile(_local):
            fail(page, f"asset “{_ref}” resolves to {_resolved} from {_url}, "
                       f"which is not a file here")

# --- every heading level balances its line breaks --------------------------
# text-wrap: balance covered h2 and h3 but not h1, so article titles could drop
# a one-word last line while every h2 under them broke evenly. It showed on one
# page, because most titles happen to break well -- the gap was in the rule for
# all of them, and phone width is where headings wrap most.
_css_all = open(os.path.join("assets", "style.css")).read()
_balanced = set()
for _sel, _body in re.findall(r"([^{}]+)\{([^}]*)\}", re.sub(r"/\*.*?\*/", " ", _css_all, flags=re.S)):
    if "text-wrap" in _body and "balance" in _body:
        for _s in _sel.split(","):
            _balanced.add(_s.strip().split()[-1])
for _h in ("h1", "h2", "h3"):
    if _h not in _balanced:
        fail("assets/style.css", f"{_h} has no text-wrap: balance -- it can drop "
                                 f"a one-word last line where h2 and h3 do not")

# --- a hidden link must also be unfocusable --------------------------------
# aria-hidden="true" on something a keyboard can still reach is WCAG 4.1.2:
# focus lands on an element the screen reader refuses to announce, and the user
# is somewhere with no name. Whenever we hide a redundant link we must also
# take it out of the tab order.
for page in PAGES:
    doc = open(page).read()
    for tag in re.findall(r'<a\b[^>]*aria-hidden="true"[^>]*>', doc):
        if 'tabindex="-1"' not in tag:
            fail(page, "a link is aria-hidden but still focusable -- focus would "
                       "land somewhere a screen reader will not announce")

    # Hiding a link is only safe while something else in the same card still
    # reaches it. Making the docs cards match the blog nearly produced a card
    # whose only link to its guide was the decorative one -- the page would have
    # been visible, clickable with a mouse, and unreachable by keyboard.
    for card in re.split(r'<div class="card"', doc)[1:]:
        card = card.split("</section>")[0]
        _dec = [a or b for a, b in re.findall(
            r'<a[^>]*aria-hidden="true"[^>]*href="([^"]+)"'
            r'|<a[^>]*href="([^"]+)"[^>]*aria-hidden="true"', card)]
        _real = re.findall(r'<a\b(?![^>]*aria-hidden)[^>]*href="([^"]+)"', card)
        for _d in _dec:
            if _d not in _real:
                fail(page, f"a card hides its only link to {_d} -- that page "
                           f"becomes unreachable by keyboard")

# --- internal links use the URLs the host serves ---------------------------
# Every internal .html link costs a 308. A site-wide pass fixed 1110 of them,
# and then build_blog_index.py quietly reintroduced 42 on the next publish
# because it wrote "<slug>.html". Generators are exactly where this comes back.
for page in PAGES:
    for href in set(re.findall(r'href="([^"]+\.html[^"]*)"', open(page).read())):
        if href.startswith(("http://", "https://", "//")):
            continue
        fail(page, f"internal link keeps the .html extension (costs a 308): {href}")

# --- one status per product, everywhere ----------------------------------
# Statuses on this site are meant to be literal, so the same product must not
# be "in development" on one page and something else on another. Read from the
# structured labels (hero badges and card-meta) rather than from prose: a
# sentence-level scan cannot tell which card a "Status:" belongs to when cards
# carry no sentence punctuation, and it reports three inconsistencies that are
# not real.
PRODUCT_STATUS = {k: v[5] for k, v in _STACK.items()}
seen_status = {}
for page in PAGES:
    doc = open(page).read()
    for badge in re.findall(r'<span class="badge">([^<]*)</span>', doc):
        for prod, expected in PRODUCT_STATUS.items():
            # "fs".capitalize() is "Fs", which no badge says -- the product's
            # name is an initialism, so it is spelled out rather than derived.
            _name = {"fs": "FS"}.get(prod, prod.capitalize())
            if f"Runix {_name} " in badge and "\u00b7" in badge:
                got = badge.split("\u00b7", 1)[1].strip().lower()
                if got != expected:
                    fail(page, f"badge says Runix {prod} is “{got}”, "
                               f"elsewhere it is “{expected}”")
    for meta in re.findall(r'<p class="card-meta">(.*?)</p>', doc, re.S):
        text = " ".join(re.sub(r"<[^>]+>", " ", meta).split())
        m = re.search(r"Status:\s*([^\u00b7|]+)", text)
        if m:
            seen_status.setdefault(page, []).append(m.group(1).strip().lower())
# Cards appear in product order on both index pages; compare the multisets.
expected_set = sorted(PRODUCT_STATUS.values())
for page, statuses in seen_status.items():
    if len(statuses) == len(expected_set) and sorted(statuses) != expected_set:
        fail(page, f"card statuses {sorted(statuses)} do not match the "
                   f"canonical set {expected_set}")

# --- the home page's AI OS blueprint (#platform) matches tools/stack.py ----
# The interactive AI OS Master Canvas (#platform) must represent all five
# layers and link to every canonical module in OS_MODULES with matching tiers
# (no missing layer, no stale/orphaned module).
from stack import OS_MODULES as _OS_MODULES  # noqa: E402
_home = open("index.html").read() if os.path.isfile("index.html") else ""
_platform_layers = re.findall(
    r'<div class="os-layer[^"]*" id="layer-([a-z]+)-map" data-layer="\1">(.*?)(?=<div class="os-layer|<div class="os-drawer")',
    _home, re.S,
)
if _home and not _platform_layers:
    fail("index.html", "has no #platform os-layer rows -- the stack check would silently do nothing")
_want_layers = [key for key, *_ in _LAYERS]
_seen = set()
for _layer, _body in _platform_layers:
    _seen.add(_layer)
    _nodes = re.findall(r'<a class="os-node os-t-([a-z]+)" href="([^"]+)"', _body)
    _expected = _OS_MODULES.get(_layer, [])
    _got_hrefs = [h for _, h in _nodes]
    _exp_hrefs = [m["href"] for m in _expected]
    if _got_hrefs != _exp_hrefs:
        fail("index.html", f"#platform layer “{_layer}” node hrefs {_got_hrefs} do not match OS_MODULES {_exp_hrefs}")
    else:
        for _m, (_tier, _h) in zip(_expected, _nodes):
            if _tier != _m["tier"]:
                fail("index.html", f"#platform layer “{_layer}” node {_h} tier ({_tier}) does not match OS_MODULES ({_m['tier']})")
for _layer in _want_layers:
    if _platform_layers and _layer not in _seen:
        fail("index.html", f"#platform has no row for the {_layer} layer")

# --- two links with nothing between them ----------------------------------
# Automated link insertion produced "<a>FAQ</a> <a>Glossary</a>", which reads
# as "the FAQ Glossary". Inside a sentence, two anchors separated only by
# whitespace almost always means a missing conjunction or comma. Adjacent links
# in a list or a nav are normal, so only paragraphs are checked.
for page in PAGES:
    doc = open(page).read()
    # Same widening as above -- hero copy is outside <main>. Safe here because
    # hero buttons live in a div, not a paragraph, so they are not adjacent
    # links inside a <p> and cannot become false positives.
    _i, _j = doc.find("</header>"), doc.rfind("<footer")
    body = doc[_i + 9:_j] if _i >= 0 and _j > _i else doc
    for para in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S):
        if re.search(r"</a>\s+<a\b", para, re.S):
            snippet = " ".join(re.sub(r"<[^>]+>", " ", para).split())[:80]
            fail(page, f"two links with only a space between them: “{snippet}”")

# --- every address the site asks people to write to must exist ------------
# The whole funnel is "email us". An address in a CTA that has no routing rule
# drops customer mail silently, which is the most expensive failure this site
# can have and the one nobody would notice. Verified 2026-08-06 against the
# zone's Cloudflare Email Routing rules: each of these has an enabled rule, and
# a catch-all exists behind them. Adding an address here without adding the
# rule is the mistake this guards against.
#
# Kept in sync with `mailalias.sh list` (56 enabled rules as of 2026-08-25).
ROUTED = {
    # function addresses used in CTAs
    "contact", "sales", "support", "billing", "hello",
    # owner
    "cuihuan",
    # person-name aliases (all forward to the same inbox)
    "austin", "hans", "frank", "david", "oliver",
    "tony", "mike", "john", "james", "kevin", "peter", "alex", "chris",
    "daniel", "ryan", "robert", "william", "richard", "thomas", "mark",
    "paul", "brian", "eric", "jason", "matthew",
    # Journey to the West characters, pinyin
    "wukong", "sunwukong", "dasheng", "tangseng", "sanzang", "xuanzang",
    "baijie", "bajie", "zhubajie", "shaseng", "shawujing", "shaheshang",
    "balongma", "bailongma", "xiaobailong", "niumowang", "honghaier",
    "tieshan", "nezha", "erlangshen", "laojun", "guanyin", "rulai",
    "yudi", "baigujing",
}
for page in PAGES:
    for addr in set(re.findall(r"mailto:([a-z0-9._%-]+)@runixcloud\.io", open(page).read(), re.I)):
        if addr.lower() not in ROUTED:
            fail(page, f"mailto:{addr}@runixcloud.io has no known routing rule — "
                       f"mail to it would be dropped")

# --- structured data must match what the page says ------------------------
# FAQPage markup that answers a question differently from the visible copy is
# worse than none: it is what an assistant quotes, and nobody proofreads it.
# Every question and answer must appear verbatim in the rendered text.
import html as _html

for page in PAGES:
    doc = open(page).read()
    visible = " ".join(_html.unescape(re.sub(r"<(script|style)\b.*?</\1>", " ",
                                             doc, flags=re.S | re.I)).split())
    visible = " ".join(_html.unescape(re.sub(r"<[^>]+>", " ", visible)).split())
    visible = re.sub(r"\s+([.,;:!?])", r"\1", visible)
    visible = re.sub(r"\(\s+", "(", visible)
    visible = re.sub(r"\s+\)", ")", visible)
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', doc, re.S):
        try:
            data = json.loads(block)
        except Exception:
            continue
        if data.get("@type") != "FAQPage":
            continue
        for entry in data.get("mainEntity", []):
            for label, value in (("question", entry.get("name", "")),
                                 ("answer", entry.get("acceptedAnswer", {}).get("text", ""))):
                needle = " ".join(_html.unescape(value).split())
                needle = re.sub(r"\s+([.,;:!?])", r"\1", needle)
                needle = re.sub(r"\(\s+", "(", needle)
                needle = re.sub(r"\s+\)", ")", needle)
                if needle and needle not in visible:
                    fail(page, f"FAQPage {label} is not in the visible copy: “{needle[:70]}”")

# --- claims the site is not allowed to make ------------------------------
# The standing rule is that Runix never publishes a customer count, an uptime
# percentage, a latency figure or a certification it does not hold. Copy is
# where that rule gets broken, usually by someone reaching for a number to make
# a sentence land. These patterns fail the build rather than warn, because a
# fabricated proof point is not a style problem — it is the one thing a buyer would
# be entitled to be angry about.
# Scoped to the sentence, and — except for "trusted by", which is inherently a
# first-person marketing line — only when the sentence is about us. The blog
# teaches buyers to tell "SOC 2 in progress" from "SOC 2 certified"; that is the
# best use of those words on this site and must not trip the gate.
SELF = re.compile(r"\b(runix|we|our|us)\b", re.I)
FORBIDDEN = [
    (r"\d+(\.\d+)?\s*%\s*(uptime|availability|sla)", "an uptime or availability percentage", True),
    (r"\btrusted by\b", "a 'trusted by' claim", False),
    (r"\b\d+\+?\s*(customers|companies|enterprises)\b", "a customer count", True),
    (r"\b(SOC\s*2|ISO\s*27001|PCI[- ]DSS)\b[^.]{0,40}\b(certified|compliant|attested)\b",
     "a certification the company does not hold", True),
    (r"\b\d+(\.\d+)?\s*(ms|milliseconds)\b", "a latency figure", True),
]
for page in PAGES:
    text = re.sub(r"<[^>]+>", " ", open(page).read())
    text = re.sub(r"\s+", " ", text)
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        for pattern, what, needs_self in FORBIDDEN:
            match = re.search(pattern, sentence, re.I)
            if not match:
                continue
            if needs_self and not SELF.search(sentence):
                continue          # discussing the concept, not claiming it
            fail(page, f"{what}: “{sentence.strip()[:110]}”")

# --- the nav is the same everywhere -------------------------------------
# It is the most-seen component on the site; an item missing on one page makes
# the whole bar shift when a visitor navigates.
# The block is cut at the </div> that balances its opening tag. It used to be
# cut at the first </div>, which was the same thing until the Products menu
# put a <div> inside the block (2026-09-29): from then on the check would have
# compared only the menu and never seen Pricing, Docs, Company or the two
# buttons. Link text is read with its inner tags stripped for the same reason:
# a menu entry is "<b>Runix FS</b><span>...</span>", which the old
# ">text</a>" pattern could not see at all.
def _nav_block(html, start):
    depth = 0
    for m in re.finditer(r"<div\b|</div>", html[start:]):
        depth += 1 if m.group(0) != "</div>" else -1
        if depth == 0:
            return html[start:start + m.end()]
    return html[start:]


navs = {}
for page in PAGES:
    html = open(page).read()
    start = html.find('<div class="nav-links">')
    if start < 0:
        fail(page, "no nav-links block")
        continue
    block = _nav_block(html, start)
    navs[page] = tuple(" ".join(re.sub(r"<[^>]+>", " ", t).split())
                       for t in re.findall(r"<a\b[^>]*>(.*?)</a>", block, re.S))
if navs:
    common = max(set(navs.values()), key=list(navs.values()).count)
    for page, items in navs.items():
        if items != common:
            fail(page, f"nav differs from the rest: {items} vs {common}")

# --- the entity graph resolves ------------------------------------------
defined_ids, referenced_ids = set(), set()
for page in PAGES:
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', open(page).read(), re.S):
        try:
            data = json.loads(block)
        except Exception:
            continue  # already reported above

        def walk(node, page=page):
            if isinstance(node, list):
                for item in node:
                    walk(item)
                return
            if not isinstance(node, dict):
                return
            if "@id" in node:
                (defined_ids if len(node) > 1 else referenced_ids).add(node["@id"])
            if node.get("@type") == "BreadcrumbList":
                for step in node.get("itemListElement", []):
                    if "#" in str(step.get("item", "")):
                        fail(page, f"breadcrumb step points at a fragment: {step.get('item')}")
            for value in node.values():
                walk(value)

        walk(data)
for dangling in sorted(referenced_ids - defined_ids):
    fail("structured data", f"@id referenced but never defined: {dangling}")

# --- every list of posts agrees with every other --------------------------
# Five surfaces enumerate the posts: the files themselves, sitemap.xml,
# feed.xml, llms.txt and the blog index. publish.py rebuilds all of them, so
# they agree today -- but a hand edit to any one of them desyncs the set
# silently, and the symptom is a post that exists and is never discovered.
_posts = {os.path.basename(p)[:-5] for p in [_p for _p in glob.glob("blog/*.html") if not os.path.basename(_p).startswith("_")]
          if os.path.basename(p) != "index.html"}
_surfaces = {}
if os.path.isfile("sitemap.xml"):
    _surfaces["sitemap.xml"] = {m for m in re.findall(
        r"<loc>https://runixcloud\.io/blog/([a-z0-9-]+)</loc>", open("sitemap.xml").read())}
if os.path.isfile("feed.xml"):
    _surfaces["feed.xml"] = {m for m in re.findall(
        r"<link>https://runixcloud\.io/blog/([a-z0-9-]+)</link>", open("feed.xml").read())}
if os.path.isfile("llms.txt"):
    _surfaces["llms.txt"] = {m for m in re.findall(
        r"runixcloud\.io/blog/([a-z0-9-]+)\)", open("llms.txt").read())}
if os.path.isfile("blog/index.html"):
    _surfaces["blog index"] = {m for m in re.findall(
        r'href="/blog/([a-z0-9-]+)"', open("blog/index.html").read())}
for _name, _listed in _surfaces.items():
    for _missing in sorted(_posts - _listed):
        fail(_name, f"does not list the published post {_missing}")
    for _extra in sorted(_listed - _posts):
        fail(_name, f"lists {_extra}, which is not a published post")

# --- the feed is valid RSS ------------------------------------------------
# A malformed feed does not error anywhere — readers just silently stop
# updating, and nobody finds out. build_feed.py generates it from each post's
# schema, so a change there can break every entry at once.
if os.path.isfile("feed.xml"):
    import xml.etree.ElementTree as _ET
    from email.utils import parsedate_to_datetime as _parsedate
    try:
        _root = _ET.parse("feed.xml").getroot()
        _ch = _root.find("channel")
        if _ch is None:
            fail("feed.xml", "no <channel>")
        else:
            for _req in ("title", "link", "description"):
                if _ch.find(_req) is None or not (_ch.find(_req).text or "").strip():
                    fail("feed.xml", f"channel is missing <{_req}>")
            _items = _ch.findall("item")
            if not _items:
                fail("feed.xml", "no items")
            for _i, _it in enumerate(_items):
                for _req in ("title", "link", "description", "pubDate", "guid"):
                    if _it.find(_req) is None or not (_it.find(_req).text or "").strip():
                        fail("feed.xml", f"item {_i + 1} is missing <{_req}>")
                _pd = _it.find("pubDate")
                if _pd is not None and _pd.text:
                    try:
                        _parsedate(_pd.text)
                    except Exception:
                        fail("feed.xml", f"item {_i + 1} pubDate is not RFC 822: {_pd.text}")
            _posts = len([p for p in [_p for _p in glob.glob("blog/*.html") if not os.path.basename(_p).startswith("_")]
                          if os.path.basename(p) != "index.html"])
            if len(_items) != _posts:
                fail("feed.xml", f"has {len(_items)} items but {_posts} posts are published")
    except _ET.ParseError as _exc:
        fail("feed.xml", f"is not well-formed XML: {_exc}")

# --- sitemap ------------------------------------------------------------
if os.path.isfile("sitemap.xml"):
    sm = open("sitemap.xml").read()
    listed = {
        u.rstrip("/").removeprefix("https://runixcloud.io").lstrip("/")
        for u in re.findall(r"<loc>([^<]+)</loc>", sm)
    }
    on_disk = set()
    for p in INDEXABLE:
        slug = p[:-5]
        if slug.endswith("/index"):
            slug = slug[:-6]
        on_disk.add("" if slug == "index" else slug)
    for missing in sorted(on_disk - listed):
        fail("sitemap.xml", f"page not listed: /{missing}")
    for extra in sorted(listed - on_disk):
        fail("sitemap.xml", f"lists a page that does not exist: /{extra}")
    if "404" in " ".join(listed):
        fail("sitemap.xml", "404 page should not be listed")
else:
    fail("sitemap.xml", "missing")

# --- report -------------------------------------------------------------
print(f"checked {len(PAGES)} pages and {len(DRAFTS)} draft(s)")
for note in notes:
    print(f"  note: {note}")
if failures:
    print(f"\n{len(failures)} problem(s):")
    for f in failures:
        print(f"  ✗ {f}")
    sys.exit(1)
print("all checks passed")
