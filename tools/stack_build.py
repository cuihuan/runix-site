#!/usr/bin/env python3
"""Draw the Runix Lab AI Operating System Master Canvas from tools/stack.py.

  * The home page's AI OS architecture canvas (#platform), between <!--stack-->
    and <!--/stack-->: five numbered layers with an explicit visual maturity
    legend (Open Access, Early Access, Whitelist, OS Blueprint), peer-level
    capability modules with zero duplication, and the customer compute plinth.
  * The layer locator above <h1> on every canonical product page.

Idempotent: a second run changes nothing. Run from the site root.
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from stack import (  # noqa: E402
    LAYERS, UNIX_ANALOGY, PRODUCTS, OS_MODULES, OS_LAYER_NOTES, OS_BLUEPRINT, LAYER_OF,
)

START, END = "<!--stack-->", "<!--/stack-->"
GROUND = ("GPUs, power, VPC, object storage (S3, GCS, Azure, MinIO) and Kubernetes in your own cloud account. "
          "Runix runs on top of your infrastructure and replaces none of it.")


def home_stack(indent):
    i1, i2, i3, i4 = (indent + "  " * n for n in (1, 2, 3, 4))
    out = [
        f'{indent}<div class="os-canvas" id="platform">',
        f'{i1}<div class="os-head">',
        f'{i2}<div class="os-head-title"><p class="os-kicker">Runix Lab &middot; AI Operating System (AI Unix)</p>'
        f'<p class="os-sub">Five layers from cached storage and sandboxes to domain agents, colour-coded by live access tier</p></div>',
        f'{i2}<ul class="os-legend" aria-label="Access maturity tiers">',
        f'{i3}<li class="os-leg os-leg-open"><i aria-hidden="true"></i>Open Access</li>',
        f'{i3}<li class="os-leg os-leg-early"><i aria-hidden="true"></i>Early Access</li>',
        f'{i3}<li class="os-leg os-leg-wl"><i aria-hidden="true"></i>Whitelist</li>',
        f'{i3}<li class="os-leg os-leg-bp"><i aria-hidden="true"></i>OS Blueprint (Planned)</li>',
        f'{i2}</ul>',
        f'{i1}</div>',
    ]

    for key, num, name, _role in LAYERS:
        mods = OS_MODULES[key]
        cols = 3 if len(mods) in (3, 6) else 2
        row_cls = "os-layer os-layer-live" if key == "gateway" else "os-layer"
        unix = UNIX_ANALOGY[key]
        out.append(f'{i1}<div class="{row_cls}" id="layer-{key}-map" data-layer="{key}">')
        out.append(f'{i2}<div class="os-rail">')
        out.append(f'{i3}<p class="os-lno">Layer {num:02d}</p>')
        out.append(f'{i3}<p class="os-lname">{name}</p>')
        out.append(f'{i3}<p class="os-unix">{unix}</p>')
        out.append(f'{i2}</div>')
        out.append(f'{i2}<div class="os-body">')
        out.append(f'{i3}<ul class="os-grid os-cols-{cols}">')
        for m in mods:
            tier = m["tier"]
            tlabel = m["tier_label"]
            plain_name = m["name"].replace("&nbsp;", " ").replace("&amp;", "and")
            out.append(
                f'{i4}<li><a class="os-tile os-t-{tier}" href="{m["href"]}" aria-label="{plain_name} ({tlabel})">'
                f'<span class="os-tile-top"><b>{m["name"]}</b>'
                f'<em class="os-pill os-pill-{tier}">{tlabel}</em></span>'
                f'<span class="os-tile-desc">{m["desc"]}</span>'
                f'<span class="os-tile-meta">{m["meta"]}</span>'
                f'</a></li>'
            )
        out.append(f'{i3}</ul>')
        if key in OS_LAYER_NOTES:
            prefix, nhref, nlabel, suffix = OS_LAYER_NOTES[key]
            out.append(f'{i3}<p class="os-extra">{prefix}<a href="{nhref}">{nlabel}</a>{suffix}</p>')
        bp_name, bp_desc = OS_BLUEPRINT[key]
        out.append(
            f'{i3}<div class="os-bp">'
            f'<span class="os-bp-tag">OS Blueprint &middot; Planned</span>'
            f'<p><strong>{bp_name}:</strong> {bp_desc}</p>'
            f'</div>'
        )
        out.append(f'{i2}</div>')
        out.append(f'{i1}</div>')

    out += [
        f'{i1}<div class="os-layer os-base">',
        f'{i2}<div class="os-rail"><p class="os-lno">Layer 00</p><p class="os-lname">Compute &amp; energy</p><p class="os-unix">Yours, not ours</p></div>',
        f'{i2}<div class="os-body"><p class="os-ground">{GROUND}</p></div>',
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
