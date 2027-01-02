"""The Runix Lab AI Operating System: five layers, unified naming and access tiers.

One canonical architectural model powering:
  - the homepage AI OS blueprint (#platform, tools/stack_build.py),
  - the header Products menu and footer sitemap (tools/flagship_nav.py),
  - the product-page layer locators and templates (tools/product_template.py),
  - cross-cutting solution/agent/roadmap hubs (tools/build_solutions.py),
  - automated status and architecture checks (tools/qa.py).

Naming discipline (one clean pattern per layer, no ampersands):
  - Layer 05 Agents         : Runix <Domain> (6 peer domain agents)
  - Layer 04 Gateway        : <Function> Gateway (Model, Benchmark, Sandbox, Data)
  - Layer 03 Models         : <Type> Models (Foundation, Open-Weight, Domain, Edge)
  - Layer 02 Data           : <Domain> Data (6 domains) + Data Lake, Data Pipeline
  - Layer 01 Infrastructure : Runix <Infra> (FS, Cache, Sandbox, Multi-FS, Payment, CDN)

Access / maturity tiers:
  - open      : Open Access — live in production today
  - early     : Early Access — active customer deployments and scoped engagements
  - whitelist : Whitelist — cohort onboarding and design partners
  - planned   : Planned — architectural roadmap, not yet shipped
"""

# (key, number, name, role) -- top to bottom, the order they are drawn in.
LAYERS = [
    ("applications", 5, "Agents", "Six peer domain agents: Code, Science, Robotics, Industry, Finance and Legal"),
    ("gateway", 4, "Gateway", "Unified routing across Model, Benchmark, Sandbox and Data Gateways"),
    ("models", 3, "Models", "Four model tiers: Foundation, Open-Weight, Domain and Edge Models"),
    ("data", 2, "Data", "Six domain datasets (Code, Science, Robotics, Cyber, Finance, Legal) with Data Lake and Pipeline"),
    ("infrastructure", 1, "Infrastructure", "Runix FS, Cache, Sandbox, Multi-FS, Payment and planned CDN"),
]

# Compact Unix analogy label per layer for the OS canvas rail (no ampersands).
UNIX_ANALOGY = {
    "applications": "Domain Apps",
    "gateway": "Unified Routing",
    "models": "Model Tiers",
    "data": "Domain Data",
    "infrastructure": "Core Foundation",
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
               "Foundation models, self-hosted open weights, domain fine-tuning and edge models",
               "models", "early access", "New"),
    "data": ("data.html", "/data", "Runix Data",
             "Code, science, robotics, cyber, finance and legal datasets with Data Lake",
             "data", "early access", "New"),
    "pipeline": ("pipeline.html", "/pipeline", "Runix Pipeline",
                 "Six-stage auditable data pipeline, lakehouse ingestion and PII masking",
                 "data", "in development", ""),
    "fs": ("fs.html", "/fs", "Runix FS",
           "Cached AI file system, Runix Sandbox and multi-filesystem federation",
           "infrastructure", "early access", ""),
}

