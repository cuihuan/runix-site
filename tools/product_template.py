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
        "sub": "One enterprise LLM gateway with an OpenAI-compatible API across frontier cloud, self-hosted and edge models — with central key custody, per-key budgets, per-account failover and itemised USD billing.",
        "note": 'Evaluation credits on request; no card, nothing to install. Billing is usage-based in USD, <a href="/plans">quoted per workload</a>.',
        "glance": [
            ("Interface", "OpenAI-compatible API (<code>router.runixcloud.io/v1</code>)"),
            ("Models", 'Frontier cloud and self-hosted models; <a href="/router-models">public list pricing</a>'),
            ("Key controls", "Per-key quota, expiry, allowed models and IP allowlist"),
            ("Data terms", "Content never used for training; fail-closed PII hooks"),
            ("Contracting", "Runix AI Inc (US) or Runix Cloud Limited (Hong Kong)"),
            ("Status", "Available; accounts opened within one business day"),
        ],
        "example": (CURL, "one request, any model",
                    'An OpenAI-compatible request. Name any model by its vendor id, and call <code>GET /v1/models</code> to list every model enabled for your key.'),
        "specs": [
            ("API surface", 'Chat Completions, Responses and Models over SSE streaming at <a href="https://router.runixcloud.io/" rel="noopener"><code>router.runixcloud.io/v1</code></a>', '<a href="/docs/router">Router quickstart</a>'),
            ("Models and prices", "Public vendor list prices published per model; contract volume rates quoted in writing", '<a href="/router-models">Models catalogue</a>'),
            ("Key controls", "Per-key spend quota, expiry, allowed models and IP allowlist, updated without a redeploy", '<a href="/access">Access</a>'),
            ("Failover and errors", "OpenAI-style error envelope with a request id on every response; provider failover configured per account", '<a href="/reliability">Reliability</a>'),
            ("Data handling", "Prompts processed to serve the request and never used for training; operational metadata kept for billing and support", '<a href="/privacy">Privacy Policy</a> and <a href="/security">Security</a>'),
            ("Transport", "TLS 1.3 and 1.2 enforced; TLS 1.0 and 1.1 refused", '<a href="/security">Security</a>'),
            ("Billing", "Usage-based in USD by token or request; prepaid balance or invoice", '<a href="/plans">Pricing</a>'),
            ("Verification", "Open-source MIT benchmark probing model fidelity, list-price accuracy, 30-day uptime and cache", '<a href="/bench">Runix Bench</a>'),
            ("Contracting", "Runix AI Inc (Wyoming, US, 2026-002036618) or Runix Cloud Limited (Hong Kong, BRN 81929192); MSA and DPA on request", '<a href="/resources">Resources</a>'),
        ],
        "with": [
            ("Above &middot; 05 Agents", "Layer 05 Domain Agents", "Six peer domain agents (Code, Science, Robotics, Industry, Finance and Legal) plus Runix Comic can route model and sandbox traffic through Router.", "/agents", "Explore domain agents"),
            ("Below &middot; 03 Models", "Runix Models", "Dedicated VPC-hosted open weights and fine-tuned domain models answer behind the same endpoint alongside cloud APIs.", "/models", "Explore Runix Models"),
            ("The whole stack", "Five layers, eight products", "See how Router connects storage, domain data, models and agents on one AI operating system.", "/#platform", "See the stack"),
        ],
        "after_specs": [("/router-models", "Models")],
        "start": [
            ("Tell us what you are building", "Share the models you call, expected volume and contract needs. We reply within one business day."),
            ("Evaluate before you pay", "Evaluation credits are issued on request with full functionality and no card. Integration is a base-URL swap."),
            ("Move to production in writing", "Rates and service levels agreed before commitment; MSA and DPA available via US or Hong Kong entities."),
        ],
        "labels": {"Unified gateway": "Gateways", "three things that block": "Capabilities", "one request": "How it works", "Runix LLM gateway": "Identity"},
    },
    "models": {
        "glance": [
            ("Four tiers", "Foundation, Open-Weight VPC, Domain Fine-Tuned and Edge (1B&ndash;14B)"),
            ("Open weights", "DeepSeek, Qwen, Llama, Mistral and Gemma; licence verified first"),
            ("Tuning", "SFT, LoRA, QLoRA, distillation and DPO evaluated against your baseline"),
            ("Serving", "Single-tenant VPC or edge runtime behind an OpenAI-compatible API"),
            ("Data use", "Your data trains only your commissioned model, never shared models"),
            ("Status", "Foundation open via Router; Open-Weight and Domain early access; Edge whitelist"),
        ],
        "example": (None, "one interface across all four tiers", "Switch a route from a frontier cloud model to a dedicated VPC open-weight or domain-tuned endpoint by changing only the model id — client code stays unchanged."),
        "specs": [
            ("Four model tiers", "Foundation (cloud via Router), Open-Weight (single-tenant VPC), Domain (fine-tuned) and Edge (1B&ndash;14B quantised)", '<a href="/models#tier-matrix">4-tier matrix</a>'),
            ("Base families", "DeepSeek, Qwen, Llama, Mistral and Gemma; licence compatibility checked before training", '<a href="/docs/models">Engagement guide</a>'),
            ("Tuning methods", "Supervised fine-tuning, LoRA, QLoRA, distillation and preference tuning (DPO)", '<a href="/docs/models">Engagement guide</a>'),
            ("Evaluation gate", "Source-split held-out sets comparing the tuned model against your live production baseline", "This page"),
            ("Serving and API", "Dedicated single-tenant OpenAI-compatible endpoint behind Runix Router or called directly", '<a href="/router">Runix Router</a>'),
            ("Data and weights", "Customer data trains only your commissioned model; weight ownership and access set in writing before training", '<a href="/terms">Terms of Service, section 5</a>'),
            ("Pricing", "Foundation tier billed at vendor list price; VPC, domain and edge quoted per engagement before training", '<a href="/plans">Pricing</a>'),
            ("Contracting", "Runix AI Inc (US) or Runix Cloud Limited (Hong Kong); MSA and DPA on request", '<a href="/resources">Resources</a>'),
        ],
        "with": [
            ("Above &middot; 04 Gateway", "Runix Router", "Route cloud, self-hosted VPC and edge models behind one unified OpenAI-compatible gateway.", "/router", "Explore Runix Router"),
            ("Below &middot; 02 Data", "Runix Data", "Provenance-tracked domain datasets and versioned S3 data lakes feeding training and evaluation.", "/data", "Explore Runix Data"),
            ("The whole stack", "Five layers, eight products", "See how Layer 03 Models connects Data below to the Gateway above.", "/#platform", "See the stack"),
        ],
        "labels": {"Four model categories": "Tiers", "Compare all four": "Matrix", "From base model": "Capabilities", "Where it sits": "How it works", "Selection criteria": "Criteria", "When a tuned model": "Fit", "When a dedicated model": "When dedicated fits", "Runix Models:": "Governance", "early access works": "How to start"},
    },
    "data": {
        "glance": [
            ("Domains", "Code, Science (patents and proteins), Robotics, Cyber, Finance and Legal"),
            ("Data Lake", "Versioned Parquet and JSONL in your S3 or GCS mounted via Runix FS"),
            ("Security", "Fail-closed PII masking, secret scrubbing and SPDX licence checks"),
            ("Evaluation", "Source-level train/eval splits with a quantitative quality report"),
            ("Pricing", "Per project or by volume, quoted before work starts"),
            ("Status", "Early access, scoped per engagement"),
        ],
        "example": (None, "example record", "Every accepted record carries its source, licence, deduplication decision and checks passed; dropped records carry reasons counted in the quality report."),
        "specs": [
            ("Six domains", "Code, Science (patents and proteins), Robotics, Cybersecurity, Finance and Legal", '<a href="/data#domains">The domains</a>'),
            ("AI Data Lake", "Versioned multimodal Parquet and JSONL shards stored in your S3 or GCS via Runix FS", '<a href="/docs/data">Engagement guide</a>'),
            ("Data security", "Fail-closed PII masking, credential scrubbing and normalised vulnerability corpora rules", '<a href="/cybersecurity-data">Cybersecurity data</a>'),
            ("Code verification", "Container-executed fail-to-pass and pass-to-pass tests with zero regression", '<a href="/code-data">Code data</a>'),
            ("Quality report", "Coverage, exact/near/semantic dedupe counts, extraction confidence and drop reasons per delivery", '<a href="/docs/data">Engagement guide</a>'),
            ("Evaluation split", "Split from training data by source so near-duplicates never leak across splits", "This page"),
            ("Pricing", "Per project or by volume, quoted in writing before work starts", '<a href="/plans">Pricing</a>'),
            ("Contracting", "Runix AI Inc (Wyoming, US, 2026-002036618) or Runix Cloud Limited (Hong Kong, BRN 81929192); MSA and DPA on request", '<a href="/resources">Resources</a>'),
        ],
        "with": [
            ("Above &middot; 03 Models", "Runix Models", "Audited training and evaluation lakes feed self-hosted and domain-tuned models.", "/models", "Explore Runix Models"),
            ("Same layer &middot; 02 Data", "Runix Pipeline", "Six auditable ingestion, deduplication, extraction and masking stages behind Runix Data.", "/pipeline", "Explore Runix Pipeline"),
            ("Below &middot; 01 Infrastructure", "Runix FS", "Cached POSIX file system mounting your S3 and GCS data lakes directly to GPUs.", "/fs", "Explore Runix FS"),
        ],
        "labels": {"Data lake": "Platform", "Six domains": "Domains", "Domain judgement": "How it works", "every delivery": "Deliverables", "early access works": "How to start"},
    },
    "pipeline": {
        "sub": "The six-stage data factory behind Runix Data: auditable ingestion, deduplication, schema extraction, fail-closed masking and quality reporting.",
        "note": 'Want curated datasets delivered for you? Start with <a href="/data">Runix Data</a>, the engagement service built on this pipeline.',
        "glance": [
            ("Stages", "Ingest, clean and dedupe, extract, mask, report, deliver"),
            ("Deduplication", "Exact, near and semantic deduplication with audit counts"),
            ("Extraction", "Schema-validated extraction where malformed records fail loudly"),
            ("Masking", "Fail-closed PII and credential masking before any model sees data"),
            ("Delivery", "Parquet/JSONL files, databases or feeds; batch or continuous"),
            ("Status", "In development, with design partners"),
        ],
        "specs": [
            ("Six stages", "Ingest, clean and dedupe, extract, mask, report and deliver — each leaving inspectable artefacts", '<a href="/docs/pipeline">Engagement guide</a>'),
            ("Deduplication", "Exact, near and semantic deduplication with published per-run counts", "This page"),
            ("Schema validation", "LLM-assisted extraction into your schema, validated on output so bad records fail loudly", "This page"),
            ("Fail-closed masking", "Personal data and secrets masked before training; uncertain detections hold back rather than leak", "This page"),
            ("Quality report", "Coverage, dedupe rates, extraction confidence and drop reasons shipped with every delivery", '<a href="/docs/pipeline">Engagement guide</a>'),
            ("Pricing", "Per project or by volume, quoted in writing before work starts", '<a href="/plans">Pricing</a>'),
            ("Contracting", "Runix AI Inc (Wyoming, US, 2026-002036618) or Runix Cloud Limited (Hong Kong, BRN 81929192); MSA and DPA on request", '<a href="/resources">Resources</a>'),
        ],
        "with": [
            ("Above &middot; 03 Models", "Runix Models", "Model-ready datasets flow straight into fine-tuning and baseline evaluation.", "/models", "Explore Runix Models"),
            ("Same layer &middot; 02 Data", "Runix Data", "The managed service built on Runix Pipeline with rules for six vertical domains.", "/data", "Explore Runix Data"),
            ("Below &middot; 01 Infrastructure", "Runix FS", "Reads raw corpora from your existing object storage buckets without copying.", "/fs", "Explore Runix FS"),
        ],
        "start": [
            ("Send a sample and target schema", "Share a slice of real source data and the output schema you need. We reply within one business day."),
            ("Review a scoped plan", "We define stages, checks, trade-offs and a written quote before any work starts."),
            ("Receive data and quality report", "Delivered batch or continuous in your target format with full drop and dedupe accounting."),
        ],
        "labels": {"Six stages": "Capabilities", "Runix Pipeline versus": "Pipeline vs Data"},
    },
    "fs": {
        "glance": [
            ("Core suite", "Runix FS (cached POSIX), Runix Sandbox and Runix Multi-FS"),
            ("Interfaces", "FUSE, Hadoop client, Java, Python and Rust SDKs, Kubernetes CSI"),
            ("Backends", "Amazon S3, GCS, Azure Blob, MinIO and HDFS under one namespace"),
            ("Cache tiers", "Distributed memory, SSD and HDD tiers with Raft metadata"),
            ("Built on", "Curvine (Apache 2.0, CNCF Sandbox), deployed in your cloud"),
            ("Status", "Early access, sized and deployed per customer"),
        ],
        "example": (None, "mount an existing bucket", "Three commands attach an existing S3 bucket, expose it as a local POSIX path and serve training jobs with zero changes to I/O code."),
        "specs": [
            ("Runix FS", "POSIX FUSE, Hadoop client, Java/Python/Rust SDKs and Kubernetes CSI over S3-compatible object storage", '<a href="/docs/fs">Quick start</a>'),
            ("Cache and metadata", "Distributed memory, SSD and HDD cache tiers on workers; Raft-replicated metadata masters", "This page"),
            ("Mount modes", "Cache mode (bucket as truth, write-through) or file-system mode (local commit with async sync)", '<a href="/docs/fs">Quick start</a>'),
            ("Runix Sandbox", "Fast-boot isolated execution containers with CPU, memory and egress caps for agent and code runs", '<a href="/fs#infra-suite">Infrastructure suite</a>'),
            ("Runix Multi-FS", "Unified namespace federating S3, GCS, Azure Blob, MinIO and HDFS with per-mount cache policies", '<a href="/fs#infra-suite">Infrastructure suite</a>'),
            ("Open source", "Public Runix FS fork of Apache 2.0 Curvine; published Curvine results labelled clearly as upstream measurements", '<a href="https://github.com/Runix-lab/runix-fs" rel="noopener">Source repository</a>'),
            ("Deployment and pricing", "Deployed in your AWS, GCP or Azure account; quoted per deployment under US or Hong Kong contract", '<a href="/plans">Pricing</a>'),
        ],
        "with": [
            ("Above &middot; 02 Data", "Runix Data and Runix Pipeline", "Domain data lakes, patents and protein corpora mount directly over Runix FS.", "/data", "Explore Runix Data"),
            ("Above &middot; 04 Gateway", "Runix Router", "Router governs Layer 01 Runix Sandbox execution alongside model and agent traffic.", "/router", "Explore Runix Router"),
            ("Below &middot; 00 Compute", "Your own cloud", "GPUs, object storage and Kubernetes stay in your account; Runix FS replaces none of them.", "/#platform", "See the stack"),
        ],
        "labels": {"Layer 01 infrastructure": "Suite", "Layer 01 storage": "Storage suite", "Object-storage economics": "Capabilities", "Where it sits": "How it works", "Your code does not change": "Integration", "workloads that stall": "Workloads", "project has measured": "Results", "Open source": "Open source", "early access works": "How to start"},
    },
    "bench": {
        "glance": [
            ("Measures", "Model fidelity, price against list, 30-day stability, speed and cache"),
            ("Scope", "Open registry covering official baselines and third-party gateways"),
            ("Self-test", "One command with your own API key; keys never leave your machine"),
            ("Cadence", "Scheduled probes on rolling 7-day and 30-day windows, raw data committed"),
            ("Licence", "MIT open source; every prompt, probe and raw result public"),
            ("Status", "Available, free and open source"),
        ],
        "specs": [
            ("Five dimensions", "Trust and integrity, price against list, 30-day stability, speed (TTFT and decode) and cache", f'<a href="{BENCH_REPO}/blob/main/docs/methodology.md" rel="noopener">Methodology</a>'),
            ("Origin ratings", "Verified, claimed but unverified, or unverified — nothing without a public evidence link is marked verified", f'<a href="{BENCH_REPO}/blob/main/docs/methodology.md" rel="noopener">Methodology</a>'),
            ("Probe protocol", "Public script and prompts with random request ids to defeat caching; max concurrency four", f'<a href="{BENCH_REPO}" rel="noopener">Repository</a>'),
            ("Speed and stability", "TTFT p50/p95 and decode throughput; 30-day success rate excludes probe-caused 4xx and counts 429", '<a href="/docs/bench">Self-test guide</a>'),
            ("Agent runs", "Terminal-Bench tasks through Harbor comparing routers on identical coding tasks with A/A and A/B stats", "This page"),
            ("Conflict disclosure", "Related-party endpoints are explicitly labelled and graded by the same public code", "This page"),
            ("Licence and pricing", "MIT open source and free to run; managed probing and private report hosting on request", f'<a href="https://benchmark.runixcloud.io/pricing.html" rel="noopener">Bench pricing</a>'),
        ],
        "with": [
            ("Above &middot; 05 Agents", "Layer 05 Domain Agents", "Terminal-Bench agent runs show how gateway latency and fidelity affect real multi-turn agent tasks.", "/agents", "Explore domain agents"),
            ("Beside &middot; 04 Gateway", "Runix Router", "Runix Router is one OpenAI-compatible endpoint across providers, testable with the same open probes.", "/router", "Explore Runix Router"),
            ("Below &middot; 03 Models", "Runix Models", "Every fine-tuned model follows the same rule: evaluated against your live baseline before rollout.", "/models", "Explore Runix Models"),
        ],
        "labels": {"in the order they matter": "Capabilities", "how it measures": "How it works", "publishes a gateway benchmark": "Why open", "How to start": "How to start"},
    },
    "code": {
        "sub": "Repository-grounded coding agent for engineering teams: multi-file implementation and test verification where every edit lands as a reviewable diff under team controls.",
        "note": 'Four team plans are published on <a href="/code-plans">the Code plans page</a>.',
        "glance": [
            ("Grounding", "Your repository: modules, idioms, dependencies and test suites"),
            ("Review gate", "Every edit lands as a reviewable diff, never a silent write"),
            ("Team controls", "Seats, per-key limits and cost attribution by developer"),
            ("Runtime", "Independent domain harness; Runix Router optional for model calls"),
            ("Plans", 'Four team plans on <a href="/code-plans">Code plans</a>'),
            ("Status", "Waitlist open, cohort onboarding"),
        ],
        "specs": [
            ("Codebase assistance", "Repository-aware completion, multi-file refactor and test execution in editor and CLI", '<a href="/docs/code">Rollout guide</a>'),
            ("Reviewable diffs", "Every change lands as an inspectable diff; existing human code-review gates stay intact", "This page"),
            ("Team controls", "Seat management, per-key spend caps and usage attribution by developer", '<a href="/docs/code">Rollout guide</a>'),
            ("Gateway independence", "Runs with its own domain harness; Runix Router is optional in front of its model calls", '<a href="/router">Runix Router</a>'),
            ("Team plans", "Four structured team tiers published in advance", '<a href="/code-plans">Code plans</a>'),
            ("Availability", "Waitlist open; engineering cohorts invited in order", '<a href="/docs/code">Rollout guide</a>'),
        ],
        "with": [
            ("Below &middot; 04 Gateway", "Runix Router", "Optional in front of model calls for central key custody, per-developer quotas and USD billing.", "/router", "Explore Runix Router"),
            ("Same layer &middot; 05 Agents", "Layer 05 Domain Agents", "Part of the six peer domain agents (Code, Science, Robotics, Industry, Finance and Legal).", "/agents", "Explore domain agents"),
            ("The whole stack", "Five layers, eight products", "See how Layer 05 agents compose Gateway, Models, Data and Infrastructure beneath them.", "/#platform", "See the stack"),
        ],
        "start": [
            ("Join the waitlist", "Share team size, repositories and workflows you want automated. Cohorts are invited in order."),
            ("Configure seats and policies", "Set per-key limits, allowed models and review gates with our team following the rollout guide."),
            ("Ship under diff review", "Roll out repository by repository with every edit landing as a standard reviewable diff."),
        ],
        "labels": {"Assistance, agency": "Capabilities", "Who it is for": "Fit"},
    },
    "comic": {
        "sub": "Studio agent for serialised comic dramas: scripts, consistent character sheets, storyboards, motion, voice, subtitles and platform cuts from one project.",
        "note": 'Built with waitlist cohorts; see the <a href="/docs/comic">workflow guide</a> for inputs and deliverables at each stage.',
        "glance": [
            ("Scope", "End-to-end comic drama production, not single-image generation"),
            ("Pre-production", "Scripts, episode plans, persistent character sheets and storyboards"),
            ("Production", "Styled panels, camera motion, voice-over, music and subtitles"),
            ("Publishing", "Vertical short-video cuts and full episodes from one project"),
            ("Runtime", "Independent studio harness; Runix Router optional for model calls"),
            ("Status", "Waitlist open, cohort onboarding"),
        ],
        "specs": [
            ("Pre-production", "Script and episode planning, cross-scene character sheets and storyboards", '<a href="/docs/comic">Workflow guide</a>'),
            ("Production", "Consistent styled panels, camera motion, AI voice-over, music and multi-language subtitles", "This page"),
            ("Publishing", "Vertical short-video cuts and full episodes exported from one project", "This page"),
            ("Gateway independence", "Runs on its own studio harness; Runix Router is optional in front of its model calls", '<a href="/router">Runix Router</a>'),
            ("Availability", "Waitlist open; studio cohorts invited in order", '<a href="/docs/comic">Workflow guide</a>'),
        ],
        "with": [
            ("Below &middot; 04 Gateway", "Runix Router", "Optional in front of model calls for central key management, quotas and itemised USD billing.", "/router", "Explore Runix Router"),
            ("Same layer &middot; 05 Agents", "Layer 05 Domain Agents", "Part of the Layer 05 domain agent suite alongside Runix Code and vertical enterprise agents.", "/agents", "Explore domain agents"),
            ("The whole stack", "Five layers, eight products", "See how Layer 05 agents sit on Gateway, Models, Data and Infrastructure.", "/#platform", "See the stack"),
        ],
        "start": [
            ("Join the waitlist", "Tell us what you produce and which platforms you publish to."),
            ("Start from a real script", "Cohorts test pre-production directly on your story and character sheets."),
            ("Produce and export", "Build episodes stage by stage and export vertical cuts and full episodes from one project."),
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
      <h2>Technical specifications</h2>
      <p>Parameters, operational boundaries and published documentation for engineering and security reviews.</p>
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
      <h2>How it fits in the stack</h2>
      <p>{name} works on its own or connects directly to neighbouring layers across the Runix AI operating system.</p>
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
      <p>Direct engineering onboarding for {name}, with a reply within one business day.</p>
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
                if "details a review" in text or "Technical specifications" in text:
                    label = "Specifications"
                elif "either side" in text or "fits in the stack" in text:
                    label = "Works with"
                elif text.startswith("How to start") or "early access works" in text:
                    label = "How to start"
                elif "Common questions" in text:
                    label = "Questions"
                elif "cta-band" in sec:
                    label = "Close"
                else:
                    short = text.split(",")[0].strip()
                    if len(short) > 24:
                        short = short[:24].rsplit(" ", 1)[0].strip() or short[:24]
                    label = "Capabilities" if n == 2 else short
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
            re.search(r'<section class="section[^"]*" id="start">', doc) or \
            re.search(r'<section class="section[^"]*" id="faq">', doc)
        gen = specs_html(c["specs"], name) + "\n\n" + with_html(c["with"], name)
        if "start" in c and 'id="early-access"' not in doc and 'id="start"' not in doc:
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
