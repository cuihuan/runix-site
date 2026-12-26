#!/usr/bin/env bash
# Publish the Runix marketing site to Cloudflare Pages (direct upload).
#
# Usage:  CLOUDFLARE_API_TOKEN=<token> ./deploy.sh
#
# Everything public ships; the reserved commerce layer, package manifest and
# repo docs stay out of the deployment. Verifies the live site afterwards.
set -euo pipefail

PROJECT="runix-site"
PROD_BRANCH="main"   # the project's production branch; anything else is a preview
DOMAIN="https://runixcloud.io"
SRC="$(cd "$(dirname "$0")" && pwd)"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

# A Pages-scoped token cannot list accounts, so without this wrangler fails with
# "Failed to automatically retrieve account IDs" -- unless it happens to find
# the id cached in ./.wrangler, which is only true in the repository root. The
# id identifies the account; it authorises nothing, so it belongs in the script.
export CLOUDFLARE_ACCOUNT_ID="${CLOUDFLARE_ACCOUNT_ID:-30005bd01771d6fc41408e2c5df43ffd}"

if [ -z "${CLOUDFLARE_API_TOKEN:-}" ]; then
  echo "CLOUDFLARE_API_TOKEN is not set. Create a scoped token with Pages:Edit and re-run." >&2
  exit 1
fi
cd "$SRC"

echo "==> Production, origin/site and this copy are the same history"
# Production is a direct upload from whichever copy runs this script, so this
# is the only thing that stops a deploy from replacing someone else's newer
# work. It did, more than once: see docs in DEPLOYING.md and ADR-0005 in the
# workspace. Refuses on a dirty tree, on commits origin/site has that HEAD
# lacks, and on a live deployment built from a commit HEAD does not contain.
# DEPLOY_FORCE="<reason>" downgrades the refusals to warnings.
python3 tools/deploy_provenance.py check || exit 1

echo "==> Bake the legal identity into every footer"
# Company name, registration number and contact details have to be visible in
# the served HTML, not injected by script — card acquirers check for them and a
# reviewer may read the page with JavaScript off. Runs before the asset bump so
# any page it rewrites gets a fresh hash.
python3 "$SRC/tools/render_identity.py" --write

echo "==> Bump ?v= on assets whose bytes changed"
# Must run before the checks, since it rewrites the pages. This is what makes
# the one-year cache on /assets/* safe: forgetting to bump is no longer possible.
python3 "$SRC/tools/bump_assets.py" --if-changed

echo "==> The stylesheet version has never been served with other bytes"
# /assets/* is immutable for a year, so a ?v= that production has already
# served must never carry different bytes. It did on 2026-09-29: the 09-07
# deploy bumped style.css to v59 at deploy time without committing the bump,
# the next line bumped its own copy 58 -> 59 as well, and a deploy would have
# left every returning visitor with the old stylesheet under the new pages.
# Compare against what production actually serves, not against git.
live_v=$(curl -s --max-time 15 "$DOMAIN/" | grep -o 'assets/style\.css?v=[0-9]*' | head -1 | sed 's/.*v=//')
local_v=$(grep -o 'assets/style\.css?v=[0-9]*' "$SRC/index.html" | head -1 | sed 's/.*v=//')
if [ -n "$live_v" ] && [ -n "$local_v" ] && [ "$local_v" -le "$live_v" ]; then
  live_css="$(mktemp)"
  curl -s --max-time 15 -o "$live_css" "$DOMAIN/assets/style.css?v=$local_v"
  if ! cmp -s "$live_css" "$SRC/assets/style.css"; then
    rm -f "$live_css"
    echo "    style.css?v=$local_v is already live with different bytes (production is on v$live_v)." >&2
    echo "    Raise ?v= past v$live_v -- e.g. edit tools/assets.json's style.css hash and re-run bump_assets.py." >&2
    exit 1
  fi
  rm -f "$live_css"
fi
echo "    local v$local_v, live v$live_v"

