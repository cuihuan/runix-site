#!/usr/bin/env python3
"""Bake the company's legal identity into the static footer of every page.

Card acquirers do not take "it's in the JavaScript" for an answer. Airwallex's
payment-method onboarding requires the site to *display* company name, business
registration number and contact details — address, email and phone — and a
reviewer may well read the page with scripts off, or read the HTML source
directly. site-config.js injects those values at runtime, which is the right
single source of truth but the wrong delivery mechanism for a compliance check.

So the values live in assets/site-config.js and this script renders them into
the markup between paired comment markers. Change the config, re-run this, and
every page agrees — without the config stopping being the one place a value is
written down. Four blocks, plus the Organization JSON-LD:

    <!--identity-->          the legal line above the footer bar, every page
    <!--identity-contact-->  the address and phone rows on /about#contact
    <!--identity-facts-->    the registration row in /about "Company facts"
    <!--identity-terms-->    "who you are contracting with", in /terms

The footer block is inserted automatically on any page with a footer bar; the
other three are only rendered where the marker already exists. The Organization
block on the homepage is patched as JSON — see patch_org_schema.

Missing values are skipped, never placeholdered. A footer that says
"Company No. [TBD]" is worse than one that doesn't mention a company number:
the first looks like an unfinished site, the second looks like a site that
hasn't published that detail yet.

Usage:
    python3 tools/render_identity.py            # report only
    python3 tools/render_identity.py --write    # rewrite the pages
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "assets", "site-config.js")

# Where the block goes when a page does not have it yet: immediately before the
# footer's bottom bar, so it reads as part of the legal line rather than as a
# separate section someone bolted on.
ANCHOR = '    <div class="footer-bottom">'


def read_config():
    """Pull the identity fields out of site-config.js.

    Parsing JS with a regex is normally a bad idea; here the target is a flat
    object of string-or-null literals written by hand in a file this repo owns,
    and the alternative — a JSON sidecar — would split the single source of
    truth in two. The regex only matches `key: "value"` / `key: null` at the
    top level of that object, and an unparseable field comes back as None,
    which the renderer already handles by omitting it.
    """
    src = open(CONFIG, encoding="utf-8").read()
    # Read top-level US fields from the section before hkEntity so nested keys
    # with the same names never shadow the primary entity.
    hk_match = re.search(r"^\s*hkEntity:\s*\{(.*?)\n\s*\}", src, re.M | re.S)
    top_src = (src[: hk_match.start()] + src[hk_match.end() :]) if hk_match else src
    hk_src = hk_match.group(1) if hk_match else ""

    out = {}
    for key in (
        "legalCompanyName",
        "registrationJurisdiction",
        "registrationNumber",
        "businessAddress",
        "businessPhone",
        "supportEmail",
        "salesEmail",
        "contactEmail",
        "industry",
    ):
        m = re.search(r'^\s*%s:\s*(null|"((?:[^"\\]|\\.)*)")' % key, top_src, re.M)
        out[key] = None if not m or m.group(1) == "null" else m.group(2)

    hk = {}
    for key in (
        "legalCompanyName",
        "registrationJurisdiction",
        "registrationNumber",
        "businessAddress",
        "contactEmail",
    ):
        m = re.search(r'^\s*%s:\s*(null|"((?:[^"\\]|\\.)*)")' % key, hk_src, re.M)
        hk[key] = None if not m or m.group(1) == "null" else m.group(2)
    out["hk"] = hk
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tel_link(phone):
    return '<a href="tel:%s">%s</a>' % (re.sub(r"[^+\d]", "", phone), esc(phone))


def mail_link(addr):
    a = esc(addr)
    return '<!--email_off--><a href="mailto:%s">%s</a><!--/email_off-->' % (a, a)


def render_footer(cfg):
    """One line per operating entity, in the order a reviewer scans for it:
    who, registered where, registered as what number, reachable at which
    address, phone and email."""
    us_parts = []
    if cfg["legalCompanyName"]:
        us_parts.append("<strong>%s</strong>" % esc(cfg["legalCompanyName"]))
    if cfg["registrationJurisdiction"]:
        us_parts.append("Registered in %s" % esc(cfg["registrationJurisdiction"]))
    if cfg["registrationNumber"]:
        us_parts.append("Company No. %s" % esc(cfg["registrationNumber"]))
    if cfg["businessAddress"]:
        us_parts.append(esc(cfg["businessAddress"]))
    if cfg["businessPhone"]:
        us_parts.append(tel_link(cfg["businessPhone"]))
    if cfg["supportEmail"]:
        us_parts.append(mail_link(cfg["supportEmail"]))

    hk = cfg.get("hk") or {}
    hk_parts = []
    if hk.get("legalCompanyName"):
        hk_parts.append("<strong>%s</strong>" % esc(hk["legalCompanyName"]))
    if hk.get("registrationJurisdiction"):
        hk_parts.append("Registered in %s" % esc(hk["registrationJurisdiction"]))
    if hk.get("registrationNumber"):
        hk_parts.append("BRN %s" % esc(hk["registrationNumber"]))
    if hk.get("businessAddress"):
        hk_parts.append(esc(hk["businessAddress"]))
    if hk.get("contactEmail"):
        hk_parts.append(mail_link(hk["contactEmail"]))

    lines = []
    if us_parts:
        lines.append("      <p>%s</p>" % " &middot; ".join(us_parts))
    if hk_parts:
        lines.append("      <p>%s</p>" % " &middot; ".join(hk_parts))
    if not lines:
        return ""
    return '    <address class="footer-identity">\n%s\n    </address>\n' % "\n".join(lines)


def render_contact(cfg):
    """The rows /about#contact adds once there is a postal address and a line to
    call. Absent values produce no row at all — an "Address" label with nothing
    beside it reads as a bug, not as a detail withheld."""
    rows = []
    if cfg["businessAddress"]:
        rows.append(
            '        <div class="row"><span class="k">US office</span><span>%s</span></div>'
            % esc(cfg["businessAddress"])
        )
    hk = cfg.get("hk") or {}
    if hk.get("businessAddress"):
        rows.append(
            '        <div class="row"><span class="k">Hong Kong office</span><span>%s</span></div>'
            % esc(hk["businessAddress"])
        )
    if cfg["businessPhone"]:
        rows.append(
            '        <div class="row"><span class="k">Phone</span><span>%s</span></div>'
            % tel_link(cfg["businessPhone"])
        )
    return ("\n".join(rows) + "\n") if rows else ""


def render_terms(cfg):
    """Who the counterparty on the contract actually is, in the Terms themselves.
    A reader who has got as far as the governing-law clause is the reader most
    likely to want the registration numbers next to it."""
    bits = []
    who = cfg["legalCompanyName"] or "The company"
    where = cfg["registrationJurisdiction"]
    sentence = "%s is a company incorporated in %s" % (esc(who), esc(where)) if where else esc(who)
    if cfg["registrationNumber"]:
        sentence += " under company number %s" % esc(cfg["registrationNumber"])
    if cfg["businessAddress"]:
        sentence += ", with its registered office at %s" % esc(cfg["businessAddress"])
    bits.append(sentence + ".")
    reach = []
    if cfg["supportEmail"]:
        reach.append(mail_link(cfg["supportEmail"]))
    if cfg["businessPhone"]:
        reach.append(tel_link(cfg["businessPhone"]))
    if reach:
        bits.append("You can reach us at %s." % " or ".join(reach))
    out = ["  <p>%s</p>" % " ".join(bits)]

    hk = cfg.get("hk") or {}
    if hk.get("legalCompanyName"):
        hk_sent = "For engagements contracted in Hong Kong or Asia-Pacific, %s is an independent private company limited by shares incorporated in %s" % (
            esc(hk["legalCompanyName"]),
            esc(hk.get("registrationJurisdiction") or "Hong Kong"),
        )
        if hk.get("registrationNumber"):
            hk_sent += " under Business Registration Number %s" % esc(hk["registrationNumber"])
        if hk.get("businessAddress"):
            hk_sent += ", with its registered office at %s" % esc(hk["businessAddress"])
        hk_sent += ". The applicable contracting entity is stated on your order form or agreement."
        if hk.get("contactEmail"):
            hk_sent += " Inquiries: %s." % mail_link(hk["contactEmail"])
        out.append("  <p>%s</p>" % hk_sent)

    return "\n".join(out) + "\n"


def render_facts(cfg):
    """The "Company facts" rows: the registration numbers for both operating
    entities, and the industry the business declares — the latter so a payment
    provider can match the site against the industry on an application without
    inferring it from prose."""
    rows = []
    if cfg["registrationNumber"]:
        rows.append(
            '        <div class="frow"><span class="k">US registration</span>'
            '<span class="v">%s<small>%s</small></span></div>'
            % (
                esc(cfg["registrationNumber"]),
                esc(cfg["registrationJurisdiction"] or "Company registration number"),
            )
        )
    hk = cfg.get("hk") or {}
    if hk.get("legalCompanyName"):
        hk_sub = esc(hk.get("registrationJurisdiction") or "Hong Kong")
        if hk.get("registrationNumber"):
            hk_sub += " &middot; BRN %s" % esc(hk["registrationNumber"])
        rows.append(
            '        <div class="frow"><span class="k">Hong Kong entity</span>'
            '<span class="v">%s<small>%s</small></span></div>'
            % (esc(hk["legalCompanyName"]), hk_sub)
        )
    if cfg["industry"]:
        rows.append(
            '        <div class="frow"><span class="k">Industry</span>'
            '<span class="v">%s<small>Software development, cloud computing and AI '
            "infrastructure services</small></span></div>" % esc(cfg["industry"])
        )
    return ("\n".join(rows) + "\n") if rows else ""


# marker name -> (renderer, indent, anchor to insert before when absent)
BLOCKS = {
    "identity": (render_footer, "    ", ANCHOR),
    "identity-contact": (render_contact, "        ", None),
    "identity-facts": (render_facts, "        ", None),
    "identity-terms": (render_terms, "  ", None),
}


US_ADDRESS = re.compile(
    r"^(?P<street>.+?),\s*"
    r"(?P<locality>[^,]+),\s*"
    r"(?P<region>[A-Z]{2})\s+(?P<postal>\d{5}(?:-\d{4})?)"
    r"(?:,\s*(?P<country>.+))?$"
)


def split_us_address(one_line):
    """Break a US address into PostalAddress fields, or don't.

    The config holds one display line, because that is what a footer prints.
    Structured data wants it in parts, and a validator flags a PostalAddress
    whose entire address sits in streetAddress with no addressLocality. This
    only splits what unambiguously matches "street, city, ST 12345[, country]"
    — anything else (a non-US address, a PO box line, a second suite line)
    falls back to the whole string in streetAddress, which is imprecise but
    never wrong.
    """
    m = US_ADDRESS.match(one_line.strip())
    if not m:
        return {"streetAddress": one_line}
    out = {
        "streetAddress": m.group("street"),
        "addressLocality": m.group("locality"),
        "addressRegion": m.group("region"),
        "postalCode": m.group("postal"),
    }
    if m.group("country"):
        out["addressCountry"] = "US" if m.group("country").strip() in (
            "United States", "USA", "US", "United States of America",
        ) else m.group("country").strip()
    return out


def brochure_url(filename):
    """Return the canonical URL for an official brochure PDF, reading its
    active ?v= cache-bust query from resources.html so bump_assets.py stays
    the sole owner of asset versions."""
    site = "https://runixcloud.io"
    res = os.path.join(ROOT, "resources.html")
    if os.path.isfile(res):
        s = open(res, encoding="utf-8").read()
        m = re.search(r"/assets/brochures/" + re.escape(filename) + r"(?:\?v=\d+)?", s)
        if m:
            return site + m.group(0)
    return f"{site}/assets/brochures/{filename}"


def build_stack_offer_catalog(include_availability_tier=False):
    """Build a concise 5-layer OfferCatalog directly from tools/stack.py so
    index.html and entity.json share one canonical, Schema.org-valid graph.
    Planned items are excluded from offers; Runix Comic is appended to Layer 05
    so all eight products are represented."""
    import html as _html
    if os.path.join(ROOT, "tools") not in sys.path:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
    from stack import LAYERS, OS_MODULES, PRODUCTS
    SITE = "https://runixcloud.io"
    catalogs = []
    for key, num, name, role in LAYERS:
        items = []
        for m in OS_MODULES.get(key, []):
            if m.get("tier") == "planned":
                continue
            mname = _html.unescape(m["name"]).replace("\u00a0", " ")
            mdesc = _html.unescape(m["desc"])
            offer = {
                "@type": "Offer",
                "itemOffered": {
                    "@type": "Service",
                    "name": mname,
                    "description": mdesc,
                    "url": SITE + m["href"],
                },
            }
            if include_availability_tier:
                offer["additionalProperty"] = {
                    "@type": "PropertyValue",
                    "name": "availabilityTier",
                    "value": m["tier_label"],
                }
            items.append(offer)
        if key == "applications" and "comic" in PRODUCTS:
            _p, href, pname, pdesc, _l, _st, _t = PRODUCTS["comic"]
            comic_offer = {
                "@type": "Offer",
                "itemOffered": {
                    "@type": "Service",
                    "name": pname,
                    "description": pdesc,
                    "url": SITE + href,
                },
            }
            if include_availability_tier:
                comic_offer["additionalProperty"] = {
                    "@type": "PropertyValue",
                    "name": "availabilityTier",
                    "value": "Whitelist",
                }
            items.append(comic_offer)
        catalogs.append({
            "@type": "OfferCatalog",
            "name": f"Layer {num:02d}: {name}",
            "description": _html.unescape(role),
            "itemListElement": items,
        })
    return {
        "@type": "OfferCatalog",
        "name": "Runix AI Operating System (Five-Layer Stack)",
        "itemListElement": catalogs,
    }


def patch_org_schema(src, cfg):
    """Keep the Organization JSON-LD in step with assets/site-config.js and
    tools/stack.py.

    Structured data is not what an acquirer reads, but it is what search
    engines and AI assistants read — and an Organization block that omits the
    dual-entity graph, brand aliases, sameAs corroboration or product catalog
    leaves entity disambiguation to third-party scrapers. Edited as JSON so
    quotes can never corrupt the block.

    Only the page that *defines* the Organization standalone (index.html) is
    touched. Every other page carries a compact @graph managed by
    tools/add_org_graph.py.
    """
    m = None
    for cand in re.finditer(
        r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', src, re.S
    ):
        try:
            parsed = json.loads(cand.group(1))
        except ValueError:
            continue
        if parsed.get("@type") == "Organization" and parsed.get("@id", "").endswith("/#org"):
            m, org = cand, parsed
            break
    if m is None:
        return src

    dm = re.search(r'<meta name="description" content="([^"]*)"', src)
    if dm:
        import html as _html
        org["description"] = _html.unescape(dm.group(1))

    org["alternateName"] = ["Runix", "Runix Lab", "Runix Cloud", "AI Unix"]
    org["foundingDate"] = "2026-07-21"
    org["brand"] = {
        "@type": "Brand",
        "@id": "https://runixcloud.io/#brand",
        "name": "Runix",
        "alternateName": ["Runix Lab", "Runix Cloud"],
        "slogan": "Rebuild AI Unix",
        "url": "https://runixcloud.io/",
        "logo": "https://runixcloud.io/assets/logo.svg",
    }
    org["areaServed"] = "Worldwide"
    org["publishingPrinciples"] = "https://runixcloud.io/resources"
    org["knowsAbout"] = [
        "AI Infrastructure",
        "AI Operating System",
        "LLM Gateway",
        "AI Gateway",
        "OpenAI-Compatible API Router",
        "AI File System",
        "POSIX Object Storage Cache",
        "Open-Weight Model Fine-Tuning",
        "Domain AI Training Data",
        "AI Agents",
    ]
    org["sameAs"] = [
        "https://github.com/Runix-lab",
        "https://github.com/Runix-lab/runix-fs",
        "https://github.com/Runix-lab/ai4s-for-programmers",
        "https://github.com/cuihuan/llm-gateway-bench",
        "https://github.com/cuihuan/awesome-ai-gateway",
    ]
    org["hasOfferCatalog"] = build_stack_offer_catalog()

    if cfg["legalCompanyName"]:
        org["legalName"] = cfg["legalCompanyName"]
    if cfg["registrationNumber"]:
        org["identifier"] = {
            "@type": "PropertyValue",
            "name": "Company registration number",
            "value": cfg["registrationNumber"],
        }
    if cfg["businessAddress"]:
        org.setdefault("address", {"@type": "PostalAddress"})
        org["address"].update(split_us_address(cfg["businessAddress"]))
    if cfg["businessPhone"]:
        org["telephone"] = cfg["businessPhone"]
        for cp in org.get("contactPoint", []):
            cp.setdefault("telephone", cfg["businessPhone"])

    src = src[: m.start(1)] + json.dumps(org, indent=2, ensure_ascii=False) + src[m.end(1) :]

    # Keep the Hong Kong operating entity node (#org-hk) on the home page in
    # step with assets/site-config.js, right after the primary Organization.
    hk = cfg.get("hk") or {}
    if hk.get("legalCompanyName"):
        hk_brn = hk.get("registrationNumber") or ""
        hk_desc = (
            f"Independent Hong Kong operating entity of Runix Lab (BRN {hk_brn}), "
            "providing enterprise AI infrastructure contracting and invoicing for "
            "Hong Kong, Asia-Pacific and international customers."
        ) if hk_brn else (
            "Independent Hong Kong operating entity of Runix Lab, providing "
            "enterprise AI infrastructure contracting and invoicing for Hong Kong, "
            "Asia-Pacific and international customers."
        )
        hk_street = (hk.get("businessAddress") or "").split(", Causeway Bay")[0] or "Unit 903, 9/F., Cameron Commercial Centre, 458-468 Hennessy Road"
        hk_org = {
            "@context": "https://schema.org",
            "@type": "Organization",
            "@id": "https://runixcloud.io/#org-hk",
            "name": hk["legalCompanyName"],
            "legalName": hk["legalCompanyName"],
            "alternateName": ["Runix Lab", "Runix Cloud", "Runix"],
            "foundingDate": "2026-12-11",
            "description": hk_desc,
            "brand": {"@id": "https://runixcloud.io/#brand"},
            "url": "https://runixcloud.io/about",
            "logo": "https://runixcloud.io/assets/logo.svg",
            "publishingPrinciples": "https://runixcloud.io/resources",
            "areaServed": ["HK", "APAC", "Worldwide"],
            "knowsAbout": [
                "AI Infrastructure",
                "LLM Gateway",
                "AI File System",
                "Open-Weight Models",
                "Domain AI Training Data",
            ],
            "sameAs": [
                "https://github.com/Runix-lab",
            ],
            "address": {
                "@type": "PostalAddress",
                "streetAddress": hk_street,
                "addressLocality": "Causeway Bay",
                "addressRegion": "Hong Kong",
                "addressCountry": "HK",
            },
            "contactPoint": [
                {
                    "@type": "ContactPoint",
                    "email": hk.get("contactEmail") or "contact@runixcloud.io",
                    "contactType": "customer support",
                }
            ],
        }
        if hk.get("registrationNumber"):
            hk_org["identifier"] = {
                "@type": "PropertyValue",
                "name": "Hong Kong Business Registration Number",
                "value": hk["registrationNumber"],
            }
        hk_block = '<script type="application/ld+json">\n' + json.dumps(hk_org, indent=2, ensure_ascii=False) + "\n</script>\n"
        existing_hk = None
        for cand in re.finditer(
            r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>\n?', src, re.S
        ):
            try:
                parsed = json.loads(cand.group(1))
            except ValueError:
                continue
            if parsed.get("@type") == "Organization" and parsed.get("@id", "").endswith("/#org-hk"):
                existing_hk = cand
                break
        if existing_hk is not None:
            src = src[: existing_hk.start()] + hk_block + src[existing_hk.end() :]
        else:
            # Insert immediately after the primary Organization script block.
            for cand in re.finditer(
                r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>\n?', src, re.S
            ):
                try:
                    parsed = json.loads(cand.group(1))
                except ValueError:
                    continue
                if parsed.get("@type") == "Organization" and parsed.get("@id", "").endswith("/#org"):
                    src = src[: cand.end()] + hk_block + src[cand.end() :]
                    break

    return src


def apply_to(path, blocks, cfg):
    src = open(path, encoding="utf-8").read()
    src = patch_org_schema(src, cfg)
    for name, (block, indent, anchor) in blocks.items():
        start, end = "<!--%s-->" % name, "<!--/%s-->" % name
        wrapped = "%s%s\n%s%s%s\n" % (indent, start, block, indent, end)
        if start in src:
            # Re-render in place, swallowing the indentation of the old opening
            # marker so repeated runs do not accumulate leading spaces.
            src = re.sub(
                r"[ \t]*" + re.escape(start) + r".*?" + re.escape(end) + r"\n?",
                lambda _: wrapped,
                src,
                flags=re.S,
            )
        elif anchor and anchor in src:
            src = src.replace(anchor, wrapped + anchor, 1)
    return src


def main():
    write = "--write" in sys.argv
    cfg = read_config()
    blocks = {
        name: (renderer(cfg), indent, anchor)
        for name, (renderer, indent, anchor) in BLOCKS.items()
    }

    missing = [k for k in ("registrationNumber", "businessAddress", "businessPhone") if not cfg[k]]
    if missing:
        print("    note: not published yet -> %s" % ", ".join(missing))

    pages = sorted(
        glob.glob(os.path.join(ROOT, "*.html"))
        + glob.glob(os.path.join(ROOT, "*", "*.html"))
    )
    pages = [p for p in pages if os.path.basename(p)[0] != "_"]

    changed = 0
    for path in pages:
        before = open(path, encoding="utf-8").read()
        after = apply_to(path, blocks, cfg)
        if after == before:
            continue
        changed += 1
        if write:
            open(path, "w", encoding="utf-8").write(after)

    verb = "updated" if write else "would update"
    print("    %s %d of %d pages" % (verb, changed, len(pages)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
