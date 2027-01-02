# site/tools

Everything here runs from the site root (`cd site && python3 tools/<name>.py`).
Nothing in this directory is deployed — `deploy.sh` excludes it.

Most of these are **one-shot builders**: they made a change once, they are
idempotent, and they exist so the change is reproducible and its reasoning is
written down next to it. A few are **checks you run repeatedly**. The
difference matters, so they are separated below.

---

## Run on every deploy (wired into `deploy.sh`)

| Tool | What it does | Fails the deploy? |
|---|---|---|
| `deploy_provenance.py check` / `record` / `push` | Production, origin/site and the deploying copy stay one history: refuses a dirty tree, a copy behind origin/site, or a live build HEAD does not contain; commits the deploy-time rewrites before upload; pushes the deployed commit after it. `test_deploy_provenance.sh` runs every case offline. | **yes** |
| `node --test payments/*.test.js` | The checkout function (`functions/api/airwallex/intent.js`) and the money arithmetic under `payments/` ship with every deploy; their tests run before upload. | **yes** |
| `update_lastmod.py --write` | Bumps sitemap `lastmod` only for pages whose *content* hash changed. Never on an asset-version bump. | no |
| `qa.py` | Source-level checks: structure, meta, JSON-LD validity and FAQ/visible-copy agreement, link and anchor resolution, nav consistency, sitemap coverage, forbidden claims, mailto routing, product-status consistency, description length. | **yes** |
| `visual_qa.py` (6-page sample) | Renders in Chrome at 375/768/1440 — overflow, sub-12px text, target size, anchors under the sticky header, WCAG AA contrast, link distinguishability. Also counts how many elements each selector-based detector examined and fails if any examined none: a detector that matches nothing reports nothing and reads as coverage. | **yes** |
| `layout_qa.py` (5-page sample) | Renders in Chrome at 375/768/1440 and fails on boxes side by side in one row whose heights differ by more than 3px, a heading or label whose last line is one short word, and a button, chip or status whose text wraps. `python3 tools/layout_qa.py https://...` checks a live page of another site (ai4s, cyberdata, vpn). Reports how many rows and texts it examined and fails if it examined none. | **yes** |
| `perf_check.py index.html` | Page weight, request count, LCP, and images without reserved space. | **yes** |
| `make_og.py` | Renders each page's own 1200x630 social card in Chrome, only for cards whose text changed. Measures every card's layout in one batch run first and refuses to ship a set where every card measures identically. | **yes** |
| `point_og.py` | Rewrites `og:image`/`twitter:image` to that card, versioned by the card's content hash. | **yes** |
| `subsite_drift.sh` | Probes each product sub-domain twice and exits 1 if it serves a different stylesheet, or different copy, from the main site. Copy is compared against the local source file rather than the live main site, because this runs straight after a deploy when the edge may still be serving the previous build — comparing two live URLs compared stale against stale. The compared range is `</header>` to `<footer>`, not `<main>`: the hero sits outside `<main>` on every product page. `deploy.sh` re-deploys them itself when it fires, so the mirror stays a mirror without anyone remembering a second command. | no (triggers a fix) |
| `code_overflow.py` | Renders every page with a `<pre>` at 1440px and fails on any code sample cut off by its container. Desktop only — horizontal scroll is the right answer on a phone. | **yes** |
| `verify_live.py` | After upload: every path, three rounds, flicker reported as propagation rather than breakage. | **yes** |

## Run on a schedule

`daily_check.sh` bundles the periodic checks into one read-only run against
production — nothing it does changes anything, so it is safe unattended. It
verifies every path is serving, that `/security`'s TLS claim is still true,
that the pages pass their own checks, that the gateway still answers 401 to an
unauthenticated call, and that no certificate is inside 14 days of expiry.
Exit code is non-zero if anything failed.

    crontab -e
    17 9 * * *  <repo>/tools/daily_check.sh >> /tmp/runix-daily.log 2>&1

