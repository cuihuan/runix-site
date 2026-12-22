# Runix Lab design standard

Version 9, 2026-12-22. This file is the standard; `assets/style.css` is its
implementation and `tools/design_lint.py` is its enforcement. `deploy.sh`
refuses to ship a stylesheet that breaks a rule the lint can check, so a rule
written here without a check is a wish, and the rules below say which is which.

The site sells infrastructure to engineers and the people who sign for them.
The design has one job: make a dense, literal page easy to read and easy to
trust. It borrows from people who solved that problem before us, and each
borrowing below ends in a rule that can be checked.

## 1. Principles, and the rule each one becomes

| Source | Idea | Rule on this site |
|---|---|---|
| Dieter Rams, *Ten principles for good design* (no. 10: "as little design as possible") | Less, but better | Every element does one job. A page states a product's layer and status once (the product bar), not in a bar, a chip and a badge. No decorative badges, no gradients on text, no icons that repeat their label. |
| Josef Müller-Brockmann, *Grid Systems in Graphic Design* (Swiss / International Typographic Style) | The grid carries the page; hierarchy comes from size and position, not ornament | 1200px of content with 24px gutters. Flush-left text, except for the narrow home hero and closing call to action. |
| Robert Bringhurst, *The Elements of Typographic Style* (modular scale) | Sizes come from a scale, like notes from a key | Twelve font sizes (section 3). No other size may appear in the stylesheet. **Checked.** |
| Gestalt psychology (proximity, common region) | Things close together read as one group | Spacing comes from a 4px scale, and the gap inside a group is always smaller than the gap between groups: label to title 12, title to lede 16, block to block 48, section to section 96 (64 under 920px). |
| Edward Tufte, *The Visual Display of Quantitative Information* (data-ink ratio) | Every drop of ink should carry data | Tables use hairlines only: no zebra stripes, no filled headers, no vertical rules. Numbers are tabular. Diagrams have no shadows. |
| Jakob Nielsen, *10 usability heuristics* (no. 4: consistency and standards) | The same thing looks the same everywhere | One component per job, one look per component, on every page and in both languages. Tokens only. **Checked.** |
| Doug McIlroy, the Unix philosophy | Do one thing well; compose | Components are small and single-purpose (a label, a card, a chip) and pages are compositions of them. It is also the brand: the stack is drawn the way Unix is described, one layer per idea. |
| W3C, *WCAG 2.2* level AA | Readable by everyone | Text contrast 4.5:1 (3:1 at 24px and up), targets 24px, nothing under 12px, every page works with JavaScript off. **Checked** (`check_contrast.cjs`, `visual_qa.py`, `nojs_check.py`). |

## 2. Colour

Colour is a signal, not decoration. There are three signals and a neutral ramp.

| Token | Value | Use, and only this use |
|---|---|---|
| `--ink` | #141517 | Headings, primary text, the primary button |
| `--ink-2` | #494d55 | Body copy, ledes |
| `--ink-3` | #5e6470 | Meta text, structural labels, table row heads |
| `--ink-meta` | #505762 | Meta text on a tinted surface |
| `--ink-4` | #8a919c | Disabled and decorative strokes only, never text |
| `--bg`, `--surface` | #ffffff | Page and card background |
| `--bg-alt` | #f6f7f9 | Alternate section band |
| `--line`, `--line-2` | 7% and 11% ink | Hairlines; `--line-2` for card borders |
| `--indigo` / `--indigo-ink` | #1255d4 / #1648af | **Accent:** cobalt for the orbit mark, links, section numbers and the "New" tag. `--indigo-ink` on tinted surfaces |
| `--cyan-text` | #08748d | **State: live.** The "available" status and its dot, a "yes" in a table. Never a label |
| `--danger`, `--warn` | #b3261e, #c2410c | **State: error, warning.** Form errors, a failed node in a diagram |
| `--panel` and `--on-panel-*` | #0b0e14 and four greys | The dark surfaces: code samples, the compute plinth, the closing band |
| `--code-*` | three hues | Syntax colours inside `--panel` only |

Rules:
- No raw colour value outside `:root`. **Checked** (hex; `rgba()` tints are the
  known exception, listed in section 9).
- A label (mono caps) is `--indigo-ink` when it numbers or introduces a
  section, `--ink-3` when it names a structure (a table, a menu group, a footer
  column). Cyan is never a label colour. **Checked for the classes in section 6.**