# Master AI OS blueprint modules per layer — unified naming, zero ampersands,
# explicit maturity tier (`open`, `early`, `whitelist`, `planned`).
# Optional `subrow: True` places platform tiles cleanly on a compact 2nd row inside the layer.
OS_MODULES = {
    "applications": [
        {
            "id": "code", "short": "Runix Code", "kw": "Software Eng",
            "name": "Runix Code", "href": "/code",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Software engineering agent delivering repository-grounded multi-file diffs, sandboxed test runs and seat cost attribution.",
            "meta": "Software Engineering",
        },
        {
            "id": "science", "short": "Runix Science", "kw": "AI for Science",
            "name": "Runix Science", "href": "/agents#science",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Scientific research agent for antibody and protein sequence analysis, patent prior-art synthesis and lab workflows.",
            "meta": "AI for Science",
        },
        {
            "id": "robotics", "short": "Runix Robotics", "kw": "Embodied AI",
            "name": "Runix Robotics", "href": "/agents#robotics",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Embodied AI agent spanning multimodal trajectory curation, simulation evaluation loops and edge policy deployment.",
            "meta": "Embodied AI",
        },
        {
            "id": "industry", "short": "Runix Industry", "kw": "Manufacturing",
            "name": "Runix Industry", "href": "/agents#industry",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Industrial operations agent for SOP and CAD/spec extraction, equipment telemetry triage and human approval gates.",
            "meta": "Manufacturing",
        },
        {
            "id": "finance", "short": "Runix Finance", "kw": "Finance",
            "name": "Runix Finance", "href": "/agents#finance",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Financial workflow agent for filings and table numeric reconciliation, period alignment and source citations.",
            "meta": "Finance",
        },
        {
            "id": "legal", "short": "Runix Legal", "kw": "Legal",
            "name": "Runix Legal", "href": "/agents#legal",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Legal review agent for clause comparison, jurisdictional citation integrity, redlines and zero-training terms.",
            "meta": "Legal",
        },
    ],
    "gateway": [
        {
            "id": "router", "short": "Model Gateway", "kw": "Runix Router",
            "name": "Model Gateway (Runix Router)", "href": "/router",
            "tier": "open", "tier_label": "Open Access",
            "desc": "One OpenAI-compatible API across foundation, self-hosted and edge models with key custody, quotas, failover and USD billing.",
            "meta": "router.runixcloud.io/v1",
            "host": "router.runixcloud.io",
        },
        {
            "id": "bench", "short": "Benchmark Gateway", "kw": "Runix Bench",
            "name": "Benchmark Gateway (Runix Bench)", "href": "/bench",
            "tier": "open", "tier_label": "Open Access",
            "desc": "MIT open-source external verification measuring model fidelity, list-price accuracy, 30-day stability, speed and cache.",
            "meta": "benchmark.runixcloud.io",
            "host": "benchmark.runixcloud.io",
        },
        {
            "id": "sandbox-gw", "short": "Sandbox Gateway", "kw": "Agent Tool Exec",
            "name": "Sandbox Gateway", "href": "/router#gateways",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Routes multi-turn agent tool loops and isolated Layer 01 Sandbox runs under per-key budgets and network egress policies.",
            "meta": "Control Plane",
        },
        {
            "id": "data-gw", "short": "Data Gateway", "kw": "Governed Ingestion",
            "name": "Data Gateway", "href": "/router#gateways",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Policy-enforced ingestion gateway applying fail-closed PII redaction, licence checks and schema routing into Layer 02.",
            "meta": "Governed Ingestion",
        },
    ],
    "models": [
        {
            "id": "foundation-models", "short": "Foundation Models", "kw": "Cloud LLMs",
            "name": "Foundation Models", "href": "/router-models",
            "tier": "open", "tier_label": "Open via Router",
            "desc": "Frontier cloud LLMs via Runix Router: five catalogued list-price vendors (Claude 5, GPT-5.6, Qwen3, GLM-5, MiniMax), plus Google Gemini 3 and DeepSeek-V4 via GET /v1/models.",
            "meta": "5 priced vendors · +Gemini 3, DeepSeek-V4",
        },
        {
            "id": "open-weight-models", "short": "Open-Weight Models", "kw": "Self-Hosted VPC",
            "name": "Open-Weight Models", "href": "/models#tiers",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Dedicated single-tenant hosting of DeepSeek, Qwen, Llama, Mistral and Gemma inside your VPC or isolated GPU clusters.",
            "meta": "models.runixcloud.io · Single-tenant VPC",
            "host": "models.runixcloud.io",
        },
        {
            "id": "domain-models", "short": "Domain Models", "kw": "Fine-Tuned Tasks",
            "name": "Domain Models", "href": "/models",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Task-specific models fine-tuned with SFT, LoRA, QLoRA and DPO on Layer 02 domain data and evaluated against your live baseline before rollout.",
            "meta": "SFT · LoRA · DPO · Baseline Eval",
        },
        {
            "id": "edge-models", "short": "Edge Models", "kw": "1B&ndash;14B On-Device",
            "name": "Edge Models", "href": "/models#tiers",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Compact quantised 1B&ndash;14B specialist models distilled for on-device hardware, robotics and air-gapped low-latency routing.",
            "meta": "On-device · Quantised",
        },
    ],
    "data": [
        {
            "id": "code-data", "short": "Code Data", "kw": "Verified Tasks",
            "name": "Code Data", "href": "/code-data",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Repository and coding-agent datasets where every task is executed in clean containers with SPDX licence and secret checks.",
            "meta": "Container-verified",
        },
        {
            "id": "science-data", "short": "Science Data", "kw": "Patents · Proteins",
            "name": "Science Data", "href": "/ai-for-science-data",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Curated patent prior-art records, antibody and protein sequence datasets with per-record provenance and source splits.",
            "meta": "AI for Science",
        },
        {
            "id": "robotics-data", "short": "Robotics Data", "kw": "Trajectories",
            "name": "Robotics Data", "href": "/embodied-ai-data",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Multimodal sensor streams, episode trajectories and evaluation splits structured for embodied AI and robotics teams.",
            "meta": "Embodied AI",
        },
        {
            "id": "cyber-data", "short": "Cyber Data", "kw": "Security · PII",
            "name": "Cyber Data", "href": "/cybersecurity-data",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Normalised vulnerability advisory corpora alongside fail-closed PII masking and credential scrubbing rules.",
            "meta": "Cybersecurity",
        },
        {
            "id": "finance-data", "short": "Finance Data", "kw": "Filings · Audit",
            "name": "Finance Data", "href": "/finance-data",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Structured financial filings, disclosures and numeric reconciliation sets with strict period alignment.",
            "meta": "Finance",
        },
        {
            "id": "legal-data", "short": "Legal Data", "kw": "Contracts",
            "name": "Legal Data", "href": "/legal-data",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Jurisdiction-aware legal clauses, statutes and contract review datasets with citation provenance.",
            "meta": "Legal",
        },
        {
            "id": "data-lake", "short": "Data Lake", "kw": "Versioned S3 Lakehouse",
            "name": "Data Lake", "href": "/data#lake",
            "tier": "early", "tier_label": "Early Access",
            "subrow": True,
            "desc": "Versioned multimodal Parquet/JSONL lakehouse in your S3 or GCS storage mounted via Runix FS with full lineage.",
            "meta": "data.runixcloud.io · Customer S3 / GCS",
            "host": "data.runixcloud.io",
        },
        {
            "id": "data-pipeline", "short": "Data Pipeline", "kw": "6-Stage Data Factory",
            "name": "Data Pipeline (Runix Pipeline)", "href": "/pipeline",
            "tier": "whitelist", "tier_label": "Whitelist",
            "subrow": True,
            "desc": "Six-stage auditable data factory (ingest, exact/near/semantic dedupe, extract, mask, report, deliver) built with design partners.",
            "meta": "Design partners · 6-stage factory",
        },
    ],
    "infrastructure": [
        {
            "id": "fs", "short": "Runix FS", "kw": "POSIX Storage",
            "name": "Runix FS", "href": "/fs",
            "tier": "early", "tier_label": "Early Access",
            "desc": "High-performance POSIX file system over S3-compatible object storage (FUSE, CSI, SDKs, built on Apache 2.0 Curvine).",
            "meta": "fs.runixcloud.io · Apache 2.0 Curvine",
            "host": "fs.runixcloud.io",
        },
        {
            "id": "cache", "short": "Runix Cache", "kw": "Tiered Cache",
            "name": "Runix Cache", "href": "/fs#how",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Distributed memory, SSD and HDD cache tiers in front of object storage to keep GPU training and inference jobs fed without data copies.",
            "meta": "Memory · SSD · HDD Tiers",
        },
        {
            "id": "sandbox", "short": "Runix Sandbox", "kw": "Isolated Exec",
            "name": "Runix Sandbox", "href": "/fs#infra-suite",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Fast-boot isolated execution environments with CPU, memory and egress caps for coding tests, scientific scripts and agent tools.",
            "meta": "Isolated Containers",
        },
        {
            "id": "multi-fs", "short": "Runix Multi-FS", "kw": "Multi-Cloud FS",
            "name": "Runix Multi-FS", "href": "/fs#infra-suite",
            "tier": "whitelist", "tier_label": "Whitelist",
            "desc": "Unified global namespace federating S3, GCS, Azure Blob, MinIO and HDFS with per-mount cache, sync and lifecycle policies.",
            "meta": "Cross-Cloud Federation",
        },
        {
            "id": "payment", "short": "Runix Payment", "kw": "Metering · USD",
            "name": "Runix Payment", "href": "/plans",
            "tier": "early", "tier_label": "Early Access",
            "desc": "Usage-based USD metering, per-key spend limits, itemised statements and hosted Stripe/Airwallex checkout powering Runix accounts.",
            "meta": "Metering · Invoicing · Checkout",
        },
        {
            "id": "cdn", "short": "Runix CDN", "kw": "Edge Delivery",
            "name": "Runix CDN", "href": "/roadmap",
            "tier": "planned", "tier_label": "Planned",
            "desc": "Planned regional edge delivery for model weights, large dataset shards and generated media assets close to GPU clusters and users.",
            "meta": "Planned Infrastructure",
        },
    ],
}

