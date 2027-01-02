#!/usr/bin/env python3
"""One template for the eight product pages (2026-09-30 redesign, v2).

Design: the canvas "Runix Lab Site Redesign", artboard 04. Every product page
gets the same shell around the copy it already has:

  * a product bar under the header: name, layer, status, the page's sections,
    the primary action (sticky, so the reader always knows where they are);
  * one hero: copy on the left, an at-a-glance panel on the right; the code
    sample a page used to carry in its hero moves to an example band below;
  * numbered sections, in one order: overview, capabilities, how it works,
    specifications, works with, how to start, questions, close;
  * a specifications table and a works-with block (the layers above and
    below, linked) on every page; a how-to-start block on the pages that
    lacked one.

The prose sections that were fact-checked stay where they are; the template
adds around them. Content comes from PRODUCTS below and is written only from
what the site already states elsewhere. Idempotent: generated blocks carry
markers and are re-rendered on every run. Run from the site root, after
flagship_nav.py and stack_build.py.
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from stack import PRODUCTS as STACK, LAYER_OF  # noqa: E402

BENCH_REPO = "https://github.com/cuihuan/llm-gateway-bench"

CURL = '''<div class="term">
        <div class="term-bar"><i></i><i></i><i></i><b>one request, any model</b></div>
<pre>$ curl https://router.runixcloud.io/v1/chat/completions \\
    -H <span class="g">"Authorization: Bearer $RUNIX_API_KEY"</span> \\
    -d <span class="g">'{"model": "your-model-id",
         "messages": [{"role": "user", "content": "Hello"}]}'</span></pre>
      </div>'''

PRODUCTS = {
    "router": {
        "sub": "The unified aggregation gateway for your AI stack: one OpenAI-compatible API aggregating cloud and self-hosted models, agent tool traffic, isolated sandboxes and policy-checked data flows — with central key custody, per-key quotas and cost logs.",
        "note": 'Evaluation credits on request; no card, nothing to install. Billing is usage-based in USD, <a href="/plans">quoted per workload</a>.',
        "glance": [
            ("Role", "Runix LLM gateway: one control plane for models, agents, sandboxes and data"),
            ("Gateways", "Model Gateway, Agent/Sandbox Router, Data Gateway &amp; Runix Bench"),
            ("Interface", 'OpenAI-compatible API (<a href="https://router.runixcloud.io/"><code>router.runixcloud.io</code></a><code>/v1</code>)'),
            ("Keys &amp; limits", "Per key: quota, expiry, allowed models, sandbox &amp; IP allowlist"),
            ("Models", 'Cloud &amp; self-hosted models; public list prices <a href="/router-models">on the catalogue</a>'),
            ("Request log", "Model, tokens, cost and request id, per call"),
            ("Data terms", "Content never used for training; fail-closed PII hooks"),
            ("Contracting", "Runix AI Inc (US) or Runix Cloud Limited (Hong Kong) &middot; MSA &amp; DPA on request"),
            ("Status", "Available; accounts opened by our team"),
        ],
        "example": (CURL, "one request, any model",
                    'An OpenAI-compatible request. The model is named by its vendor\'s own id, and <code>GET /v1/models</code> lists every id a key may call.'),
        "specs": [
            ("API surface", "Chat completions, Responses and model listing, with server-sent events for streaming", '<a href="/docs/router">Router quickstart</a>'),
            ("Model selection", 'The vendor\'s own model id; <code>GET /v1/models</code> lists what a key may call', '<a href="/docs/router">Router quickstart</a>'),
            ("Models and prices", "Every model on the catalogue at its vendor's public list price; contract rates in writing", '<a href="/router-models">Models catalogue</a>'),
            ("Provider failure", "OpenAI-style error with a request id; failover between providers set up per account", '<a href="/reliability">Reliability</a>'),
            ("Limits", "Per key: quota, expiry, allowed models and IP allowlist, changed without a redeploy", '<a href="/access">Access</a>'),
            ("Errors", "OpenAI-style error envelope, with a request id on every response", '<a href="/docs/router">Router quickstart</a>'),
            ("Data handling", "Content processed to serve the request; operational metadata kept for billing and support", '<a href="/privacy">Privacy Policy</a> and <a href="/security">Security</a>'),
            ("Transport", "TLS 1.3 and 1.2; 1.0 and 1.1 refused", '<a href="/security">Security</a>'),
            ("Service level", "No public uptime figure; service levels agreed per account in the order form", '<a href="/reliability">Reliability</a>'),
            ("Billing", "Usage-based in USD, per token or per request by model; prepaid balance or invoice", '<a href="/plans">Pricing</a>'),
            ("Verification", "External MIT benchmark probing model fidelity, list-price accuracy, 30-day stability, speed and cache", '<a href="/bench">Runix Bench</a>'),
            ("Contracting", "Runix AI Inc (Wyoming, US, 2026-002036618) or Runix Cloud Limited (Hong Kong, BRN 81929192); MSA &amp; DPA on request", '<a href="/about">About</a> and <a href="/resources">Resources</a>'),
        ],
        "with": [
            ("Above &middot; 05 Agents", "Layer 05 Domain Agents", "Six peer domain agents (Code, Science, Robotics, Industry, Finance and Legal) plus Runix Comic can route model and sandbox traffic through Router.", "/agents", "Explore domain agents"),
            ("Below &middot; 03 Models", "Runix Models", "A model tuned on your data sits behind Router next to the hosted providers, on dedicated capacity.", "/models", "Explore Runix Models"),
            ("The whole stack", "Five layers, eight products", "How Router fits with data, storage and the agents on top.", "/#platform", "See the stack"),
        ],
        "after_specs": [("/router-models", "Models")],
        "start": [
            ("Tell us what you are building", "Models, expected volume, latency needs. We reply within one business day and set the account up."),
            ("Evaluate before you pay", "Evaluation credits on request, the full product, no card. Integration is a base-URL change."),
            ("Go to production in writing", "Rates stated before you commit; MSA and DPA on request; prepaid balance or invoice, in USD."),
        ],
        "labels": {"Unified gateway": "Gateways", "three things that block": "Capabilities", "one request": "How it works", "Runix LLM gateway": "Identity"},
    },
    "models": {
        "glance": [
            ("Four tiers", "Foundation, self-hosted open-weight, domain fine-tuned &amp; edge models"),
            ("Self-hosted", "DeepSeek, Qwen, Llama, Mistral, Gemma; licence checked first"),
            ("Edge &amp; small", "Quantised 1B&ndash;14B specialists for on-device &amp; low-latency routing"),
            ("Methods", "Supervised fine-tuning, LoRA, QLoRA, distillation &amp; DPO"),
            ("Evaluation", "Held-out baseline comparison before rollout"),
            ("Serving", "Single-tenant VPC or edge runtime; unified behind Runix Router"),
            ("Your data", "Trains the model you commission, and nothing else"),
            ("Contracting", "Runix AI Inc (US) or Runix Cloud Limited (Hong Kong) &middot; MSA &amp; DPA on request"),
            ("Status", "Cloud tier open via Router; self-hosted &amp; domain in early access; edge on whitelist"),
        ],
        "example": (None, "engagement spec (example)", "An illustrative spec, not a product API. Every field is agreed per engagement before any training starts: model tier, base family and licence, tuning method, baseline evaluation and deployment target."),
        "specs": [
            ("Foundation tier", "Frontier cloud models accessed uniformly via Layer 04 Runix Router at vendor public list prices", '<a href="/router-models">Models catalogue</a>'),
            ("Open-weight tier", "Dedicated single-tenant hosting of DeepSeek, Qwen, Llama, Mistral and Gemma in your VPC or isolated GPUs", '<a href="/models#tier-matrix">4-tier matrix</a>'),
            ("Domain tier", "Task-specific SFT, LoRA, QLoRA and DPO fine-tuning on your data or Layer 02 Runix Data", '<a href="/models#tier-matrix">4-tier matrix</a>'),
            ("Edge tier", "Compact quantised 1B&ndash;14B models for on-device, robotics and air-gapped low-latency workloads", '<a href="/models#tier-matrix">4-tier matrix</a>'),
            ("Tuning methods", "Supervised fine-tuning, LoRA, QLoRA, distillation and preference tuning (DPO)", '<a href="/docs/models">Engagement guide</a>'),
            ("Evaluation", "Source-split held-out sets; before-and-after comparison against your live baseline", "This page"),
            ("Serving &amp; API", "Dedicated single-tenant OpenAI-compatible endpoint behind Runix Router or called directly", '<a href="/router">Runix Router</a>'),
            ("Data use", "Customer data trains and evaluates only your commissioned model; never used to train shared models", '<a href="/terms">Terms of Service, section 5</a>'),
            ("Contracting", "Runix AI Inc (Wyoming, US, 2026-002036618) or Runix Cloud Limited (Hong Kong, BRN 81929192); MSA &amp; DPA on request", '<a href="/about">About</a> and <a href="/resources">Resources</a>'),
            ("Pricing", "Cloud tier usage-based at vendor list price; self-hosted, domain and edge quoted per engagement before training", '<a href="/plans">Pricing</a>'),
        ],
        "with": [
            ("Above &middot; 04 Gateway", "Runix Router", "Cloud, self-hosted and edge models answer behind one unified OpenAI-compatible gateway.", "/router", "Explore Runix Router"),
            ("Below &middot; 02 Data", "Runix Data", "Multi-domain data lake, patents, protein corpora and security rules feeding training and eval.", "/data", "Explore Runix Data"),
            ("The whole stack", "Five layers, eight products", "How Models connects the Data layer below to the unified Gateway above.", "/#platform", "See the stack"),
        ],
        "labels": {"Four model categories": "Tiers", "Compare all four": "Matrix", "From base model": "Capabilities", "Where it sits": "How it works", "Selection criteria": "Criteria", "When a tuned model": "Fit", "Runix Models:": "Governance", "early access works": "How to start"},
    },
    "data": {
        "glance": [
            ("Architecture", "Multi-domain corpora, AI Data Lake, Runix Pipeline &amp; Data Cybersecurity"),
            ("Domains", "Code (focus), patents &amp; proteins (Science), robotics, finance, legal, cybersecurity"),
            ("Data lake", "Versioned Parquet/JSONL over S3 with SPDX licence &amp; provenance lineage"),
            ("Security", "Fail-closed PII masking, secret scrubbing &amp; vulnerability corpora rules"),
            ("Evaluation", "Source-level train/eval splits; quantitative quality report per delivery"),
            ("Tooling", "Runix Pipeline (six auditable stages)"),
            ("Pricing", "Per project or by volume, quoted first"),
            ("Status", "Early access, by engagement"),
        ],
        "example": (None, "example record", "An illustrative record. Every accepted record carries its source, its licence, the deduplication decision and the checks it passed; a dropped record carries the reason, and the quality report counts both."),
        "specs": [
            ("Domains &amp; corpora", "Code, patent filings, protein/antibody biology, robotics trajectories, finance, legal and cybersecurity", '<a href="/data#domains">The domains</a>'),
            ("AI Data Lake", "Versioned multimodal datasets stored on S3/Runix FS with per-record provenance and licence tags", '<a href="/data#lake">Data Lake &amp; Security</a>'),
            ("Data cybersecurity", "Fail-closed PII masking, credential scrubbing and normalised security advisory rules", '<a href="/cybersecurity-data">Cybersecurity data</a>'),
            ("Code tasks", "Verified in clean containers: fail-to-pass and pass-to-pass tests with zero regression", '<a href="/code-data">Code data</a>'),
            ("Deliverables", "Parquet/JSONL lake tables, databases or Data Gateway feeds; batch or continuous", "This page"),
            ("Quality report", "Coverage, exact/near/semantic dedupe counts, extraction confidence and drop reasons", '<a href="/docs/data">Engagement guide</a>'),
            ("Evaluation split", "Split from training data by source so near-duplicates never leak across splits", "This page"),
            ("Pricing", "Per project or by volume, quoted before any work starts", '<a href="/plans">Pricing</a>'),
        ],
        "with": [
            ("Above &middot; 03 Models", "Runix Models", "Clean training and evaluation lakes feed self-hosted (DeepSeek, Qwen) and edge models.", "/models", "Explore Runix Models"),
            ("Same layer &middot; 02 Data", "Runix Pipeline", "Six auditable ingestion, deduplication, extraction and masking stages behind Runix Data.", "/pipeline", "Explore Runix Pipeline"),
            ("Below &middot; 01 Infrastructure", "Runix FS", "High-performance cached POSIX FS, sandboxes and Multi-FS over your object storage.", "/fs", "Explore Runix FS"),
        ],
        "labels": {"Data lake": "Platform", "Six domains": "Domains", "Domain judgement": "How it works", "every delivery": "Deliverables", "early access works": "How to start"},
    },
    "pipeline": {
        "sub": "The tooling behind Runix Data: six auditable stages that turn raw, duplicated, half-structured source material into something a model reads without choking, with a quality report at the end.",
        "note": 'Want the work done for you? That is <a href="/data">Runix Data</a>, the service built on this tooling.',
        "glance": [
            ("Stages", "Ingest, clean and dedupe, structure, mask, report, deliver"),
            ("Deduplication", "Exact, near and semantic"),
            ("Extraction", "LLM-assisted, into your schema, validated on the way out"),
            ("Masking", "Personal data masked before a model or a training set; fails closed"),
            ("Delivery", "Files, a database or an endpoint; batch or continuous"),
            ("Role", "The tooling Runix Data engagements run on"),
            ("Pricing", "Per project or by volume, quoted first"),
            ("Status", "In development, with design partners"),
        ],
        "specs": [
            ("Stages", "Ingest, clean and dedupe, structure, mask, report, deliver: each one leaves something you can inspect", '<a href="/docs/pipeline">Engagement guide</a>'),
            ("Deduplication", "Exact, near and semantic, with counts you can check", "This page"),
            ("Extraction", "LLM-assisted extraction into a schema you define, validated on the way out so malformed records fail loudly", "This page"),
            ("Masking", "Personal data identified and masked before it reaches a model or a training set; fails closed when detection is uncertain", "This page"),
            ("Quality report", "One per delivery: coverage, duplication rates, extraction confidence, and what was dropped and why", '<a href="/docs/pipeline">Engagement guide</a>'),
            ("Delivery", "Files, a database or an endpoint; batch or continuous", "This page"),
            ("Pricing", "Per project or by volume, quoted before work starts", '<a href="/plans">Pricing</a>'),
        ],
        "with": [
            ("Above &middot; 03 Models", "Runix Models", "Where model-ready data goes next: a model tuned to your task.", "/models", "Explore Runix Models"),
            ("Same layer &middot; 02 Data", "Runix Data", "The service built on this tooling, with the rules for six domains on top.", "/data", "Explore Runix Data"),
            ("Below &middot; 01 Infrastructure", "Runix FS", "Where the raw material is read from: one path over your object storage.", "/fs", "Explore Runix FS"),
        ],
        "start": [
            ("Send a sample and what you need", "A slice of the real data, not a description of it, and what has to come out. We reply within one business day."),
            ("Get a scoped plan", "Stages, trade-offs and what we will not attempt, with the price, before any work starts."),
            ("Receive the data and the report", "Batch or continuous, in the form your downstream consumes, with a quality report every time."),
        ],
        "labels": {"Six stages": "Capabilities"},
    },
    "fs": {
        "glance": [
            ("Infra suite", "Runix FS (cached POSIX), Runix Sandbox &amp; Runix Multi-FS federation"),
            ("Interfaces", "FUSE, Hadoop-compatible client, Java, Python and Rust SDKs, Kubernetes CSI"),
            ("Storage", "S3, GCS, Azure Blob, MinIO &amp; HDFS under one federated Multi-FS namespace"),
            ("Cache", "Memory, SSD and HDD distributed cache tiers on workers"),
            ("Sandboxes", "Runix Sandbox: isolated fast-boot containers for agent &amp; code execution"),
            ("Metadata", "Masters replicated with Raft"),
            ("Built on", "Curvine: Apache 2.0, CNCF Sandbox"),
            ("Status", "Early access, per deployment"),
        ],
        "example": (None, "mount an existing bucket", "Three commands: attach the bucket to the namespace, expose it as a local directory, and read it as a path. Nothing in the training code changes."),
        "specs": [
            ("Runix FS", "POSIX FUSE, Hadoop client, Java/Python/Rust SDKs and Kubernetes CSI over S3-compatible storage", '<a href="/docs/fs">Quick start</a>'),
            ("Runix Sandbox", "Fast-boot isolated execution environments with CPU/RAM/egress caps for coding, science and agent tools", '<a href="/fs#infra-suite">Infrastructure suite</a>'),
            ("Runix Multi-FS", "Unified namespace, cross-bucket/cross-cloud mount federation and cache policy governance", '<a href="/fs#infra-suite">Infrastructure suite</a>'),
            ("Cache tiers", "Memory, SSD and HDD, written to the fastest available tier first", "This page"),
            ("Metadata", "Masters replicated with Raft", "This page"),
            ("Mount modes", "Cache mode: bucket as source of truth. File-system mode: local commit with background sync", '<a href="/docs/fs">Quick start</a>'),
            ("Source", "Public Runix FS fork of Curvine under Apache 2.0", '<a href="https://github.com/Runix-lab/runix-fs" rel="noopener">Source and development</a>'),
            ("Deployment", "Sized and deployed with you in AWS, GCP or Azure; supported under US or HK contract", "This page"),
            ("Published results", "The Curvine project's own figures, labelled as such; not a Runix service level", '<a href="/fs#published-results">Published results</a>'),
            ("Pricing", "Quoted per deployment during early access", '<a href="/plans">Pricing</a>'),
        ],
        "with": [
            ("Above &middot; 02 Data", "Runix Data and Runix Pipeline", "AI Data Lake datasets, patents and protein corpora are read and written through Runix FS.", "/data", "Explore Runix Data"),
            ("Above &middot; 04 Gateway", "Runix Router", "Router aggregates Layer 01 Runix Sandbox execution alongside model and agent traffic.", "/router", "Explore Runix Router"),
            ("Below &middot; 00 Compute &amp; energy", "Your own cloud", "GPUs, object storage and Kubernetes in your account. The infra layer runs on them and replaces none.", "/#platform", "See the stack"),
        ],
        "labels": {"Layer 01 infrastructure": "Suite", "Object-storage economics": "Capabilities", "Where it sits": "How it works", "Your code does not change": "Integration", "workloads that stall": "Workloads", "project has measured": "Results", "Open source": "Open source", "early access works": "How to start"},
    },
    # 2026-11-27. Facts from github.com/cuihuan/llm-gateway-bench: methodology.md,
    # the probe workflow (every six hours), web/data.json (eleven endpoints).
    "bench": {
        "glance": [
            ("Measures", "Trust and integrity, price against list, 30-day stability, speed, cache"),
            ("Endpoints", "Eleven registered, three of them official baselines; one measured live so far, a related party"),
            ("Cadence", "Scheduled every six hours, about two runs a day delivered; each run committed"),
            ("Window", "Rolling 30 days, with the 7-day figure beside it"),
            ("Self-test", "One command with your own key; the key stays on your machine"),
            ("Agent runs", "Terminal-Bench on a fixed pair of test routers, run by our team"),
            ("Licence", "MIT, with every raw result public"),
            ("Status", "Available, open source"),
        ],
        "specs": [
            ("Dimensions", "Trust and integrity, price, stability, speed, cache; catalogue coverage alongside", f'<a href="{BENCH_REPO}/blob/main/docs/methodology.md" rel="noopener">Methodology</a>'),
            ("Ratings", "Channel origin: verified, claimed but unverified, or unverified; nothing without an evidence link is verified", f'<a href="{BENCH_REPO}/blob/main/docs/methodology.md" rel="noopener">Methodology</a>'),
            ("Probe", "Public script and prompts; a random request id defeats caching; concurrency at most four", f'<a href="{BENCH_REPO}" rel="noopener">Repository</a>'),
            ("Cadence", "Scheduled every six hours, about two runs a day delivered; raw results committed", f'<a href="{BENCH_REPO}" rel="noopener">Repository</a>'),
            ("Speed", "Time to first token p50, p95 only with five or more samples; throughput as decode speed after the first token", '<a href="/docs/bench">Self-test guide</a>'),
            ("Stability", "Success rate over 30 days; probe-caused 401, 403 and other 4xx excluded, 429 counted", "This page"),
            ("Agent runs", "Terminal-Bench tasks through Harbor on a fixed pair of test routers; Claude Code for Claude models, Codex for others; A/A and A/B statistics", "This page"),
            ("Related parties", "Marked on their row and rated by the same rules", "This page"),
            ("Licence", "MIT", f'<a href="{BENCH_REPO}" rel="noopener">Repository</a>'),
            ("Pricing", "Free; managed probing and report hosting on request", f'<a href="https://benchmark.runixcloud.io/pricing.html" rel="noopener">Bench pricing</a>'),
        ],
        "with": [
            ("Above &middot; 05 Agents", "Runix Code and Runix Comic", "Agent runs on Terminal-Bench show what a router changes for an agent working the same tasks.", "/agents", "Explore the agents"),
            ("Beside &middot; 04 Gateway", "Runix Router", "The gateway the benchmark does not grade. Router is set up by our team and sends every model call through one endpoint.", "/router", "Explore Runix Router"),
            ("Below &middot; 03 Models", "Runix Models", "A tuned model is judged against the model you call today, by the same rule: measured, not claimed.", "/models", "Explore Runix Models"),
        ],
        "labels": {"in the order they matter": "Capabilities", "how it measures": "How it works", "publishes a gateway benchmark": "Why open", "How to start": "How to start"},
    },
    "code": {
        "sub": "An AI coding agent being built for teams: grounded in your repository, agentic where that saves time, gated by human review where it must be, with the controls an organisation needs to roll it out safely.",
        "note": 'Team plans are set out on <a href="/code-plans">the Code plans page</a>.',
        "glance": [
            ("What", "An AI coding agent for teams"),
            ("Grounding", "Your repository: modules, idioms, the versions you run"),
            ("Changes", "Every change lands as a reviewable diff"),
            ("Team controls", "Seats, per-key limits, usage attribution by developer"),
            ("Runs as", "An independent agent for its domain, with its own harness"),
            ("Plans", "Four team plans, on the Code plans page"),
            ("Status", "Waitlist open, cohort onboarding"),
        ],
        "specs": [
            ("Assistance", "Codebase-aware completion and chat, in the editor and on the command line", '<a href="/docs/code">Rollout guide</a>'),
            ("Tasks", "Multi-file implement, refactor and test from one instruction", "This page"),
            ("Review gates", "Every change lands as a reviewable diff, never a silent write", "This page"),
            ("Team controls", "Seats, per-key limits, usage attribution by developer", '<a href="/docs/code">Rollout guide</a>'),
            ("Runs as", "An independent agent for its domain, with its own harness; Runix Router is optional in front of its model calls", '<a href="/router">Runix Router</a>'),
            ("Plans", "Four team plans", '<a href="/code-plans">Code plans</a>'),
            ("Availability", "Waitlist open; cohorts invited in order", '<a href="/docs/code">Rollout guide</a>'),
        ],
        "with": [
            ("Below &middot; 04 Gateway", "Runix Router", "Optional in front of an agent's model calls: one endpoint for every model, with keys and quotas beneath it. The agent runs independently of it.", "/router", "Explore Runix Router"),
            ("Same layer &middot; 05 Agents", "Runix Comic", "The other agent on the stack: an independent studio agent for comic dramas.", "/comic", "Explore Runix Comic"),
            ("The whole stack", "Five layers, eight products", "How the agents sit on the gateway, models, data and storage beneath them.", "/#platform", "See the stack"),
        ],
        "start": [
            ("Join the waitlist", "Tell us the team size and the repositories. Cohorts are invited in order."),
            ("Set up seats and policies", "Seats, per-key limits and review gates configured with you, following the rollout guide."),
            ("Roll out under review", "Every change lands as a reviewable diff, so the team keeps its review habits from day one."),
        ],
        "labels": {"Assistance, agency": "Capabilities", "Who it is for": "Fit"},
    },
    "comic": {
        "sub": "An AI studio for comic dramas that is being built around the whole job: writing and boarding the story, producing the episode, and getting it published and seen. Not just generating pictures.",
        "note": 'Built stage by stage with waitlist cohorts; the <a href="/docs/comic">workflow guide</a> says what you bring and what the studio generates.',
        "glance": [
            ("What", "An AI studio for comic dramas"),
            ("Stages", "Pre-production, production, publishing"),
            ("Pre-production", "Scripts, episode plans, consistent characters, storyboards"),
            ("Production", "Styled panels, motion and camera, voice, music, subtitles"),
            ("Publishing", "Vertical cuts and full episodes, for the platforms you name"),
            ("Runs as", "An independent agent for its domain, with its own harness"),
            ("Status", "Waitlist open, cohort onboarding"),
        ],
        "specs": [
            ("Pre-production", "Script and episode planning, character sheets that hold across scenes, storyboards from the script", '<a href="/docs/comic">Workflow guide</a>'),
            ("Production", "Styled panels that keep one look, motion and camera, AI voice-over, music, multi-language subtitles", "This page"),
            ("Publishing", "Vertical short-video cuts and full episodes from one project", "This page"),
            ("Runs as", "An independent agent for its domain, with its own harness; Runix Router is optional in front of its model calls", '<a href="/router">Runix Router</a>'),
            ("Availability", "Waitlist open; cohorts invited in order", '<a href="/docs/comic">Workflow guide</a>'),
        ],
        "with": [
            ("Below &middot; 04 Gateway", "Runix Router", "Optional in front of an agent's model calls: one endpoint for every model, with keys and quotas beneath it. The agent runs independently of it.", "/router", "Explore Runix Router"),
            ("Same layer &middot; 05 Agents", "Runix Code", "The other agent on the stack: an independent coding agent, reviewable in your repository.", "/code", "Explore Runix Code"),
            ("The whole stack", "Five layers, eight products", "How the agents sit on the gateway, models, data and storage beneath them.", "/#platform", "See the stack"),
        ],
        "start": [
            ("Join the waitlist", "Tell us what you make and where it is published."),
            ("Bring a script", "Cohorts start from a real script; the workflow guide says what you bring and what the studio generates."),
            ("Produce and publish", "Episodes are built stage by stage and exported for the platforms you name."),
        ],
        "labels": {"whole production line": "Capabilities", "Who it is for": "Fit"},
    },
}


def block(name, body):
    return f"<!--pt:{name}-->\n{body}\n<!--/pt:{name}-->"


def strip_blocks(doc):
    return re.sub(r"[ \t]*<!--pt:([a-z-]+)-->.*?<!--/pt:\1-->\n?", "", doc, flags=re.S)


def div_end(text, start):
    depth = 0
    for m in re.finditer(r"<div\b|</div>", text[start:]):
        depth += 1 if m.group(0) != "</div>" else -1
        if depth == 0:
            return start + m.end()
    raise ValueError("unbalanced div")


def glance_html(rows):
    dl = "\n".join(f'        <div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows)
    return block("glance", f'''      <div class="glance">
        <p class="glance-title">At a glance</p>
        <dl>
{dl}
        </dl>
      </div>''')


def hero_from_page_hero(doc, key, c):
    """Turn the centred page hero into the split hero of the template."""
    i = doc.find('<div class="page-hero center">')
    if i < 0:
        return doc, False
    j = div_end(doc, i)
    hero = doc[i:j]
    eyebrow = re.search(r'<div class="prod-eyebrow">.*?</span></div>', hero, re.S).group(0)
    h1 = re.search(r"<h1>.*?</h1>", hero, re.S).group(0)
    primary = re.search(r'(<!--email_off-->)?<a class="btn btn-primary"[^>]*>[^<]*</a>(<!--/email_off-->)?', hero).group(0)
    docs = re.search(r'<a class="btn btn-ghost" href="/docs/[^"]*">[^<]*</a>', hero).group(0)
    new = f'''<section class="split-hero" id="overview">
  <div class="container">
    <div>
      {eyebrow}
      {h1}
      <p class="sub">{c["sub"]}</p>
      <div class="actions">
        {primary}
        {docs}
      </div>
      <p class="hero-note">{c["note"]}</p>
    </div>
    <div>
{glance_html(c["glance"])}
    </div>
  </div>
</section>'''
    return doc[:i] + new + doc[j:], True


def hero_from_split(doc, key, c):
    """Replace the split hero's right column with the panel; return the old one."""
    i = doc.find('<section class="split-hero"')
    if i < 0:
        raise ValueError(f"{key}: no hero")
    if 'id="overview"' not in doc[i:i + 60]:
        doc = doc[:i] + '<section class="split-hero" id="overview">' + doc[doc.index(">", i) + 1:]
    end = doc.index("</section>", i)
    cont = doc.index('<div class="container">', i)
    # the two columns are the container's direct children
    first = doc.index("\n    <div>", cont)
    first_end = div_end(doc, first + 1)
    second = doc.index("\n    <div>", first_end)
    second_end = div_end(doc, second + 1)
    old = doc[second + 1:second_end]
    inner = old[old.index(">") + 1:old.rindex("</div>")]
    term = re.search(r'<div class="term">.*?</pre>\n\s*</div>', inner, re.S)
    term = term.group(0) if term else None
    new = f'    <div>\n{glance_html(c["glance"])}\n    </div>'
    doc = doc[:second + 1] + new + doc[second_end:]
    return doc, term