## 3. Type

Face: Archivo (self-hosted, 400 to 800), system mono for code and labels. For
Chinese, the platform's own CJK face (PingFang SC, Hiragino Sans GB,
Microsoft YaHei, Noto Sans CJK SC), section 8.

The scale, roughly a major third from 12 to 60, rounded to whole pixels:

| Token | Size | Use |
|---|---|---|
| `--text-2xs` | 12px | Mono labels, status, tags. The floor: nothing is smaller |
| `--text-xs` | 13px | Meta, captions, menu descriptions, code inside tables |
| `--text-sm` | 14px | UI text: nav, buttons, tables, chips |
| `--text-md` | 15px | Card body, dense prose |
| `--text-base` | 16px | Body |
| `--text-lg` | 18px | Ledes, card titles |
| `--text-xl` | 20px | Small section titles |
| `--text-2xl` | 24px | h3 |
| `--text-3xl` | 30px | h2 under 920px |
| `--text-4xl` | 38px | Page h1 under 920px, product h1 on a phone |
| `--text-5xl` | 48px | h2, page h1 |
| `--text-6xl` | 60px | Product h1 |
| `--text-display` | 96 / 80 / 68 / 56px | The home name, stepping down at 1200 / 920 / 560px |

Rules:
- Only these sizes. **Checked**, including inside `font:` shorthands and inline styles.
- Display weight 600, supporting home headline 540, component titles 600 to 650, body 400.
- All tracking tokens resolve to zero. Use the type scale and line length to
  fit the content rather than tightening the font or sizing it in viewport units.
- Sentence case for every heading and button. Caps only on mono labels of
  one to three words.
- Headings balance (`text-wrap: balance`), paragraphs avoid a one-word last line
  (`text-wrap: pretty`); `layout_qa.py` fails a heading, label or button that
  strands a word. **Checked.**

## 4. Space, shape, depth

- Spacing steps: 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 96, 128. Section padding
  is 96px, 88px under 920px, 64px under 560px.
- Radius: `--radius-xs` 6px (inline chips inside text, code), `--radius-sm`
  8px (small panels), `--radius` 8px (cards, menus, tables), `--radius-lg`
  12px (large figures), `--radius-pill` (buttons, chips, tags),
  `50%` (dots). **Checked.**
- Depth: hairlines carry structure. A shadow is allowed only on something that
  floats over the page (the Products menu, the at-a-glance panel, a code
  window): `--shadow` or `--shadow-float`. Cards in a grid have no shadow.
- Breakpoints: 560px (phone), 920px (tablet), 1200px (wide). `max-width` uses
  the number, `min-width` the number plus one. **Checked.**

## 5. Layout

- The home hero pairs the product name with an unframed illustration of the five
  software layers. The text is first and centres below 921px. The same layers
  appear individually beside the product descriptions. Both WebPs are local,
  decorative offline renders, not new hardware offerings or runtime canvases.
  Change the versioned filenames and CSS references together when replacing them.
- Product and layer heroes put the introduction beside an open specification
  table. Other pages use a left-aligned eyebrow, h1, lede and optional actions.
- Use open rows and hairlines in the product, blog and document indexes. In the
  home product grid, align status and link rows across products with subgrid.
  Respect reduced motion for hover effects and anchor navigation.
- Section head: optional numbered label, h2, optional lede. Two columns on a
  wide screen (h2 left, lede right), **both aligned to the top**; one column
  under 920px. A lede longer than about 60 words goes under the h2 instead.
- Rows of cards are one height; the last line of each card (status, link)
  sits on the bottom edge. **Checked** (`layout_qa.py`, 3px tolerance).
- One look per component across the whole site: `tools/design_audit.mjs`
  renders every page and lists each component's distinct computed styles
  (headlines, labels, buttons, cards). It is how the 18px section labels were
  found; run it after any layout change.

## 6. Components

