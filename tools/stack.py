"""The Runix Lab product stack: five layers and the eight products in them.

One definition, read by every builder that draws the stack: the header's
Products menu (flagship_nav.py), the layer locator on each product page
(stack_build.py) and the status gate in qa.py. The home page draws the same
stack by hand, and qa.py checks that its drawing agrees with this file.

Layers are numbered bottom-up, the way the industry's layered view of AI is
drawn (energy and chips at the bottom, applications at the top). Runix builds
the five software layers; the compute and energy underneath are the
customer's own cloud, which the home page shows as the ground the stack
stands on rather than as a sixth product layer.
"""

# (key, number, name, role) -- top to bottom, the order they are drawn in.
LAYERS = [
    ("applications", 5, "Agents", "Domain agent product design — Code, Science, Robotics, Industry, Finance &amp; Legal"),
    ("gateway", 4, "Gateway", "Unified aggregation for models, agents, sandboxes, data &amp; benchmarks"),
    ("models", 3, "Models", "Cloud foundation models, self-hosted open weights &amp; edge small models"),
    ("data", 2, "Data", "Multi-domain corpora, AI data lake, pipelines, patents, proteins &amp; security"),
    ("infrastructure", 1, "Infrastructure", "High-performance cached FS, isolated sandboxes &amp; multi-FS management"),
]

# key -> (page, href, name, one-line description, layer, status, tag)
# `status` is the literal label the site uses everywhere; qa.py fails a page
# whose badge or card says anything else.
PRODUCTS = {
    "code": ("code.html", "/code", "Runix Code",
             "Repository-grounded coding agent with reviewable diffs and team controls",
             "applications", "waitlist open", ""),
    "comic": ("comic.html", "/comic", "Runix Comic",
              "End-to-end studio agent for serialised comic dramas, script to episode",
              "applications", "waitlist open", ""),
    "router": ("router.html", "/router", "Runix Router",
               "Unified gateway aggregating models, agents, sandboxes and data flows",
               "gateway", "available", ""),
    # 2026-11-27: the open benchmark, the tool that measures the layer from
    # outside. Its live table is benchmark.runixcloud.io.
    "bench": ("bench.html", "/bench", "Runix Bench",
              "Open benchmark gateway for LLM trust, price, latency and caching",
              "gateway", "available", "New"),
    "models": ("models.html", "/models", "Runix Models",
               "Cloud foundation models, self-hosted DeepSeek/open weights and edge models",
               "models", "early access", "New"),
    "data": ("data.html", "/data", "Runix Data",
             "Multi-domain data lake, patents, protein corpora and cybersecurity datasets",
             "data", "early access", "New"),
    "pipeline": ("pipeline.html", "/pipeline", "Runix Pipeline",
                 "Six-stage auditable data pipeline, lakehouse ingestion and PII masking",
                 "data", "in development", ""),
    "fs": ("fs.html", "/fs", "Runix FS",
           "Cached AI file system, Runix Sandbox and multi-filesystem federation",
           "infrastructure", "early access", ""),
}

# The Data layer's domains, from tools/domains.py (which also holds each
# domain page's content). Code is the focus (2026-09-30: "coding data is an
# important part of the business") -- the one marked, not the largest; nothing
# on the site claims a size.  (page slug, label, focus)
from domains import DOMAINS as _DOMAIN_PAGES  # noqa: E402
DOMAINS = [(d["slug"], d["name"], d["key"] == "code") for d in _DOMAIN_PAGES]

# What the status looks like in practice, drawn under it on the home stack
# (2026-10-07): "early access" covers a key, a deployment and a scoped
# engagement, and an investor or a buyer should see which from the first screen.
QUALIFIER = {
    "router": "set up by our team", "bench": "open source", "fs": "deployed per customer",
    "models": "by engagement", "data": "by engagement",
    "pipeline": "design partners", "code": "cohort access", "comic": "cohort access",
}

LAYER_OF = {key: (num, name) for key, num, name, _ in LAYERS}


# Active product subdomains linked from their tiles on the home page stack.
# Agents layer intentionally omits unlaunched/secondary subdomains to keep the
# stack clean and focused on product design.
SITES = {
    "router": "router.runixcloud.io",
    "bench": "benchmark.runixcloud.io",
    "models": "models.runixcloud.io",
    "data": "data.runixcloud.io",
    "fs": "fs.runixcloud.io",
}

# A layer hub: one page that presents a whole layer, for the layer that is
# asked about by domain rather than by product.
# layer key -> (href, label, one line)
HUBS = {
    "applications": ("/agents", "Agents by domain",
                     "Code, Science, Robotics, Industry, Finance &amp; Legal"),
}

# Layer 05 domain agent product-design chips shown compactly in the stack map.
# (href, label, badge)
AGENT_CHIPS = [
    ("/code", "Runix Code", "Coding"),
    ("/agents#science", "Runix Science", "AI for Science"),
    ("/agents#robotics", "Runix Robotics", "Embodied AI"),
    ("/agents#industry", "Runix Industry", "Industrial"),
    ("/agents#finance", "Runix Finance", "Finance"),
    ("/agents#legal", "Runix Legal", "Legal"),
]

# Retained for backwards compatibility with any importer expecting AGENT_DOMAINS.
AGENT_DOMAINS = [
    ("engineering", "Software engineering", "code"),
    ("media", "Media and comic drama", "comic"),
]

# Layer 04 Gateway capabilities shown under Router & Bench.
GATEWAY_CHIPS = [
    ("/router#gateways", "Model Gateway", "Aggregation"),
    ("/router#gateways", "Agent &amp; Sandbox Aggregation", "Control"),
    ("/router#gateways", "Data Gateway", "Ingestion &amp; PII"),
    ("/bench", "Benchmark Gateway", "Verification"),
]

# Layer 03 Model tiers shown under Runix Models.
MODEL_CHIPS = [
    ("/models#tiers", "Cloud Foundation Models", "Frontier API"),
    ("/models#tiers", "Self-Hosted Open Weights", "DeepSeek &middot; Qwen &middot; Llama"),
    ("/models#tiers", "Edge &amp; Small Models", "On-Device"),
]

# Layer 02 extra platform chips shown beside the six domains.
DATA_EXTRA_CHIPS = [
    ("/data#lake", "AI Data Lake", "Lakehouse"),
    ("/data#lake", "Patents &amp; Proteins", "Corpora"),
]

# Layer 01 Infrastructure capabilities shown under Runix FS.
INFRA_CHIPS = [
    ("/fs", "Runix FS", "Cached POSIX"),
    ("/fs#infra-suite", "Runix Sandbox", "Isolated Exec"),
    ("/fs#infra-suite", "Runix Multi-FS", "Federation"),
]


def products_in(layer):
    return [k for k, v in PRODUCTS.items() if v[4] == layer]


def product_pages():
    return [v[0] for v in PRODUCTS.values()]