def example_html(term, title, caption, num):
    return block("example", f'''<section class="section example-band" id="example">
  <div class="container">
    <div class="example-grid">
      {term}
      <div class="example-note">
        <p class="example-title">{title}</p>
        <p>{caption}</p>
      </div>
    </div>
  </div>
</section>''')


def specs_html(rows, name):
    trs = "\n".join(f"          <tr><th scope=\"row\">{k}</th><td>{v}</td><td>{w}</td></tr>" for k, v, w in rows)
    return block("specs", f'''<section class="section alt" id="specs">
  <div class="container">
    <div class="section-head center">
      <h2>The details a review asks for</h2>
      <p>One table, the same shape on every product page, kept current with the pages it points to.</p>
    </div>
    <div class="dsheet plain specs" tabindex="0" role="region" aria-label="{name} specifications">
      <table aria-label="{name} specifications">
        <thead><tr><th scope="col">Item</th><th scope="col">Value</th><th scope="col">Where it is documented</th></tr></thead>
        <tbody>
{trs}
        </tbody>
      </table>
    </div>
  </div>
</section>''')


def with_html(rows, name):
    cards = "\n".join(f'''      <a class="card card-clickable" href="{href}" aria-label="{cta}">
        <p class="card-layer">{layer}</p>
        <h3>{title}</h3>
        <p>{text}</p>
        <span class="read-more">{cta}&nbsp;&rarr;</span>
      </a>''' for layer, title, text, href, cta in rows)
    return block("with", f'''<section class="section" id="works-with">
  <div class="container">
    <div class="section-head center">
      <h2>The layers on either side</h2>
      <p>{name} hands off to its neighbours in the stack and works on its own. The same block sits on every product page, with the neighbours changed.</p>
    </div>
    <div class="grid cols-3 works">
{cards}
    </div>
  </div>
</section>''')