echo "==> Render per-page social cards"
# Every page used to declare the same og:image, so a link shared anywhere
# previewed as the same untitled cover. Cards are content-hashed, so a retitled
# page gets a new URL under the year-long immutable cache.
python3 tools/make_og.py || { echo "    social cards failed"; exit 1; }
python3 tools/point_og.py || { echo "    pointing pages at cards failed"; exit 1; }

echo "==> Refresh sitemap lastmod for pages whose content changed"
python3 "$SRC/tools/update_lastmod.py" --write

echo "==> The stylesheet keeps to the design standard"
# DESIGN.md: one type scale, one tracking set, five radii, three breakpoints,
# no raw colour outside :root, no undefined var(). Instant.
python3 tools/design_lint.py || { echo "    off-standard values -- see DESIGN.md"; exit 1; }

echo "==> Code samples fit their container"
python3 tools/code_overflow.py || { echo "    a code sample is cut off"; exit 1; }

echo "==> The site still works with scripts off"
python3 tools/nojs_check.py || { echo "    the no-script nav fallback is broken"; exit 1; }

echo "==> The markup actually parses"
# qa.py is regex-based and reported a clean run on four pages whose <th> tags
# contained literal backslashes -- the pattern it greps for matched inside the
# damage. A parser sees what a pattern cannot.
python3 tools/html_structure.py || { echo "    the markup is structurally broken"; exit 1; }

echo "==> The pages run without errors"
python3 tools/console_check.py || { echo "    a page throws in the browser"; exit 1; }

echo "==> Every check can still be reached"
# A gate whose condition is never evaluated reports a clean run forever. Five
# written tonight were in that state. Costs a quarter of a second.
python3 tools/gate_coverage.py tools/qa.py || { echo "    an unexplained dead check"; exit 1; }
python3 tools/gate_coverage.py tools/perf_check.py || { echo "    an unexplained dead check"; exit 1; }