# Strategic OS Blueprint subsystems completing the AI Unix architecture (explicitly
# marked as planned architectural roadmap, not yet shipped).
OS_BLUEPRINT = {
    "applications": (
        "Shared Agent Runtime",
        "Planned shared memory bus, tool permissions, human approval checkpoints and replayable trajectory evals across all domain agents.",
    ),
    "gateway": (
        "Semantic Cache Observability Bus",
        "Planned prefix-aware caching, OpenTelemetry request traces and automatic cost-anomaly circuit breakers across models and sandboxes.",
    ),
    "models": (
        "Frontier-to-Small Distillation Loop",
        "Planned shadow-traffic evaluation designed to turn high-volume cloud calls into verified self-hosted or edge weights without client code changes.",
    ),
    "data": (
        "Verified Execution Feedback Flywheel",
        "Planned customer opt-in loop to feed container-verified patches, approved diffs and cited scientific outputs back into fresh training and eval sets.",
    ),
    "infrastructure": (
        "GPU Weight Streaming KV Fabric",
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
                     "Code, Science, Robotics, Industry, Finance and Legal"),
}

AGENT_DOMAINS = [
    ("engineering", "Software engineering", "code"),
    ("media", "Media and comic drama", "comic"),
]


def products_in(layer):
    return [k for k, v in PRODUCTS.items() if v[4] == layer]


def product_pages():
    return [v[0] for v in PRODUCTS.values()]