def start_html(steps, name):
    items = "\n".join(f'''      <div class="pstep">
        <h3><span class="pstep-n">{i:02d}</span>{t}</h3>
        <p>{p}</p>
      </div>''' for i, (t, p) in enumerate(steps, 1))
    return block("start", f'''<section class="section alt" id="start">
  <div class="container">
    <div class="section-head center">
      <h2>How to start</h2>
      <p>Three steps, each with a person on the other end: {name} is not self-serve.</p>
    </div>
    <div class="prun">
{items}
    </div>
  </div>
</section>''')


def bar_html(key, c, doc, primary):
    _, href, name, _line, layer, status, _tag = STACK[key]
    num, lname = LAYER_OF[layer]
    # The first content section is what the bar calls Capabilities, under
    # the label its own head carries (on /data it is "Domains").
    first = re.search(r'<section class="section[^"]*" id="([^"]+)">\s*<div class="container">\s*<div class="section-head[^"]*">\s*<h2>([^<]*)</h2>', doc[doc.index("</section>", doc.index('<section class="split-hero"')):])
    label = "Capabilities"
    if first:
        text = first.group(2)
        for needle, lab in c.get("labels", {}).items():
            if needle.lower() in text.lower():
                label = lab
    links = [("#" + (first.group(1) if first else "capabilities"), label)]
    if 'id="how"' in doc:
        links.append(("#how", "How it works"))
    # a product with a page of its own beyond this one (Router's model
    # catalogue) links it from the bar, right after the specifications
    links += [("#specs", "Specs")] + list(c.get("after_specs", [])) + [("#works-with", "Works with")]
    links.append(("#early-access", "How to start") if 'id="early-access"' in doc else ("#start", "How to start"))
    links.append(("#faq", "Questions"))
    lis = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in links)
    live = " pbar-live" if status in ("available", "early access") else ""
    p_href, p_label = primary
    cta = f'<a class="pbar-cta" href="{p_href}">{p_label}</a>'
    if p_href.startswith("mailto:"):
        cta = f"<!--email_off-->{cta}<!--/email_off-->"
    return block("bar", f'''<nav class="pbar" aria-label="{name} on this page">
  <div class="container pbar-inner">
    <a class="pbar-name" href="#overview">{name}</a>
    <a class="pbar-layer" href="/#platform">{num:02d} &middot; {lname}</a>
    <span class="pbar-status{live}">{status.capitalize()}</span>
    <ul class="pbar-links">{lis}</ul>
    {cta}
  </div>
</nav>''')