| Component | Spec |
|---|---|
| Header | 64px, sticky, translucent white. Brand left; Products menu, Solutions, Pricing, Docs, Company, the language link (once the Chinese edition is live, `i18n.ZH_LIVE`); one primary action ("Contact sales") right. |
| Products menu | One row per layer: a 160px label column (`05 AGENTS`), then products two to a row. A layer's hub link ("Agents by domain") is a full-width row under that layer's products, never in the label column, so every row is as tall as its products and no taller. Footer link "The whole stack". |
| Product bar | Under the header on product and hub pages: name, layer, status, section links, the page's own primary action. It is where layer and status are stated; the hero does not repeat them. A bar whose action is the same as the header's ("Contact sales") omits it. |
| Label | `font: 600 var(--text-2xs)/1.3 var(--mono)`, `--track-label`, uppercase. Section numbers `02 · Capabilities` are labels. |
| Status | Three literal states, one look each: **available** (cyan, with a dot), **early access** (indigo), **in development** (ink-3). The qualifier under it ("by engagement") is ink-3 lower case. The words come from `tools/stack.py` and nowhere else. |
| Button | Pill. Primary: ink fill, white text, hover `--ink-hover`. Secondary: white with a `--line-2` border. 54px tall (52px full-width in a plan card), 36px in bars. One primary per view. |
| Card | `--surface`, 1px `--line-2`, `--radius`, padding 34px 32px, no shadow. Title `--text-lg` 650, body `--text-md` `--ink-2`, link last and on the bottom edge. Cells of a joined grid (`.fcell`) share the padding and drop the radius. |
| Chip | Pill, 1px `--line-2`, `--text-sm`. A chip that is a link says so with an arrow. |
| Tag | "New": mono `--text-2xs`, indigo on a 8% indigo tint, pill. At most one per product. |
| Code window | `--panel`, `--radius-sm`, a title bar with the command's purpose. Code is never cut off at 1440px (`code_overflow.py`). |
| Table | Hairlines only, row heads `--ink-3`, wrapped for horizontal scroll on a phone. |

## 7. Writing

The voice is literal, and the design keeps it that way (see `PRODUCT.md`):
statuses are the words in `stack.py`; no invented figures, customers or
service levels; a number on the page links to where it came from; no em
dashes in published copy. Headlines name the thing ("The AI file system for
object storage"), they do not tease it.

## 8. Two languages

`runixcloud.io` is English, `runixcloud.com` is Chinese, and they are the same
site: the same HTML, the same stylesheet, the same builders. `tools/build_cn.py`
renders the Chinese edition from the English pages and the string catalog in
`i18n/zh-CN.json`; a page ships in Chinese only when every string on it is
translated, so an English change cannot drift silently (see `i18n/README.md`).

Chinese typography rules, applied under `:lang(zh)`:
- System CJK face stack; Archivo still sets Latin words and numbers.
- No negative tracking on headings (it collides CJK glyphs); headings at the
  same size and weight.
- Body line height 1.8, headings 1.3.
- `word-break: auto-phrase` so lines break between words, not inside them.
- No italics. Full-width punctuation. A space between Chinese and Latin text or
  numbers (`Runix FS 是一个文件系统`), as the Chinese copywriting guidelines ask.
- Mono labels are not upper-cased words in Chinese; they keep their numbers
  (`02 · 能力`).

## 9. Known debt (not yet checked)

- `rgba()` tints are written inline (about 60). They should become tokens.
- Spacing values are not linted; the scale in section 4 is followed by
  convention.
- `style.css` is still ordered by when each pass landed, not by component.
  Reordering it is a pure refactor and should be done as one change with
  `visual_qa.py` before and after.
- Version 8 (2026-12-21) adds the high-contrast dark proof band (`.section-dark`
  + `.proof-grid` using `--panel` / `--panel-raised` / `--on-panel-*` tokens),
  a hairline-divided two-column layout for solo product bands (`.pcard:only-child`),
  equal-height brochure cards (`.brochure-card`), a symmetric 3-column future
  agent track grid (`.next-grid`), and the bordered pill language switcher
  (`.nav-lang`) linking seamlessly between `/` and `/zh/`.
- Version 9 (2026-12-22) replaces the legacy `.pmap` product map with the
  first-principles AI Operating System Master Canvas (`.os-canvas`), introducing
  a four-tier visual maturity taxonomy (`Open Access` cyan, `Early Access`
  indigo, `Whitelist` hairline, `OS Blueprint` dashed), left Unix-analogy rails,
  zero-duplication peer-level module grids (`.os-cols-3` / `.os-cols-2`), the
  three-column Start Today matrix (`.start-grid`), live cloud model family chips
  (`.model-chips-live`), and per-layer architectural blueprint callouts
  (`.bp-callout`).