Run it where the network is plain. On 2026-10-31 a run from the Mac reported 41
of 124 cited sources unreachable (status 000 from GitHub, Hugging Face,
Google); the same URLs answered 200 from the server. The Mac's proxy split
was failing the connections, not the sources.

As of 2026-10-31 it is not scheduled on any machine (the path that used to sit
here, `AI/runix/site`, no longer exists). A launchd job cannot read a
repository under `~/Desktop` (macOS privacy protection), so schedule it from a
clone outside Desktop, or call it from the workspace patrol.

Certificates were 77-87 days out when this was written; the check is there
because a lapsed certificate takes everything down and gives a month of
warning nobody is watching for.
| `link_rot.py` | Probes every external source we cite (published pages and drafts) twice and reports any that stop resolving. Wired into `daily_check.sh`: a deploy cannot break a link on another company's site, but time can. |

## Product sub-sites (five Pages projects + AWS Marketplace fs. control plane)

`build_subsites.py <outdir>` rebuilds the product landing pages as standalone
sites, one Pages project each (`MAP` in that file is the list). `deploy.sh`
re-deploys them itself when `subsite_drift.sh` finds them behind; by hand:

    CLOUDFLARE_API_TOKEN=... tools/deploy_subsites.sh

That builds the five active Pages subsites, deploys them with the commit they were built from, and
verifies the domains afterwards.
`daily_check.sh` compares each subdomain's CSP and cache headers against the
main site's and tells you when they have drifted, so this is not something you
have to remember.

| Project | Domains |
|---|---|
| `runix-gateway` | gateway.runixcloud.io only, which 301s to runixcloud.io/router through a Pages Function (`_redirects` cannot match a hostname). router.runixcloud.io is the console and API host, not a Pages project. |
| `runix-comic` | comic.runixcloud.io |
| `runix-code` | code.runixcloud.io |
| `runix-data` | data.runixcloud.io |
| `runix-fs` (retired) | `fs.runixcloud.io` is now the AWS Marketplace control plane on `superkiro-aws` (`/` 302s to `runixcloud.io/fs`; `/health/live` 200), not a Pages project. |
| `runix-models` | models.runixcloud.io (added 2026-09-30) |

**They also carry `_headers`, so a change to the CSP or cache policy on the main
site does not reach them until they are rebuilt.** That gap was live for about
fifteen minutes after the CSP went in.

Each is one page whose canonical points at the main site, so they never compete
with it in search. The builder exits non-zero if any internal link is left
pointing at the subdomain — which is what caught it after the main site moved
to clean URLs and every rewrite pattern silently stopped matching.

## Run by hand, regularly

| Tool | What it does |
|---|---|
| `nojs_check.py` | Lifts the `<noscript>` nav stylesheet out of each page, applies it as an ordinary stylesheet, and checks at 375px that every nav link becomes visible, the hamburger is hidden, and nothing scrolls sideways. Verifies the part we wrote; `<noscript>` activation itself is browser behaviour. Blocking scripts with CSP does **not** test this — CSP stops execution while the scripting-enabled flag stays on, so `<noscript>` remains inert. |
| `falsify_suite.sh` | Re-proves all eleven gates added tonight through `falsify.py` in one run, leaving the tree clean. "It fired once when I wrote it" is not durable evidence — roughly a quarter of tonight's hand injections did not land where I assumed. Run after touching `qa.py`, or when a gate starts looking suspiciously quiet. |
| `falsify.py` | Injects a defect, runs a check, restores the file, and refuses to call it a success unless the gate actually fired for the right reason. Enforces the three rules tonight's failures needed: the file must really change, the change must land inside the region the check scans, and a non-zero exit caused by a port clash or a traceback is reported as environment noise rather than a finding. Usage: `tools/falsify.py <file> <old> <new> --check "<cmd>" [--scope-start S --scope-end E] [--expect TEXT]`. |
| `console_check.py` (also on every deploy) | Renders seven representative pages and fails on any JavaScript error, unhandled rejection, failed subresource load, or CSP violation. Cloudflare's edge-injected analytics beacon is excluded, since it is absent when serving locally and a failure to load it here would say nothing about production. |
| `html_structure.py` (also on every deploy) | Parses every page and reports what a regex cannot see: unclosed or mismatched elements, duplicate ids, attribute values containing a quote or backslash, and `aria-labelledby`/`for`/`href="#..."` pointing at an id that does not exist. Written after qa.py passed four pages whose `<th>` tags held literal backslashes. |
| `gate_coverage.py` (also on every deploy) | Traces a check script (`qa.py` by default, any script as an argument) and reports any check whose condition is never evaluated against the current site. Five gates written tonight could not fire when first written and every one reported a clean run; hand-falsification catches that for new gates, this is the net for the ones already in the file. Unreachable checks that are dead by absence rather than defect go in `gate_coverage_allow.txt` with the reason; anything else fails the deploy. Reaching a condition is not the same as being able to fail it, so this narrows where to look — it does not replace injection. |


