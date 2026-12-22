"""The Runix Lab AI Operating System: five layers, access tiers and OS blueprint.

One canonical architectural model powering:
  - the homepage AI OS Master Canvas (tools/stack_build.py),
  - the header Products menu and footer sitemap (tools/flagship_nav.py),
  - the product-page layer locators and templates (tools/product_template.py),
  - cross-cutting solution/agent/roadmap hubs (tools/build_solutions.py),
  - automated status and architecture checks (tools/qa.py).

Access / maturity tiers (ordered from immediately usable to future blueprint):
  - open      : Open Access — live in production today (Router, Bench, Cloud Models)
  - early     : Early Access — active customer deployments & scoped engagements
  - whitelist : Whitelist — cohort/whitelist onboarding & product design
  - blueprint : OS Blueprint — planned system-level subsystems completing AI Unix
"""

# (key, number, name, role) -- top to bottom, the order they are drawn in.
LAYERS = [
    ("applications", 5, "Agents", "Six peer-level domain agents: Code, Science, Robotics, Industry, Finance &amp; Legal"),
    ("gateway", 4, "Gateway", "Unified live control plane for models, agents, sandboxes, data &amp; benchmarks"),
    ("models", 3, "Models", "Cloud foundation models (open via Router), self-hosted open weights &amp; edge models"),
    ("data", 2, "Data", "Multi-domain corpora (patents, proteins, code), AI Data Lake, pipeline &amp; security"),
    ("infrastructure", 1, "Infrastructure", "High-performance cached POSIX FS, isolated sandboxes &amp; multi-FS federation"),
]

# Compact Unix analogy label per layer for the one-screen OS canvas rail.
UNIX_ANALOGY = {
    "applications": "Userland",
    "gateway": "Live Control",
    "models": "3 Tiers",
    "data": "Lake &amp; Pipes",
    "infrastructure": "FS &amp; Exec",
}