def alternate(doc):
    """Section backgrounds alternate white / grey down the page, the closing
    band is always white with the section-end spacing, and the hero, example
    and stats bands are left alone. One rule for every product page."""
    a = doc.index('<main id="main"')
    b = doc.index("</main>")
    body = doc[a:b]
    state = {"grey": False}
    def rep(m):
        classes = m.group(1).split()
        if "section" not in classes or {"example-band", "stats-band", "split-hero"} & set(classes):
            return m.group(0)
        classes = [x for x in classes if x not in ("alt", "section-alt", "section-end")]
        tail = body[m.end():body.find("</section>", m.end())]
        if '<div class="cta-band">' in tail:
            classes.append("section-end")
        else:
            if state["grey"]:
                classes.insert(1, "alt")
            state["grey"] = not state["grey"]
        return '<section class="' + " ".join(classes) + '"' + m.group(2) + ">"
    body = re.sub(r'<section class="([^"]*)"([^>]*)>', rep, body)
    return doc[:a] + body + doc[b:]


def number_sections(doc, c):
    """A numbered label on every section head, in page order; 01 is the hero."""
    doc = re.sub(r'[ \t]*<p class="sec-no">[^<]*</p>\n', "", doc)
    main_a = doc.index('<main id="main"')
    main_b = doc.index("</main>")
    body = doc[main_a:main_b]
    n = 1
    out, pos = [], 0
    for m in re.finditer(r'<section class="([^"]*)"[^>]*>', body):
        sec_end = body.find("</section>", m.end())
        sec = body[m.start():sec_end]
        if "example-band" in m.group(1):
            n += 1
            sec = sec.replace('<p class="example-title">',
                              f'<p class="sec-no">{n:02d} &middot; Example</p>\n        <p class="example-title">', 1)
        elif '<div class="section-head' in sec:
            n += 1
            h2 = re.search(r"<h2[^>]*>(.*?)</h2>", sec, re.S)
            text = re.sub(r"<[^>]+>", "", h2.group(1)) if h2 else ""
            label = None
            for needle, lab in c.get("labels", {}).items():
                if needle.lower() in text.lower():
                    label = lab
            if label is None:
                if "details a review" in text:
                    label = "Specifications"
                elif "either side" in text:
                    label = "Works with"
                elif text.startswith("How to start") or "early access works" in text:
                    label = "How to start"
                elif "Common questions" in text:
                    label = "Questions"
                elif "cta-band" in sec:
                    label = "Close"
                else:
                    label = "Capabilities" if n == 2 else text.split(",")[0][:24]
            head = re.search(r'<div class="section-head[^"]*"[^>]*>\n?', sec)
            ins = head.end()
            sec = sec[:ins] + f'      <p class="sec-no">{n:02d} &middot; {label}</p>\n' + sec[ins:]
        out.append(body[pos:m.start()])
        out.append(sec)
        pos = sec_end  # the ORIGINAL end: sec has grown by the label
    out.append(body[pos:])
    return doc[:main_a] + "".join(out) + doc[main_b:]