| Tool | When | Why |
|---|---|---|
| `visual_qa.py` (no args) | after any change to tokens or layout | the 6-page deploy sample is a smoke test, not coverage |
| `perf_check.py` (no args) | after changing assets | measures every template, not just the homepage |
| `check_tls.py` | monthly | `/security` publishes a TLS claim; the policy lives at the edge and nothing here would notice it changing |
| `verify_live.py` | any time the site looks wrong | distinguishes a real failure from edge propagation |
| `check_idempotent.sh` | Re-runs every applied builder and fails if any of them changes anything. Idempotence is load-bearing here: a builder that edits on every run silently reverts later work. |

## Content workflow

| Tool | Use |
|---|---|
| `make_page.py` | build a new page reusing the real chrome (imported by the builders below) |
| `publish.py <slug>` | move `scheduled/<slug>.html` into `blog/`, stamp today's date, rebuild index, sitemap, feed and llms.txt |
| `build_blog_index.py` | rebuild the index and the blog half of the sitemap |
| `build_feed.py` | regenerate `/feed.xml` from each post's own Article schema |
| `refresh_llms_txt.py` | regenerate the writing section of `/llms.txt` from the posts |
| `add_related.py` | add a curated related-reading block to a post (edit the map inside first) |
| `sync_schema.py` | rebuild FAQPage blocks from each page's visible questions |
| `bump_assets.py --if-changed` | bump `?v=` only on assets whose bytes moved (deploy.sh runs this); plain `bump_assets.py` still bumps everything |

**There is a draft waiting**: `scheduled/open-source-gateway-continuity.html`.
It is finished and checked but deliberately unpublished — it names competitors,
which is a positioning decision. `python3 tools/publish.py
open-source-gateway-continuity` ships it. See `OSS-LANDSCAPE.md` for the
research behind it.

## The header nav

`flagship_nav.py` owns the header nav, the footer's Product column and the
no-script nav fallback on every page (2026-09-29). It rebuilds the whole
`<nav class="nav">` block, so a nav change is an edit to the lists at the top
of that file followed by one run -- never a hand edit to 60 pages. It is in
`check_idempotent.sh`'s list, so a hand edit that drifts from it shows up there.

## The product shell (2026-09-30 redesign)

Every product page is one template drawn from one definition. After editing
any of these sources, run the builders in this order from the site root; each
is idempotent and `check_idempotent.sh` proves it.