# Canonical product pages (kept in sync with docs/, plans.html, product_template.py, qa.py).
# key -> (page, href, name, one-line description, layer, status, tag)
PRODUCTS = {
    "code": ("code.html", "/code", "Runix Code",
             "Repository-grounded coding agent with reviewable diffs and team controls",
             "applications", "waitlist open", ""),
    "comic": ("comic.html", "/comic", "Runix Comic",
              "Studio agent for serialised comic dramas, script to episode",
              "applications", "waitlist open", ""),
    "router": ("router.html", "/router", "Runix Router",
               "Unified gateway aggregating models, agents, sandboxes and data flows",
               "gateway", "available", ""),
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

# Master AI OS Canvas modules per layer — zero duplication, peer-level layout,
# explicit maturity tier (`open`, `early`, `whitelist`) and optional live host.
# Each entry: dict(id, name, href, tier, tier_label, desc, meta, host?)
OS_MODULES = {
    "applications": [
        {
            "id": "code", "short": "Runix Code", "kw": "Software Eng",
            "name": "Runix Code", "href": "/code",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Software engineering: repo-grounded multi-file diffs, sandboxed test runs and seat cost attribution.",
            "meta": "Software Engineering",
        },
        {
            "id": "science", "short": "Runix Science", "kw": "AI for Science",
            "name": "Runix Science", "href": "/agents#science",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "AI for Science: antibody and protein sequence analysis, patent prior-art synthesis and lab workflows.",
            "meta": "AI for Science",
        },
        {
            "id": "robotics", "short": "Runix Robotics", "kw": "Embodied AI",
            "name": "Runix Robotics", "href": "/agents#robotics",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Embodied AI: multimodal trajectory curation, simulation eval loops and edge policy deployment.",
            "meta": "Embodied AI",
        },
        {
            "id": "industry", "short": "Runix Industry", "kw": "Manufacturing",
            "name": "Runix Industry", "href": "/agents#industry",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Industrial operations: SOP and CAD/spec extraction, equipment telemetry triage and approval gates.",
            "meta": "Manufacturing",
        },
        {
            "id": "finance", "short": "Runix Finance", "kw": "Finance",
            "name": "Runix Finance", "href": "/agents#finance",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Financial workflows: filings and table numeric reconciliation, period alignment and source citations.",
            "meta": "Finance &amp; Ops",
        },
        {
            "id": "legal", "short": "Runix Legal", "kw": "Legal",
            "name": "Runix Legal", "href": "/agents#legal",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Legal review: clause comparison, jurisdictional citation integrity, redlines and zero-training terms.",
            "meta": "Legal &amp; Compliance",
        },
    ],
    "gateway": [
        {
            "id": "router", "short": "Runix Router", "kw": "Model Gateway · Open",
            "name": "Runix Router · Model&nbsp;Gateway", "href": "/router",
            "tier": "open", "tier_label": "Open Access",
            "desc": "One OpenAI-compatible API across cloud, self-hosted and edge models with key custody, quotas, failover and USD billing.",
            "meta": "router.runixcloud.io/v1",
            "host": "router.runixcloud.io",
        },
        {
            "id": "bench", "short": "Runix Bench", "kw": "Benchmark · MIT",
            "name": "Runix Bench · Benchmark&nbsp;Gateway", "href": "/bench",
            "tier": "open", "tier_label": "Open Access",
            "desc": "MIT open-source external verification measuring model fidelity, list-price accuracy, 30-day stability, speed and cache.",
            "meta": "benchmark.runixcloud.io",
            "host": "benchmark.runixcloud.io",
        },
        {
            "id": "agent-agg", "short": "Agent &amp; Sandbox", "kw": "Tool &amp; Exec Hub",
            "name": "Agent &amp; Sandbox&nbsp;Aggregation", "href": "/router#gateways",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Routes multi-turn agent tool loops and isolated Layer 01 Sandbox execution under per-key budgets and egress policies.",
            "meta": "Control Plane",
        },
        {
            "id": "data-gw", "short": "Data Gateway", "kw": "PII &amp; Ingestion",
            "name": "Runix Data&nbsp;Gateway", "href": "/router#gateways",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Policy-enforced ingestion gateway applying fail-closed PII redaction, licence checks and schema routing into Layer 02.",
            "meta": "Ingestion &amp; PII",
        },
    ],
    "models": [
        {
            "id": "cloud-models", "short": "Cloud Models", "kw": "Claude · GPT · Qwen · GLM · +3",
            "name": "Cloud Foundation&nbsp;Models", "href": "/router-models",
            "tier": "open", "tier_label": "Open via Router",
            "desc": "Five catalogued list-price vendors (Claude 5, GPT-5.6, Qwen3, GLM-5, MiniMax), plus Google Gemini 3 and DeepSeek-V4 via GET /v1/models.",
            "meta": "5 priced vendors · +Gemini 3 &amp; DeepSeek",
        },
        {
            "id": "self-hosted", "short": "Self-Hosted Weights", "kw": "DeepSeek · Qwen · Llama",
            "name": "Self-Hosted &amp; Tuned&nbsp;Weights", "href": "/models#tiers",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Dedicated single-tenant hosting and SFT / LoRA / QLoRA / DPO fine-tuning of DeepSeek, Qwen, Llama, Mistral and Gemma.",
            "meta": "VPC · Single-tenant",
            "host": "models.runixcloud.io",
        },
        {
            "id": "edge-models", "short": "Edge &amp; Small", "kw": "1B&ndash;14B On-Device",
            "name": "Edge &amp; Small&nbsp;Models", "href": "/models#tiers",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Compact quantised 1B&ndash;14B specialist models distilled for on-device hardware, robotics and air-gapped low-latency routing.",
            "meta": "On-device · Quantised",
        },
    ],
    "data": [
        {
            "id": "corpora", "short": "Domain Corpora", "kw": "Patents · Proteins · Code",
            "name": "Multi-Domain Corpora", "href": "/data#domains",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Curated datasets with field-specific rules: verified Code, Patents &amp; Proteins, Robotics, Finance, Legal and Security.",
            "meta": "Patents · Proteins · Code",
            "host": "data.runixcloud.io",
        },
        {
            "id": "lake", "short": "AI Data Lake", "kw": "Versioned S3 Lake",
            "name": "AI Data&nbsp;Lake", "href": "/data#lake",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Versioned multimodal Parquet/JSONL lakehouse on S3 and Runix FS with per-record provenance, SPDX licences and source splits.",
            "meta": "Versioned Lakehouse",
        },
        {
            "id": "security-data", "short": "Cybersecurity", "kw": "Fail-Closed PII",
            "name": "Data Cybersecurity", "href": "/cybersecurity-data",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Fail-closed PII masking, credential scrubbing, vulnerability advisory corpora and tamper-evident delivery quality reports.",
            "meta": "Fail-closed Governance",
        },
        {
            "id": "pipeline", "short": "Runix Pipeline", "kw": "6-Stage Factory",
            "name": "Runix Pipeline", "href": "/pipeline",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Six-stage auditable data factory (ingest, exact/near/semantic dedupe, extract, mask, report, deliver) built with design partners.",
            "meta": "In development · Design partners",
        },
    ],
    "infrastructure": [
        {
            "id": "fs", "short": "Runix FS", "kw": "Cached POSIX · Curvine",
            "name": "Runix FS · Cached&nbsp;POSIX", "href": "/fs",
            "tier": "early", "tier_label": "Early Access",
            "desc": "High-performance POSIX file system and memory/SSD/HDD cache over S3 (FUSE, CSI, SDKs, built on Apache 2.0 Curvine).",
            "meta": "fs.runixcloud.io",
            "host": "fs.runixcloud.io",
        },
        {
            "id": "sandbox", "short": "Runix Sandbox", "kw": "Isolated Execution",
            "name": "Runix Sandbox", "href": "/fs#infra-suite",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Fast-boot isolated execution environments with CPU, memory and egress caps for coding tests, scientific scripts and agent tools.",
            "meta": "Isolated Execution",
        },
        {
            "id": "multi-fs", "short": "Runix Multi-FS", "kw": "S3 · GCS · Azure · HDFS",
            "name": "Runix Multi-FS", "href": "/fs#infra-suite",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Unified global namespace federating S3, GCS, Azure Blob, MinIO and HDFS with per-mount cache/sync and lifecycle policies.",
            "meta": "Cross-Cloud Federation",
        },
    ],
}

# Companion layer notes for additional Whitelist products kept outside OS Blueprint.
OS_LAYER_NOTES = {
    "applications": (
        "Also on Layer 05 (Whitelist): ",
        "/comic",
        "Runix Comic",
        ", end-to-end studio agent for serialised comic dramas.",
    ),
}

# Strategic OS Blueprint subsystems completing the AI Unix architecture (explicitly
# marked as planned architectural roadmap, not yet shipped).
OS_BLUEPRINT = {
    "applications": (
        "Shared Agent Runtime &amp; Eval Harness",
        "Planned shared memory bus, tool permissions, human approval checkpoints and replayable trajectory evals across all domain agents.",
    ),
    "gateway": (
        "Cross-Provider Semantic Cache &amp; Observability Bus",
        "Planned prefix-aware caching, OpenTelemetry request traces and automatic cost-anomaly circuit breakers across models and sandboxes.",
    ),
    "models": (
        "Continuous Eval &amp; Frontier-to-Small Distillation Loop",
        "Planned shadow-traffic evaluation designed to turn high-volume cloud calls into verified self-hosted or edge weights without client code changes.",
    ),
    "data": (
        "Opt-In Verified Execution Feedback Flywheel",
        "Planned customer opt-in loop to feed container-verified patches, approved diffs and cited scientific outputs back into fresh training and eval sets.",
    ),
    "infrastructure": (
        "GPU Weight Streaming &amp; Distributed KV-Cache Fabric",
        "Planned model checkpoint streaming and multi-node KV-cache offloading over Runix FS memory and NVMe tiers to reduce inference cold-start time.",
    ),
}

# The Data layer's domains, from tools/domains.py.
from domains import DOMAINS as _DOMAIN_PAGES  # noqa: E402
DOMAINS = [(d["slug"], d["name"], d["key"] == "code") for d in _DOMAIN_PAGES]

QUALIFIER = {
    "router": "open access", "bench": "open source", "fs": "deployed per customer",
    "models": "by engagement", "data": "by engagement",
    "pipeline": "design partners", "code": "whitelist", "comic": "whitelist",
}

LAYER_OF = {key: (num, name) for key, num, name, _ in LAYERS}

SITES = {
    "router": "router.runixcloud.io",
    "bench": "benchmark.runixcloud.io",
    "models": "models.runixcloud.io",
    "data": "data.runixcloud.io",
    "fs": "fs.runixcloud.io",
}

HUBS = {
    "applications": ("/agents", "Agents by domain",
                     "Code, Science, Robotics, Industry, Finance &amp; Legal"),
}

AGENT_DOMAINS = [
    ("engineering", "Software engineering", "code"),
    ("media", "Media and comic drama", "comic"),
]


def products_in(layer):
    return [k for k, v in PRODUCTS.items() if v[4] == layer]


def product_pages():
    return [v[0] for v in PRODUCTS.values()]
