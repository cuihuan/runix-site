#!/usr/bin/env python3
"""Draw the Runix Lab one-screen AI OS Architecture Blueprint from tools/stack.py.

  * The home page's AI OS blueprint (#platform), between <!--stack--> and
    <!--/stack-->: five layers of minimal keyword blocks with unified per-layer
    naming (no ampersands), subtle status dot/bar, click-to-inspect detail
    drawer (progressive enhancement; direct links with JS off), and a native
    <details> disclosure for planned OS Blueprint subsystems.
  * The layer locator above <h1> on every canonical product page.

Idempotent: a second run changes nothing. Run from the site root.
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from stack import (  # noqa: E402
    LAYERS, UNIX_ANALOGY, PRODUCTS, OS_MODULES, OS_BLUEPRINT, LAYER_OF,
)

START, END = "<!--stack-->", "<!--/stack-->"
GROUND = "Customer GPUs &middot; VPC &middot; S3 / GCS / Azure / MinIO &middot; Kubernetes (yours, not ours)"


def _plain(s):
    return s.replace("&nbsp;", " ").replace("&amp;", "and").replace("&ndash;", "-")


def _render_nodes(mods, indent, cols, extra_cls=""):
    i1 = indent + "  "
    cls = f"os-grid os-cols-{cols}" + (f" {extra_cls}" if extra_cls else "")
    out = [f'{indent}<ul class="{cls}">']
    for m in mods:
        tier = m["tier"]
        tlabel = m["tier_label"]
        short_plain = _plain(m["short"])
        kw_plain = _plain(m["kw"])
        out.append(
            f'{i1}<li><a class="os-node os-t-{tier}" href="{m["href"]}" '
            f'data-os-id="{m["id"]}" aria-expanded="false" aria-controls="os-p-{m["id"]}" '
            f'aria-label="{short_plain}: {kw_plain} ({tlabel})">'
            f'<span class="os-n-head"><i class="os-dot" aria-hidden="true"></i><b>{m["short"]}</b></span>'
            f'<span class="os-kw">{m["kw"]}</span>'
            f'</a></li>'
        )
    out.append(f'{indent}</ul>')
    return out


def home_stack(indent):
    i1, i2, i3, i4 = (indent + "  " * n for n in (1, 2, 3, 4))
    out = [
        f'{indent}<div class="os-canvas" id="platform">',
        f'{i1}<div class="os-head">',
        f'{i2}<p class="os-kicker">Runix Lab &middot; AI Operating System (AI Unix)</p>',
        f'{i2}<ul class="os-legend" aria-label="Access maturity tiers">',
        f'{i3}<li class="os-leg os-leg-open"><i aria-hidden="true"></i>Open Access</li>',
        f'{i3}<li class="os-leg os-leg-early"><i aria-hidden="true"></i>Early Access</li>',
        f'{i3}<li class="os-leg os-leg-wl"><i aria-hidden="true"></i>Whitelist</li>',
        f'{i3}<li class="os-leg os-leg-planned"><i aria-hidden="true"></i>Planned</li>',
        f'{i2}</ul>',
        f'{i1}</div>',
    ]

    drawer_panels = []
    bp_rows = []
    for key, num, name, _role in LAYERS:
        mods = OS_MODULES[key]
        main_mods = [m for m in mods if not m.get("subrow")]
        sub_mods = [m for m in mods if m.get("subrow")]
        row_cls = "os-layer os-layer-live" if key == "gateway" else "os-layer"
        unix = UNIX_ANALOGY[key]
        bp_name, bp_desc = OS_BLUEPRINT[key]
        bp_rows.append(
            f'{i4}<li><span class="os-bp-lno">L{num:02d}</span>'
            f'<div><strong>{bp_name}:</strong> {bp_desc}</div></li>'
        )

        out.append(f'{i1}<div class="{row_cls}" id="layer-{key}-map" data-layer="{key}">')
        out.append(
            f'{i2}<div class="os-rail">'
            f'<p class="os-lno"><span>{num:02d}</span>{name}</p>'
            f'<p class="os-unix">{unix}</p>'
            f'</div>'
        )
        out.append(f'{i2}<div class="os-body">')
        out.extend(_render_nodes(main_mods, i3, len(main_mods)))
        if sub_mods:
            out.extend(_render_nodes(sub_mods, i3, len(sub_mods), "os-subrow"))
        out.append(f'{i2}</div>')
        out.append(f'{i1}</div>')

        for m in mods:
            tier = m["tier"]
            tlabel = m["tier_label"]
            drawer_panels.append(
                f'{i2}<div class="os-detail" id="os-p-{m["id"]}" data-os-panel="{m["id"]}" hidden>\n'
                f'{i3}<div class="os-d-top">\n'
                f'{i4}<div class="os-d-id">'
                f'<span class="os-d-layer">Layer {num:02d} &middot; {name}</span>'
                f'<strong class="os-d-title">{m["name"]}</strong>'
                f'<em class="os-pill os-pill-{tier}">{tlabel}</em>'
                f'</div>\n'
                f'{i4}<button type="button" class="os-close" aria-label="Close details">&times;</button>\n'
                f'{i3}</div>\n'
                f'{i3}<p class="os-d-desc">{m["desc"]}</p>\n'
                f'{i3}<div class="os-d-foot">\n'
                f'{i4}<span class="os-d-meta">{m["meta"]} &middot; Planned: {bp_name}</span>\n'
                f'{i4}<a class="os-d-go" href="{m["href"]}">Open {m["short"]}&nbsp;&rarr;</a>\n'
                f'{i3}</div>\n'
                f'{i2}</div>'
            )

    out += [
        f'{i1}<div class="os-layer os-base">',
        f'{i2}<div class="os-rail"><p class="os-lno"><span>00</span>Compute</p></div>',
        f'{i2}<div class="os-body"><p class="os-ground">{GROUND}</p></div>',
        f'{i1}</div>',
        f'{i1}<div class="os-drawer" hidden>',
        *drawer_panels,
        f'{i1}</div>',
        f'{i1}<div class="os-foot">',
        f'{i2}<p class="os-hint">Click any block above to inspect details, or open its page directly.</p>',
        f'{i2}<div class="os-foot-links">',
        f'{i3}<a class="os-foot-link" href="/comic">Media: Runix Comic (Whitelist)</a>',
        f'{i3}<details class="os-bp-toggle">',
        f'{i4}<summary>OS Blueprint &middot; 5 Planned</summary>',
        f'{i4}<ul class="os-bp-list">',
        *bp_rows,
        f'{i4}</ul>',
        f'{i3}</details>',
        f'{i2}</div>',
        f'{i1}</div>',
        f'{indent}</div>',
    ]
    return "\n".join(out)


def eyebrow(key):
    _, _, name, _, layer, status, _ = PRODUCTS[key]
    num, lname = LAYER_OF[layer]
    bars = "".join('<i class="on"></i>' if n == num else "<i></i>"
                   for _k, n, *_ in LAYERS)
    return (f'<div class="prod-eyebrow"><span class="sl-row"><a class="stack-loc" href="/#platform">'
            f'<span class="sl-mini" aria-hidden="true">{bars}</span>'
            f'Layer {num:02d} \u00b7 {lname}'
            f'<span class="visually-hidden">: see the whole stack</span></a></span>'
            f'<span class="badge">{name} \u00b7 {status.capitalize()}</span></div>')


def place_eyebrow(t, key, rel, problems):
    new = eyebrow(key)
    m = re.search(r'<div class="prod-eyebrow">.*?</span></div>', t)
    if m:
        return t[:m.start()] + new + t[m.end():]
    name = PRODUCTS[key][2]
    h = re.search(r'<section class="split-hero">|<div class="page-hero\b', t)
    if not h:
        problems.append(f"{rel}: no hero to put the locator in")
        return t
    h1 = t.find("<h1", h.start())
    badge = re.compile(r'[ \t]*<span class="badge">' + re.escape(name)
                       + r' (?:·|&middot;) [^<]*</span>\n?')
    b = badge.search(t, h.start())
    nxt = t.find("<section", h.end())
    if h1 < 0 or not b or (nxt > 0 and b.start() > nxt):
        problems.append(f"{rel}: hero has no <h1> or no {name} badge")
        return t
    t = t[:b.start()] + t[b.end():]
    h1 = t.find("<h1", h.start())
    line_start = t.rfind("\n", 0, h1) + 1
    ind = t[line_start:h1]
    return t[:line_start] + ind + new + "\n" + t[line_start:]


def main():
    problems, changed = [], 0
    home = pathlib.Path("index.html")
    t = home.read_text(encoding="utf-8")
    a, b = t.find(START), t.find(END)
    if a < 0 or b < a:
        problems.append("index.html: no <!--stack--> markers")
    else:
        line_start = t.rfind("\n", 0, a) + 1
        indent = t[line_start:a]
        new = t[:a] + START + "\n" + home_stack(indent) + "\n" + indent + t[b:]
        if new != t:
            home.write_text(new, encoding="utf-8")
            changed += 1
    for key, (page, *_rest) in PRODUCTS.items():
        p = pathlib.Path(page)
        if not p.exists():
            problems.append(f"{page}: product page missing")
            continue
        t = p.read_text(encoding="utf-8")
        new = place_eyebrow(t, key, page, problems)
        if new != t:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"stack build: {changed} page(s) changed")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