def main():
    changed = 0
    for key, c in PRODUCTS.items():
        page, href, name, *_ = STACK[key]
        p = pathlib.Path(page)
        doc = p.read_text(encoding="utf-8")
        orig = doc
        # A rerun: the code sample now lives in the example band, which is
        # about to be stripped, so it is recovered from there first.
        prev = re.search(r"<!--pt:example-->(.*?)<!--/pt:example-->", doc, re.S)
        prev_term = re.search(r'<div class="term">.*?</pre>\n\s*</div>', prev.group(1), re.S) if prev else None
        prev_term = prev_term.group(0) if prev_term else None
        doc = strip_blocks(doc)
        doc = re.sub(r'[ \t]*<p class="sec-no">[^<]*</p>\n', "", doc)
        # hero
        term = None
        if '<div class="page-hero center">' in doc:
            doc, _ = hero_from_page_hero(doc, key, c)
        else:
            doc, term = hero_from_split(doc, key, c)
        if "example" in c:
            t, title, caption = c["example"]
            term = t or term or prev_term
            if term:
                # after the strip that follows the hero, else right after the hero
                hero_end = doc.index("</section>", doc.index('<section class="split-hero"')) + len("</section>")
                strip = re.search(r'<div class="oss-strip".*?\n</div>\n', doc[hero_end:], re.S)
                ins = hero_end + strip.end() if strip and strip.start() < 10 else hero_end
                doc = doc[:ins] + "\n\n" + example_html(term, title, caption, 0) + doc[ins:]
        # section ids
        m = re.search(r'<section class="section[^"]*"(?![^>]*\bid=)>(?=\s*<div class="container">\s*<div class="section-head[^"]*">\s*<h2>Common questions</h2>)', doc)
        if m:
            doc = doc[:m.start()] + m.group(0)[:-1] + ' id="faq">' + doc[m.end():]
        for needle, sid in (("Where it sits", "how"), ("bad hour", "how"), ("Domain judgement", "how")):
            h = re.search(r'<section class="section[^"]*"(?![^>]*\bid=)>(?=\s*<div class="container">\s*<div class="section-head[^"]*">\s*<h2>[^<]*' + re.escape(needle) + ')', doc)
            if h:
                doc = doc[:h.start()] + h.group(0)[:-1] + f' id="{sid}">' + doc[h.end():]
        # first content section after hero: capabilities, unless it already
        # carries an id of its own (the domains section on /data), in which
        # case the bar links to that
        doc = doc.replace(' id="capabilities"', "")
        hero_end = doc.index("</section>", doc.index('<section class="split-hero"')) + len("</section>")
        first = re.search(r'<section class="section(?: alt)?"([^>]*)>', doc[hero_end:])
        if first and 'id="' not in first.group(1):
            a = hero_end + first.start()
            doc = doc[:a] + '<section class="section' + (' alt' if ' alt' in first.group(0) else '') + '" id="capabilities">' + doc[hero_end + first.end():]
        # generated sections before the start section or the FAQ
        anchor = re.search(r'<section class="section[^"]*" id="early-access">', doc) or \
            re.search(r'<section class="section[^"]*" id="faq">', doc)
        gen = specs_html(c["specs"], name) + "\n\n" + with_html(c["with"], name)
        if "start" in c and 'id="early-access"' not in doc:
            gen += "\n\n" + start_html(c["start"], name)
        doc = doc[:anchor.start()] + gen + "\n\n" + doc[anchor.start():]
        # product bar, right after <main>
        primary = re.search(r'<a class="btn btn-primary" href="([^"]*)">([^<]*)</a>', doc)
        bar = bar_html(key, c, doc, (primary.group(1), primary.group(2)))
        doc = doc.replace('<main id="main">', '<main id="main" class="has-pbar">\n' + bar, 1) if 'class="has-pbar"' not in doc \
            else doc.replace('<main id="main" class="has-pbar">', '<main id="main" class="has-pbar">\n' + bar, 1)
        doc = alternate(doc)
        doc = number_sections(doc, c)
        # The blocks are inserted with blank lines around them; without this
        # a rerun grows the file by a blank line per block and never settles.
        doc = re.sub(r"\n{3,}", "\n\n", doc)
        if doc != orig:
            p.write_text(doc, encoding="utf-8")
            changed += 1
    print(f"product template: {changed} of {len(PRODUCTS)} page(s) changed")


if __name__ == "__main__":
    main()