| Source | Builder | What it draws |
|---|---|---|
| `stack.py` (layers, products, statuses), `domains.py` (the six data domains) | `flagship_nav.py` | header menu grouped by layer, footer grouped by layer, the Runix Lab lockup |
| `stack.py` | `stack_build.py` | the home page's stack diagram, the layer locator on every product page |
| `product_template.py` (`PRODUCTS`: at-a-glance rows, specs, neighbours, start steps) | `product_template.py` | the product bar, the split hero with its panel, the example band, numbered section heads, the specifications table, works-with, how-to-start |
| `domains.py` | `build_domain_pages.py` | the six domain pages, on the same shell |
| `docs_shell.py` (`GUIDES`) | `docs_shell.py` | the docs sidebar by layer, breadcrumbs, the hub grouped by layer |
| `page_shell.py` (`PAGES`, `LABELS`) | `page_shell.py` | the page bar, eyebrow and numbered section heads on every non-product page: pricing, company, legal, blog, docs hub, payments |
| `models_catalog.json` | `build_models_catalog.py` | `/router-models`: every model Router routes to at its vendor's public list price, with the source page and the date the prices were read. Re-verify the prices (two independent fetches of each vendor's own page) before changing the data; a model whose vendor stops publishing a price comes out of the file, it is never guessed. Runs after `product_template.py` (it borrows the Router page's chrome) and before `page_shell.py` (which adds its bar) |

The design the shell implements is the canvas "Runix Lab Site Redesign"
(private; the person who owns the account can share it). Its rules in one
line: one shell, one rhythm; the stack is the map; dense where it counts;
literal statuses, no invented figures; contact first.

Generator pitfalls that were hit twice on the day the shell landed, so they
are worth naming: a builder that adds a class to `<main>` breaks every other
builder that looks for the bare `<main id="main">` tag (match the prefix);
and in a CSS grid where items have explicit columns but automatic rows,
sparse auto-placement pushes an item whose column is left of the cursor to
the next row (pin `grid-row` on all of them).

## The cross-cutting pages and the blog by layer (2026-10-07, v5)

| Source | Builder | What it draws |
|---|---|---|
| `stack.py` (`HUBS`, `AGENT_DOMAINS`, `QUALIFIER`) | `stack_build.py`, `flagship_nav.py` | the Agents row of the home stack by professional domain, a qualifier under every status ("running traffic", "by engagement"), the Agents hub in the Products menu, Solutions in the header and the footer, Roadmap in the footer |
| `solutions.py` (`SOLUTIONS`, `AGENTS_HUB`, `ROADMAP`) | `build_solutions.py` | `/solutions` and the six `/for-*` audience pages, `/agents` (the layer by domain), `/roadmap` (statuses from `stack.py`, the shipped list with the dates the site already publishes, no forward dates); also the home page's "Built for the team that calls" grid and roadmap summary between their markers, and the sitemap entries for every page it renders. Runs after `product_template.py`; these pages draw their own bar, so `page_shell.py` leaves them alone |
| each post's `<meta property="article:tag">` | `build_blog_index.py` | the blog index grouped by layer (Agents, Gateway, Models, Data, Infrastructure, Company) with a chip row, and the home page's "Writing, by layer" cards between its `<!--writing-->` markers. `tag_posts.py` tagged the posts written before the tag existed, once |
| every page that references `#org` or `#website` by `@id` | `add_org_graph.py` | one compact `@graph` with the Organization and WebSite nodes on every page, placed directly after the page's own JSON-LD blocks (and a preconnect hint for the analytics origin). Before it, 75 pages pointed `author`, `publisher` and `provider` at nodes that existed only on the home page, so a parser reading one page saw an author with no name. Builders that replace a page's structured data skip the `@graph` block; keep it that way |
| a JSON spec per post (`tools/posts/*.json`) | `write_post.py` | a draft in `scheduled/` with the Article, BreadcrumbList and FAQPage schema, the layer tag, the related-reading block and the closing callout. It refuses a spec that breaks the site's rules (a forbidden claim, a missing link, an em dash, a description over 160) before a gate ever sees it. `publish.py` stamps the date and rebuilds every surface |

## Design standard and the two editions (2026-11-27)

| Tool | What it does | Fails the deploy? |
|---|---|---|
| `design_lint.py` | Holds `assets/style.css`, inline `<style>` blocks and `style=""` attributes to `DESIGN.md`: sizes on the twelve-step type scale, tracking from six tokens, five radii, three breakpoints, no raw colour outside `:root`, no `var()` that is never defined, label colours by role. `--self-test` injects one violation of each kind and proves every check fires. | **yes** |
| `design_tokens.py` | One-shot: moved every raw value in the stylesheet onto the tokens (headline sizes chosen per selector, the rest to the nearest step). Idempotent. | no |
| `build_cn.py` | Renders the Chinese edition (runixcloud.com) from the pages in `i18n.py` and the catalog `i18n/zh-CN.json`. `--extract` writes what is untranslated to `i18n/zh-CN.todo.json`; `--check` fails while anything is; `--out DIR` renders; `--alternates` writes hreflang into the English pages once `i18n.ZH_LIVE` is true. See `i18n/README.md`. | **yes** (`--check`, unless `CN_STALE_OK`) |
| `deploy_cn.sh` | Renders the edition into a temp directory, checks its markup, deploys it to the Pages project `runix-cn` with the same commit as the English site, and verifies language, canonical and the redirect to English. `deploy.sh` runs it last. | no (reported) |
| `add_bench.py`, `ai_unix_copy.py` | One-shot content builders for the 2026-11-27 pass: the Runix Bench page, and the AI Unix / AI-native copy on the home page and /about. Idempotent. | no |

## Superseded builders

`open_self_serve_signup.py`, `numbered_product_system.py` and
`center_product_heroes.py` exit at their first line with a SUPERSEDED note.
The site has moved past what each of them builds, and re-running one would
regress it; they are kept because their docstrings are the record of why the
site took its earlier shape.

## One-shot builders (already applied; kept for reproducibility)

`add_closing_ctas.py` · `add_docs_nav.py` · `add_glossary.py` ·
`add_router_diagram.py` · `add_w4_pages.py` · `center_product_heroes.py` ·
`expand_about.py` · `fix_links.py` · `fix_orphans.py` · `fix_schema.py` ·
`wrap_tables.py` · `write_compat_post.py` · `write_deprecation_post.py` ·
`write_migration_post.py` · `write_regression_post.py` · `write_timeout_post.py` · `write_launch_checklist_post.py` · `write_dataflow_post.py` ·
`write_oss_risk_draft.py` · `build_subsites.py` · `add_crosslinks.py` ·
`add_lookup_toc.py` · `main_wraps_hero.py` ·
`add_related.py`

Each is idempotent and prints "nothing to do" on a second run. Read the
docstring before re-running one — several assert that a page still looks the
way they expect and will tell you if it does not.

---

## One convention these tools share

**A file whose name starts with `_` is a temp file.** The checkers write pages
into the site root to render them in an iframe and delete them in a `finally`
block, which a SIGKILL skips. Twice tonight a killed run left one behind: once
`deploy.sh` would have published it, and once `qa.py` reported twenty-seven
failures against it. Every tool that globs pages now skips `_*`, and rsync
excludes it.

## Two rules these tools were built under

**A check that cannot fail is worse than no check.** Two were shipped tonight
that looked green and tested nothing: the layout-shift gate scored 0 for a
page that visibly shifts, because headless Chrome completes layout before
painting; and every "phone width" test rendered at 500px, because Chrome
clamps its viewport and `--window-size=375` is silently ignored. Both were
found by deliberately breaking the thing the check was supposed to catch. Do
that for anything you add here.

**Measure before concluding.** Several findings tonight were artefacts of the
measurement, not the site: a contrast checker that read a 10%-alpha tint as a
solid fill and reported two perfectly legible elements as failures; a
sentence-scoped scan that reported three product-status inconsistencies that
did not exist, because card markup has no sentence punctuation; a lastmod
comparison that said all 45 pages changed, because the element it compared did
not exist in the baseline. Each would have caused a "fix" to something already
correct.