echo "==> The checkout function's tests pass"
# functions/api/airwallex/intent.js ships with every deploy of this project,
# including deploys that only touch copy, and the money arithmetic it calls
# lives in payments/. Their 20 tests (package.json "test") were never run here.
if command -v node >/dev/null; then
  node --test payments/*.test.js >/dev/null 2>&1 \
    || { node --test payments/*.test.js 2>&1 | tail -20; echo "    payment tests failed -- not deploying" >&2; exit 1; }
  echo "    $(node --test payments/*.test.js 2>&1 | grep -E '^. pass' | sed 's/^. pass //') tests pass"
else
  echo "    node is not installed: cannot test the checkout function -- not deploying" >&2; exit 1
fi

echo "==> Every string on a Chinese page is translated"
# The Chinese edition (runixcloud.com) is rendered from these same pages; an
# English edit with no translation would ship a half-English page. Fails here,
# before anything is uploaded, naming the strings. CN_STALE_OK="<reason>" ships
# them in English instead. See i18n/README.md.
if [ -z "${CN_STALE_OK:-}" ]; then
  python3 tools/build_cn.py --check || { echo "    translate i18n/zh-CN.todo.json into i18n/zh-CN.json -- not deploying" >&2; exit 1; }
fi

echo "==> Pre-deploy checks"
# Source-level checks are cheap, so everything gets them.
python3 "$SRC/tools/qa.py" || { echo "qa.py failed — not deploying." >&2; exit 1; }
# Rendering every page at three widths takes minutes, which is too slow to sit
# in front of every deploy. This sample covers one page of each template —
# split hero, centred hero, left hero, article, docs, blog — which is where a
# shared-stylesheet regression shows up first. Run the full sweep by hand
# (python3 tools/visual_qa.py) after a change to tokens or layout.
if [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ]; then
  python3 "$SRC/tools/visual_qa.py" index.html plans.html about.html \
    docs/router.html blog/model-failover.html terms.html \
    || { echo "visual_qa.py failed — not deploying." >&2; exit 1; }
  # Uneven card rows and stranded words (owner's rule, 2026-10-31): the pages with
  # the most card grids and split heroes. Full sweep by hand: python3 tools/layout_qa.py
  python3 "$SRC/tools/layout_qa.py" index.html router.html solutions.html agents.html docs/index.html \
    || { echo "layout_qa.py failed — not deploying." >&2; exit 1; }
  # Homepage only: enough to catch a gross regression (an image without
  # dimensions, a stylesheet that doubled) without adding half a minute to
  # every deploy. Run the full set by hand after a change to assets.
  python3 "$SRC/tools/perf_check.py" index.html \
    || { echo "perf_check.py failed — not deploying." >&2; exit 1; }
else
  echo "    (no Chrome here — skipping the render checks)"
fi

echo "==> Record what the builders rewrote"
# Everything above may have rewritten pages (identity, ?v=, social cards,
# lastmod). Commit it before upload so the commit wrangler stamps on the
# deployment is the tree that ships. On 2026-09-07 these rewrites shipped
# uncommitted, and the next line re-used style.css?v=59 for different bytes.
python3 tools/deploy_provenance.py record || exit 1

echo "==> Stage public files"
rsync -a \
  --exclude '.git' --exclude '.wrangler' --exclude 'node_modules' \
  --exclude 'payments' --exclude 'package.json' --exclude 'package-lock.json' \
  --exclude 'README.md' --exclude 'deploy.sh' --exclude '.DS_Store' --exclude '.gitignore' \
  --exclude 'scheduled' --exclude 'tools' --exclude 'i18n' \
  `# 2026-09-06: the list named README.md specifically, so every other repo
   # document shipped. Verified against the live site that day: /PRODUCT.md,
   # /PRICING-FRAMEWORK-GAP.md, /.impeccable/config.json and
   # /.impeccable/surfaces/index-html.md all returned 200 to anyone who asked.
   # Repo docs are internal — product constraints, pricing gaps and design
   # strategy — and none of them is a page. Exclude the class, not the file.` \
  --exclude '*.md' --exclude '.impeccable' \
  `# Check tools write temp pages into the site root and clean them up in a
   # finally block -- which SIGKILL skips. A killed visual_qa left a
   # zero-byte _vqa.html here tonight. qa.py catches it and aborts the
   # deploy, which is the real guard; this is the second line.
   #
   # 2026-09-02: the two --include lines are load-bearing. _headers and
   # _redirects are the only two filenames Cloudflare Pages reads for response
   # headers and redirects, and both begin with an underscore, so the broad
   # exclude below was dropping them from every deploy. Verified against the
   # live site: no Content-Security-Policy, no HSTS, no X-Frame-Options, no
   # Referrer-Policy, no Permissions-Policy, no immutable cache on /assets, and
   # all four redirects in _redirects returning 404 instead of 301 -- /gateway
   # among them, which is where the product lived before it was renamed to
   # /router, so old inbound links were landing on a 404.
   #
   # rsync takes the first matching rule, so these must stay above the exclude.` \
  --include '_headers' --include '_redirects' \
  --exclude '_*' \
  "$SRC/" "$STAGE/"
echo "==> Render and verify the in-place Chinese edition (/zh/) and sitemap-zh.xml into stage"
python3 "$SRC/tools/build_cn.py" --out "$STAGE/zh" --target subpath --sitemap "$STAGE/sitemap-zh.xml"
python3 - "$STAGE/zh" "$STAGE/sitemap-zh.xml" <<'PY'
import pathlib, sys, xml.etree.ElementTree as ET
from html.parser import HTMLParser
zh_dir, sm_file = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
tree = ET.parse(sm_file)
locs = tree.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
assert len(locs) >= 25, f"sitemap-zh.xml too small: {len(locs)}"
htmls = sorted(zh_dir.rglob("*.html"))
assert len(htmls) == len(locs), f"zh html count ({len(htmls)}) != sitemap-zh ({len(locs)})"
for p in htmls:
    s = p.read_text(encoding="utf-8")
    assert 'lang="zh-CN"' in s and 'hreflang="zh-Hans"' in s, f"{p}: missing zh lang/hreflang"
    HTMLParser().feed(s)
print(f"    verified {len(htmls)} /zh/ HTML pages and sitemap-zh.xml ({len(locs)} URLs)")
PY
echo "    $(find "$STAGE" -type f | wc -l | tr -d ' ') files"

echo "==> Deploy to Cloudflare Pages project $PROJECT (branch $PROD_BRANCH)"
# Without an explicit branch wrangler uses the checked-out git branch, which
# lands on a preview URL and leaves the custom domain on the old build.
npx --yes wrangler@4 pages deploy "$STAGE" --project-name="$PROJECT" \
  --branch="$PROD_BRANCH" --commit-hash="$(git rev-parse HEAD)" \
  --commit-message="$(git log -1 --format=%s)" --commit-dirty=false

echo "==> Publish the deployed commit to origin/site"
# Right after the upload, before verification: if verification fails, the
# broken tree is still what production serves, and origin/site must say so.
# A rejected push means someone pushed meanwhile; the script ends non-zero
# and says how to reconcile.
push_fail=0
python3 tools/deploy_provenance.py push || push_fail=1

fail=0
echo "==> Verify from outside"
# This used to be a per-path retry loop that called a 404 a failure the moment
# it saw one. Cloudflare edge nodes pick up a build at different times, so a
# single probe disagrees with the next one for about a minute after upload, and
# the loop cried wolf on four separate deploys tonight. tools/verify_live.py
# probes every path three times with a gap and only reports a failure when the
# answer is consistently wrong — a flicker is reported as propagation, which is
# what it is. A gate that is wrong this often gets ignored, which is worse than
# not having it.
python3 "$SRC/tools/verify_live.py" || fail=1

# Paths returning 200 says nothing about headers or redirects, and for a long
# time both were absent while every gate here stayed green: the rsync exclude
# above dropped _headers and _redirects from the bundle, so the site served no
# CSP, no HSTS, no X-Frame-Options, no Referrer-Policy, no Permissions-Policy,
# no immutable cache on /assets, and answered 404 on all four redirects. This
# reads both files and checks each claim against the live origin, so the same
# class of silence cannot pass unnoticed again. Its negative control is
# `--base https://example.com --attempts 1`, which reproduces exactly that
# failure list.
python3 "$SRC/tools/verify_headers.py" || fail=1

# A 200 only proves something is served. Compare what is served with what was
# built — and retry, because the edge takes up to a minute to catch up and a
# check run immediately after upload reports the previous build.
check_content() {
  local label="$1" expected="$2" actual_cmd="$3" actual
  for attempt in 1 2 3 4 5 6; do
    actual=$(eval "$actual_cmd")
    if [ "$actual" = "$expected" ]; then
      printf '    %-22s match\n' "$label"
      return 0
    fi
    sleep 10
  done
  printf '    %-22s MISMATCH after 60s\n      expected: %s\n      live:     %s\n' \
    "$label" "$expected" "$actual"
  return 1
}

check_content "index <title>" \
  "$(grep -o '<title>[^<]*</title>' "$SRC/index.html" | head -1)" \
  "curl -sL --max-time 15 '$DOMAIN/' | grep -o '<title>[^<]*</title>' | head -1" || fail=1

check_content "index <h1>" \
  "$(grep -o '<h1>.*</h1>' "$SRC/index.html" | head -1)" \
  "curl -sL --max-time 15 '$DOMAIN/' | grep -o '<h1>.*</h1>' | head -1" || fail=1

# Check the URL the pages actually request, not the bare one. Since /assets/*
# became immutable for a year, the unversioned URL is frozen at whatever was
# cached when the policy landed — and nothing references it, so it can differ
# from the deployed file forever. Checking it reported a failed deploy on a
# deploy that was entirely correct.
css_ref=$(grep -o 'assets/style\.css?v=[0-9]*' "$SRC/index.html" | head -1)
check_content "assets/style.css size" \
  "$(wc -c < "$SRC/assets/style.css" | tr -d ' ')" \
  "curl -sL -o /dev/null -w '%{size_download}' --max-time 15 '$DOMAIN/$css_ref'" || fail=1

# whatever the pages point at socially has to actually exist
og=$(grep -o 'og:image" content="[^"]*"' "$SRC/index.html" | head -1 | sed 's/.*content="//;s/"$//')
if [ -n "$og" ]; then
  check_content "og:image reachable" "200" \
    "curl -sL -o /dev/null -w '%{http_code}' --max-time 15 '$og'" || fail=1
fi
# the reserved commerce layer must not be reachable
for path in /payments/money.js /package.json; do
  code=$(curl -sL -o /dev/null -w '%{http_code}' --max-time 15 "$DOMAIN$path")
  printf '    %-20s %s (expect 404)\n' "$path" "$code"
  [ "$code" = "404" ] || fail=1
done
# in-place Chinese subpath, AI discovery files and official PDF brochures must return direct HTTP 200 (with edge retry, no -L masking redirects)
for path in /zh/ /zh/about /zh/resources /zh/region /zh/llms.txt /entity.json /sitemap-index.xml /sitemap-zh.xml \
  /assets/brochures/Runix-AI-Inc-Company-Profile.pdf \
  /assets/brochures/Runix-Cloud-Limited-Company-Profile.pdf; do
  code=""
  for attempt in 1 2 3; do
    code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 15 "$DOMAIN$path")
    [ "$code" = "200" ] && break
    sleep 6
  done
  printf '    %-56s %s (expect 200)\n' "$path" "$code"
  [ "$code" = "200" ] || fail=1
done

[ "$fail" = "0" ] && echo "==> Deploy OK" || { echo "==> Deploy FAILED verification"; exit 1; }

echo "==> Tell the search engines what changed"
# Placed after verification so the pages announced here have been seen serving.
# Submits what update_lastmod.py dated today, which it decides by content hash
# rather than mtime. Exit status is swallowed: the site is already live at this
# point, and a search-engine ping failing is not worth a red run.
python3 "$SRC/tools/indexnow.py" --extra-sitemap "$STAGE/sitemap-zh.xml" || true

echo "==> Keep the product sub-domains in step"
# They embed their own copy of assets/, so every stylesheet change here leaves
# them behind. Re-deploying them was a separate command someone had to remember,
# and it was missed twice -- five live domains served two-versions-old CSS.
if ! ./tools/subsite_drift.sh; then
  ./tools/deploy_subsites.sh || echo "    sub-domain re-deploy failed -- run tools/deploy_subsites.sh"
fi

echo "==> Deploy the Chinese edition from the same commit"
# runixcloud.com is these pages in Chinese; shipping both from one run is what
# keeps them one site. A failure here leaves the English site live and says so.
./tools/deploy_cn.sh || echo "    Chinese edition deploy failed -- run tools/deploy_cn.sh"
# Once runixcloud.com's ICP filing is approved (tools/i18n.py ICP_NUMBER), the
# same commit also goes to the Hangzhou server that serves the domain.
if [ -n "$(python3 -c 'import sys; sys.path.insert(0, "tools"); from i18n import ICP_NUMBER; print(ICP_NUMBER)')" ]; then
  ./tools/deploy_cn_aliyun.sh || echo "    runixcloud.com deploy failed -- run tools/deploy_cn_aliyun.sh"
fi

# Production is fine at this point; only git is behind. Finish every step
# above first (a push race should not also leave the sub-domains stale), then
# fail the run so nobody mistakes it for done. 2026-10-31: the first run that
# hit this ended on "FAILED verification" with every check green.
if [ "$push_fail" != "0" ]; then
  echo "==> Deployed and verified, but origin/site does not have the deployed commit yet."
  echo "    git pull --no-rebase origin site && git push origin HEAD:site"
  exit 1
fi
