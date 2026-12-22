#!/usr/bin/env python3
"""Draw the Runix Lab stack from tools/stack.py, in the two places it appears.

  * The home page's stack diagram (#platform), between the <!--stack--> and
    <!--/stack--> markers: five numbered layers, each product in its layer with
    its literal status, standing on the customer's compute.
  * The locator at the top of every product page: which layer the product sits
    in, linked back to the stack, beside the product's status badge. It goes
    above the <h1> on every page, so all eight heroes open the same way.

Generated rather than typed, so a product that changes layer or status changes
in one file. Idempotent: a second run changes nothing. Run from the site root.
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from stack import (  # noqa: E402
    LAYERS, PRODUCTS, LAYER_OF, DOMAINS, HUBS, AGENT_CHIPS,
    GATEWAY_CHIPS, MODEL_CHIPS, DATA_EXTRA_CHIPS, INFRA_CHIPS,
    QUALIFIER, SITES, products_in,
)

START, END = "<!--stack-->", "<!--/stack-->"
GROUND = ("GPUs, power and cloud capacity in your own account, with the "
          "object storage and Kubernetes you already run. The stack runs on "
          "them and replaces none of them.")


def _chip_row(i2, i3, i4, label, chips, more=None):
    out = [f'{i2}<div class="pmap-domains"><p class="pd-label">{label}</p>',
           f'{i3}<ul>']
    for href, text, tag in chips:
        suffix = f" <i>{tag}</i>" if tag else ""
        out.append(f'{i4}<li><a class="pd-chip" href="{href}">{text}{suffix}</a></li>')
    if more:
        href, text = more
        out.append(f'{i4}<li><a class="pd-chip pd-more" href="{href}">{text} <span aria-hidden="true">&rarr;</span></a></li>')
    out += [f'{i3}</ul>', f'{i2}</div>']
    return out


def home_stack(indent):
    i1, i2, i3, i4 = (indent + "  " * n for n in (1, 2, 3, 4))
    n_products = len(PRODUCTS)
    words = {5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}
    out = [f'{indent}<div class="pmap pstack" id="platform">',
           f'{i1}<div class="pmap-cap"><p>Runix Lab &middot; the AI operating system</p>'
           f'<p>{words[len(LAYERS)].capitalize()} layers, {words[n_products]} products</p></div>']
    for key, num, name, role in LAYERS:
        out.append(f'{i1}<div class="pmap-row has-domains" id="layer-{key}-map" data-layer="{key}">')
        out.append(f'{i2}<p class="pmap-layer"><span class="pl-no">{num:02d}</span>'
                   f'<span class="pl-name">{name}</span><span class="pl-role">{role}</span></p>')
        out.append(f'{i2}<ul class="pmap-cells">')
        for pk in products_in(key):
            _, href, pname, line, _l, status, tag = PRODUCTS[pk]
            live = " pmap-live" if status in ("available", "early access") else ""
            new = f" <i>{tag}</i>" if tag else ""
            q = QUALIFIER.get(pk)
            qual = f'<span class="pmap-q">{q}</span>' if q else ""
            site = SITES.get(pk)
            # Only emit host lines for layers that carry active subdomains;
            # Layer 05 omits unlaunched domains cleanly to stay compact.
            if key == "applications":
                host = ""
            else:
                host = (f'<span class="pmap-host"><a href="https://{site}/">{site}</a></span>'
                        if site else '<span class="pmap-host" aria-hidden="true"></span>')
            out.append(f'{i3}<li><div class="pmap-tile"><a class="pmap-cell{live}" href="{href}" aria-label="Explore {pname}"><b>{pname}{new}</b>'
                       f'<span>{line}</span><em class="pmap-st">{status.capitalize()}{qual}</em></a></div>{host}</li>')
        out.append(f'{i2}</ul>')
        if key == "applications":
            hub_href, hub_label, _ = HUBS["applications"]
            out += _chip_row(i2, i3, i4, "Suite", AGENT_CHIPS, more=(hub_href, hub_label))
        elif key == "gateway":
            out += _chip_row(i2, i3, i4, "Gateways", GATEWAY_CHIPS)
        elif key == "models":
            out += _chip_row(i2, i3, i4, "Tiers", MODEL_CHIPS)
        elif key == "data":
            out.append(f'{i2}<div class="pmap-domains"><p class="pd-label">Domains</p>')
            out.append(f'{i3}<ul>')
            for slug, label, focus in DOMAINS:
                cls = "pd-chip pd-focus" if focus else "pd-chip"
                tag = " <i>Focus</i>" if focus else ""
                out.append(f'{i4}<li><a class="{cls}" href="/{slug}">{label}{tag}</a></li>')
            for href, label, tag in DATA_EXTRA_CHIPS:
                out.append(f'{i4}<li><a class="pd-chip" href="{href}">{label} <i>{tag}</i></a></li>')
            out.append(f'{i3}</ul>')
            out.append(f'{i2}</div>')
        elif key == "infrastructure":
            out += _chip_row(i2, i3, i4, "Suite", INFRA_CHIPS)
        out.append(f'{i1}</div>')
    out += [f'{i1}<div class="pmap-row pmap-base">',
            f'{i2}<p class="pmap-layer"><span class="pl-no">00</span>'
            f'<span class="pl-name">Compute &amp; energy</span><span class="pl-role">Yours, not ours</span></p>',
            f'{i2}<p class="pmap-ground">{GROUND}</p>',
            f'{i1}</div>',
            f'{indent}</div>']
    return "\n".join(out)


def eyebrow(key):
    # A literal middle dot, not &middot;: qa.py reads the status out of the
    # badge by splitting on the character, and an entity would make the status
    # gate skip the badge without saying so.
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
