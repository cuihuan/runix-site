#!/usr/bin/env python3
"""Maintain /glossary as a single source of truth across all 32 AI Unix terms.

Groups the 32 terms into six logical domains matching the five-layer stack plus
governance and cost controls, keeps the TOC in exact lockstep with body order,
renders accessible spaced related links (no 0px touching tap targets), adds a
progressive client-side filter (no-JS shows all 32 terms cleanly), and syncs
DefinedTermSet JSON-LD without clobbering page <head> metadata.

Idempotent. Run from the site root.
"""
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "tools"))
from make_page import SITE  # noqa: E402

URL = f"{SITE}/glossary"

# (group_id, group_title, list of (term, anchor, definition, verify, mistake, links))
GROUPS = [
    ("group-gateway", "Gateway and Routing", [
        ("LLM gateway", "llm-gateway",
         "A service that sits between your application and one or more model providers, presenting a single API while handling routing, retries, key custody, quotas and usage accounting.",
         "Point a client at it and remove a provider key from your application: if the request still works and spend shows up attributed correctly, the gateway is doing its job.",
         "Treating it as a proxy. A proxy forwards; a gateway takes responsibility for what happens when an upstream misbehaves.",
         [("/blog/what-is-an-llm-gateway", "What Is an LLM Gateway?"),
          ("/docs/router", "Runix Router docs"),
          ("/router", "Runix Router")]),
        ("LLM router", "llm-router",
         "The routing layer that decides which model or provider serves a given request by cost, health, capability or explicit policy.",
         "Send the same request twice under different routing policies and compare which upstream served it in the response metadata.",
         "Assuming routing means cheapest. Routing on health matters more the day a provider degrades.",
         [("/blog/llm-router-vs-llm-gateway", "LLM Router vs LLM Gateway"),
          ("/docs/router#model-selection", "Model selection docs")]),
        ("LLM gateway benchmark", "gateway-benchmark",
         "An independent black-box measurement of an OpenAI-compatible gateway across five dimensions: model integrity, price against vendor list, 30-day stability, TTFT and throughput, and prompt caching.",
         "Run the open-source self-test probe locally with your own key and inspect raw token counts, latency percentiles and model fingerprint diffs against the upstream endpoint.",
         "Trusting marketing latency charts or choosing the cheapest relay without checking for model substitution or fake buffered streaming.",
         [("/blog/how-to-benchmark-an-llm-gateway", "How to benchmark an LLM gateway"),
          ("/docs/bench", "Runix Bench guide"),
          ("/bench", "Runix Bench")]),
        ("Failover", "failover",
         "Re-issuing a request to a healthy alternative when the first choice errors, rate-limits or times out.",
         "Block one provider at the network level and confirm requests still complete while observing how the latency distribution shifts.",
         "Counting a retry to the same failing provider as failover. If the alternative shares the failure domain, nothing failed over.",
         [("/blog/model-failover", "Designing for Model Failover"),
          ("/docs/router#when-a-provider-fails", "Provider failover docs")]),
        ("Retry budget", "retry-budget",
         "A cap on the fraction of total traffic allowed to be retries so a widespread failure cannot turn into self-inflicted load amplification.",
         "Express it as a percentage of window traffic and alert when the retry share approaches the ceiling.",
         "Setting per-request retry counts without a global budget: three retries each sounds modest until every request triggers them at once.",
         [("/blog/llm-retry-budget", "Retry Budgets for LLM APIs")]),
        ("Circuit breaker", "circuit-breaker",
         "A switch that stops sending traffic to an upstream once its failure rate crosses a threshold, then probes cautiously before restoring it.",
         "Watch breaker state transitions in logs during a real outage; a breaker that never opens is decorative.",
         "Keying the breaker on the provider alone. Providers fail per model far more often than they fail entirely.",
         [("/blog/model-failover", "Designing for Model Failover")]),
        ("Streaming (SSE)", "streaming",
         "Delivering a response incrementally as it is generated, usually as server-sent events, so the reader sees output before the model finishes.",
         "Measure time to first token separately from total time — streaming transforms perceived latency without changing full decode time.",
         "Assuming failover still works mid-stream. Once bytes are emitted, clean recovery is a much harder problem.",
         [("/blog/streaming-llm-failover", "Streaming LLM Failover"),
          ("/docs/router#streaming", "Streaming in Router docs")]),
        ("Time to first token (TTFT)", "ttft",
         "The delay between sending a request and receiving the first token of the response.",
         "Measure at the client on streaming requests over a distribution — a single sample tells you nothing.",
         "Reporting an average. Latency distributions are skewed, so quote p50, p95 and p99.",
         [("/docs/bench#reading-the-five-dimensions", "Measuring TTFT in Runix Bench")]),
        ("Prompt caching", "prompt-caching",
         "Reusing provider-side computation for a repeated prompt prefix so shared system instructions or context are not billed at full input rate twice.",
         "Compare billed cached input tokens against total input tokens for a workload with a stable prefix.",
         "Assuming any repetition caches. Caching keys on an exact prefix, so a timestamp near the top silently defeats it.",
         [("/blog/prompt-caching-explained", "Prompt Caching Explained"),
          ("/docs/bench#reading-the-five-dimensions", "Prompt cache probes")]),
        ("Semantic cache", "semantic-cache",
         "A gateway-layer cache matching incoming requests by embedding similarity rather than exact byte-for-byte prefix equality.",
         "Replay a labelled set of real queries with known ground-truth answers and track false-hit rate alongside latency savings.",
         "Enabling semantic caching on stateful or personalised workloads without scoping keys by tenant, permissions and prompt version.",
         [("/router#gateways", "Gateway caching architecture"),
          ("/blog/prompt-caching-explained", "Prompt Caching Explained")]),
        ("Rate limit (429)", "rate-limit",
         "A provider's cap on requests or tokens per interval, signalled by an HTTP 429 response.",
         "Track the ratio of 429s to total requests per provider and per model, not just the raw count.",
         "Retrying a 429 immediately without backoff, which burns the next window's allowance before it opens.",
         [("/blog/llm-rate-limits", "Surviving LLM Rate Limits")]),
    ]),
    ("group-models", "Models and Serving", [
        ("Open-weight model fine-tuning", "open-weight-fine-tuning",
         "Adapting an open-weight model such as DeepSeek, Qwen, Llama, Mistral or Gemma on domain data using SFT, LoRA, QLoRA or DPO, then scoring it against your production baseline.",
         "Evaluate the tuned checkpoint against your live model on a held-out, source-split test set plus regression tasks you did not tune on.",
         "Tuning before checking the base model's commercial licence restrictions, or leaking test records across the train-eval split.",
         [("/blog/lora-qlora-and-full-fine-tuning", "LoRA vs QLoRA vs Full Fine-Tuning"),
          ("/docs/models", "Runix Models guide"),
          ("/models", "Runix Models")]),
        ("Single-tenant model serving", "single-tenant-serving",
         "Running a model endpoint on dedicated compute inside a customer cloud account or isolated cluster, avoiding shared multi-tenant queueing.",
         "Confirm inference nodes are dedicated under your network boundary with predictable p95 latency and written data-residency terms.",
         "Assuming dedicated GPUs automatically beat token APIs at low traffic; single-tenant serving pays off at sustained utilisation or strict isolation.",
         [("/blog/single-tenant-model-serving-explained", "Single-Tenant Model Serving Explained"),
          ("/docs/models#single-tenant-serving", "Single-tenant serving docs")]),
        ("Model distillation", "model-distillation",
         "Training a smaller student model (typically 1B to 14B parameters) to match a frontier teacher on a narrow task, then quantising it for low-latency or on-device serving.",
         "Compare the distilled student against the teacher on a source-split held-out test set for accuracy, schema adherence and cost per thousand requests.",
         "Distilling unverified synthetic outputs without checking teacher licence terms or filtering hallucinations.",
         [("/blog/edge-small-models-in-production", "Edge Small Models in Production"),
          ("/models#tiers", "Edge Models in Runix Models")]),
    ]),
    ("group-data", "Data and Pipelines", [
        ("Training data provenance (SPDX)", "data-provenance",
         "Per-record metadata recording where a training sample originated, when it was retrieved, which cleaning stages ran and which SPDX licence identifier governs permitted use.",
         "Pull ten random records from a delivered dataset and trace each back to its source URL, retrieval timestamp, cleaning stage and SPDX tag.",
         "Treating a repository README as licence proof for every file inside instead of detecting licences per file.",
         [("/blog/training-data-provenance-and-licence", "Training Data Provenance"),
          ("/docs/data#provenance-and-licence", "Provenance in Runix Data docs"),
          ("/data", "Runix Data")]),
        ("Deduplication", "deduplication",
         "Removing repeated records from a corpus before retrieval or fine-tuning across exact, near-duplicate (MinHash) and semantic similarity tiers.",
         "Inspect the quality report for drop counts per tier; a pipeline that cannot report what it dropped cannot be audited.",
         "Stopping at exact hash matches while leaving near-duplicates that skew retrieval and inflate evaluation scores.",
         [("/blog/deduplication-exact-near-semantic", "Exact, Near and Semantic Deduplication"),
          ("/docs/pipeline#the-six-stages", "Six stages in Runix Pipeline")]),
        ("PII masking", "pii-masking",
         "Detecting and redacting personal data before it reaches a model or a stored training corpus.",
         "Verify the failure mode: on an ambiguous field or detector error, the pipeline must mask or hold back rather than pass through.",
         "Optimising only for recall while letting uncertain records fail open into production datasets.",
         [("/blog/pii-masking-that-fails-closed", "Fail-Closed PII Masking"),
          ("/docs/data#verification-and-splits", "PII masking in Runix Data")]),
    ]),
    ("group-infra", "Storage and Infrastructure", [
        ("AI file system", "ai-file-system",
         "A file system engineered for AI read patterns — many parallel readers, large datasets and frequent checkpoints — layered over object storage with a distributed cache in front.",
         "Point an existing data loader at the mount without code changes and compare second-epoch read latency against the first.",
         "Assuming every write lands in the bucket synchronously; check whether the mount uses cache mode or async file-system mode.",
         [("/fs", "Runix FS"),
          ("/docs/fs", "Runix FS quick start")]),
        ("POSIX semantics", "posix-semantics",
         "Standard local-disk file behaviour expected by existing tools: open, read, write, seek, atomic rename, directory listing and permissions.",
         "Run an atomic rename and git status against the mount — both depend on semantics plain object storage lacks.",
         "Assuming every object-storage mount supports in-place edits or atomic renames needed by coding agents.",
         [("/docs/fs", "Runix FS quick start")]),
        ("Multi-tier cache", "multi-tier-cache",
         "A distributed cache spanning memory, SSD and HDD on worker nodes that serves hot data from the fastest tier and falls back to object storage on misses.",
         "Read a large file twice and verify on the object store's request metrics that the second read never hits the bucket.",
         "Sizing the cache for the entire bucket instead of the active working set read repeatedly by jobs.",
         [("/fs", "Runix FS"),
          ("/docs/fs#managing-the-cache", "Managing the cache")]),
        ("CSI driver", "csi-driver",
         "The Kubernetes Container Storage Interface plugin that turns a PersistentVolumeClaim into a volume mounted inside a pod.",
         "Create several hundred claims at once and time binding; provisioning via namespace directories avoids cloud API rate limits.",
         "Using cloud block volumes for dense per-pod agent workspaces where node attachment limits run out long before CPU.",
         [("/docs/fs#kubernetes", "Kubernetes CSI in Runix FS")]),
        ("KV cache offload", "kv-cache-offload",
         "Moving an LLM's attention key-value cache out of GPU HBM into host memory or a shared storage tier so a computed prefix can be reused across replicas.",
         "Send the same long prefix to two different inference replicas and verify the second skips most prefill work.",
         "Keeping prefix caches trapped inside single-GPU VRAM where a load balancer's next request misses it.",
         [("/blog/checkpoint-saving-and-kv-cache-offloading-on-object-storage", "KV Cache Offloading on Object Storage")]),
        ("Multi-filesystem federation (Multi-FS)", "multi-filesystem-federation",
         "Unifying multiple object stores and file backends — such as AWS S3, GCS, Azure Blob, MinIO and HDFS — under one namespace with per-mount caching and sync policies.",
         "Mount two buckets from different storage backends under one root path and verify application reads span both unchanged.",
         "Copying terabytes across clouds before training starts instead of federating the namespace and caching the working set.",
         [("/fs#infra-suite", "Runix Multi-FS"),
          ("/blog/when-the-bucket-is-the-truth-two-mount-modes", "Cache Mode vs File-System Mode")]),
    ]),
    ("group-agents", "Agents and Architecture", [
        ("AI operating system (AI Unix)", "ai-operating-system",
         "A composable five-layer architecture for enterprise AI spanning cached storage, domain data, unified model tiers, a single API gateway and domain agents, where each layer works standalone or together.",
         "Adopt one layer independently (such as Runix Router or Runix FS) and verify it runs cleanly without forcing migration of the rest of your stack.",
         "Buying a closed monolith where swapping a model provider, storage bucket or eval harness requires rewriting the platform.",
         [("/blog/ai-operating-system-architecture", "AI Operating System Architecture"),
          ("/blog/rebuild-ai-unix", "Rebuild AI Unix"),
          ("/docs/", "Runix Docs")]),
        ("Agent harness", "agent-harness",
         "The runtime wrapper around a model enforcing tool permissions, sandbox isolation, context budgets, audit logs and human review gates before changes merge.",
         "Trigger an out-of-scope tool call or failing test and verify the harness blocks silent writes and surfaces an attributable diff.",
         "Treating the model weights as the whole agent; in production, the harness determines safety, reproducibility and cost.",
         [("/blog/the-harness-what-runs-an-ai-agent", "The Harness: What Runs an AI Agent"),
          ("/docs/code", "Runix Code rollout guide"),
          ("/code", "Runix Code")]),
        ("Sandbox isolation", "sandbox-isolation",
         "Running model-generated code or untrusted agent tools inside fast-boot, resource-capped and network-restricted containers isolated from host credentials and production systems.",
         "Attempt to read host env vars, exceed memory limits or open unauthorised egress from inside a sandbox; every attempt must block and log.",
         "Running agent shell commands inside a shared app container with ambient cloud keys, relying on prompts instead of OS isolation.",
         [("/fs#infra-suite", "Runix Sandbox"),
          ("/router#gateways", "Sandbox Gateway"),
          ("/blog/verified-coding-tasks-fail-to-pass", "Verified Container Tasks")]),
    ]),
    ("group-governance", "Controls, Cost and Compliance", [
        ("Virtual key", "virtual-key",
         "A credential issued by the gateway rather than the upstream provider, carrying its own spend quota, model allowlist, expiry date and IP allowlist.",
         "Revoke one virtual key and verify the blast radius is limited to one consumer with zero upstream key rotation.",
         "Sharing one raw provider key across teams; the first leak forces an emergency rotation across every service.",
         [("/blog/llm-api-key-management", "LLM Provider Key Management"),
          ("/docs/router#limits-usage-and-cost", "Per-key limits docs")]),
        ("Cost attribution", "cost-attribution",
         "Assigning model spend to the exact team, customer or feature that caused it rather than reconciling one undifferentiated provider invoice.",
         "Issue separate virtual keys per organisational boundary and verify monthly statements split cleanly along those keys.",
         "Trying to reconstruct attribution after the fact from ad-hoc logs once finance disputes the bill.",
         [("/blog/llm-cost-attribution", "Per-Team LLM Cost Attribution"),
          ("/docs/router#limits-usage-and-cost", "Usage and cost docs")]),
        ("Observability (for LLM traffic)", "observability",
         "Recording operational metadata per request — latency, token breakdown, model, status and request id — without hoarding prompt bodies unnecessarily.",
         "Take a past production incident and verify whether retained operational metadata alone explains root cause and cost.",
         "Logging full prompts and responses by default, creating a retention liability when request ids and token counts were what you needed.",
         [("/blog/llm-observability", "What to Log for LLM Traffic"),
          ("/docs/router#errors-and-request-ids", "Errors and request ids")]),
        ("Blast radius", "blast-radius",
         "How much of your production system breaks when a single credential, upstream provider or component fails or leaks.",
         "Ask what stops working if one API key leaks and must be revoked within five minutes.",
         "Measuring blast radius only for infrastructure outages when leaked credentials are the more frequent incident.",
         [("/blog/llm-api-key-management", "Scope, Rotation and Blast Radius")]),
        ("Data residency", "data-residency",
         "Controlling which geographic regions, cloud accounts and legal jurisdictions process and store prompts, responses, datasets and logs across an AI stack.",
         "Trace every hop — client, gateway, upstream endpoint and log sink — and confirm contractual jurisdiction and retention in writing.",
         "Assuming your app region enforces residency when a gateway silently routes inference across borders.",
         [("/blog/llm-data-residency-and-gateway-guardrails", "LLM Data Residency"),
          ("/security", "Runix Security")]),
        ("Fail-closed guardrail", "fail-closed-guardrail",
         "A privacy, quota or compliance check that blocks, masks or holds back a request or record whenever verification is uncertain, times out or errors.",
         "Inject a malformed payload, ambiguous PII field or simulated detector timeout and verify the system rejects or redacts rather than forwarding.",
         "Defaulting safety or budget gates to fail open, turning any detector glitch into an undetected breach or runaway bill.",
         [("/blog/pii-masking-that-fails-closed", "Fail-Closed PII Masking"),
          ("/blog/llm-budgets-per-team-and-per-feature", "LLM Budgets Per Team"),
          ("/security#data-handling", "Security data handling")]),
    ]),
]


def render_article():
    total = sum(len(terms) for _, _, terms in GROUPS)
    toc_groups = []
    for gid, gtitle, terms in GROUPS:
        lis = "\n".join(f'      <li><a href="#{anchor}">{term}</a></li>' for term, anchor, *_ in terms)
        toc_groups.append(
            f'    <div class="glossary-toc-group">\n'
            f'      <p class="glossary-toc-h"><a href="#{gid}">{gtitle}</a></p>\n'
            f'      <ul>\n{lis}\n      </ul>\n'
            f'    </div>'
        )
    toc = (
        '<nav class="doc-toc" aria-labelledby="lookup-toc">\n'
        '  <p id="lookup-toc" class="toc-title">Jump by layer or term</p>\n'
        '  <div class="glossary-toc-grid">\n'
        + "\n".join(toc_groups)
        + '\n  </div>\n'
        '</nav>'
    )
    search = (
        '<div class="glossary-tools" hidden>\n'
        '  <label class="visually-hidden" for="glossary-filter">Filter glossary terms</label>\n'
        f'  <input id="glossary-filter" class="glossary-search" type="search" placeholder="Filter {total} terms (e.g. failover, SPDX, FUSE, cache)..." autocomplete="off">\n'
        f'  <p class="glossary-count" id="glossary-count" aria-live="polite">Showing all {total} terms across 6 groups</p>\n'
        '</div>'
    )

    sections = []
    for gid, gtitle, terms in GROUPS:
        items = []
        for term, anchor, definition, verify, mistake, links in terms:
            more = ""
            if links:
                li_tags = "".join(f'<li><a href="{href}">{label}</a></li>' for href, label in links)
                more = f'\n  <ul class="g-more">{li_tags}</ul>'
            items.append(
                f'<div class="glossary-term" id="{anchor}">\n'
                f'  <h3>{term}</h3>\n'
                f'  <p>{definition}</p>\n'
                f'  <p><strong>How to verify.</strong> {verify}</p>\n'
                f'  <p><strong>Common mistake.</strong> {mistake}</p>{more}\n'
                f'</div>'
            )
        sections.append(
            f'<section class="glossary-group" id="{gid}">\n'
            f'  <h2 id="{gid}-h">{gtitle}</h2>\n'
            + "\n".join(items)
            + '\n</section>'
        )

    closing = (
        '<section class="glossary-group" id="missing">\n'
        '  <h2 id="missing-h">Something missing?</h2>\n'
        '  <p>If a term left you guessing, tell us and it belongs here — '
        '<!--email_off--><a href="mailto:contact@runixcloud.io">contact@runixcloud.io</a><!--/email_off-->.</p>\n'
        '</section>'
    )

    script = """<script>
(function(){
  var inp = document.getElementById('glossary-filter');
  var out = document.getElementById('glossary-count');
  var tools = document.querySelector('.glossary-tools');
  if (!inp || !out) return;
  if (tools) tools.hidden = false;
  var terms = Array.prototype.slice.call(document.querySelectorAll('.glossary-term'));
  var groups = Array.prototype.slice.call(document.querySelectorAll('.glossary-group'));
  var total = terms.length;
  var allText = out.textContent;
  var tpl = out.getAttribute('data-match-tpl') || 'Showing {shown} of {total} terms matching "{q}"';
  function runFilter(){
    var q = inp.value.trim().toLowerCase();
    var shown = 0;
    terms.forEach(function(el){
      var hit = !q || el.textContent.toLowerCase().indexOf(q) !== -1;
      el.hidden = !hit;
      if (hit) shown++;
    });
    groups.forEach(function(g){
      if (g.id === 'missing') return;
      var any = g.querySelector('.glossary-term:not([hidden])');
      g.hidden = !any;
    });
    out.textContent = q
      ? tpl.replace('{shown}', shown).replace('{total}', total).replace('{q}', inp.value.trim())
      : allText;
  }
  inp.addEventListener('input', runFilter);
  document.querySelectorAll('.doc-toc a[href^="#"]').forEach(function(a){
    a.addEventListener('click', function(){
      if (inp.value) { inp.value = ''; runFilter(); }
    });
  });
})();
</script>"""

    return (
        '<article class="article">\n'
        f'{search}\n'
        f'{toc}\n'
        '<p>Terms across the five-layer AI Unix stack — gateway, models, data, storage, agents and governance — defined plainly. Each entry states what it is, how to verify it yourself, and the mistake teams make most often.</p>\n\n'
        + "\n\n".join(sections)
        + "\n\n"
        + closing
        + "\n"
        + script
        + "\n</article>"
    )


def build_schema():
    defined = []
    for _, _, terms in GROUPS:
        for term, anchor, definition, *_ in terms:
            defined.append({
                "@type": "DefinedTerm",
                "name": term,
                "description": definition,
                "url": f"{URL}#{anchor}",
                "inDefinedTermSet": URL,
            })
    return {
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "name": "Runix AI infrastructure glossary",
        "url": URL,
        "publisher": {"@id": f"{SITE}/#org"},
        "hasDefinedTerm": defined,
    }


def main():
    p = ROOT / "glossary.html"
    doc = orig = p.read_text(encoding="utf-8")
    article = render_article()
    doc = re.sub(r'<article class="article">.*?</article>', lambda _m: article, doc, count=1, flags=re.S)

    # Sync DefinedTermSet JSON-LD
    schema_json = json.dumps(build_schema(), ensure_ascii=False, indent=2)
    def patch_ld(m):
        try:
            d = json.loads(m.group(2))
        except Exception:
            return m.group(0)
        if isinstance(d, dict) and d.get("@type") == "DefinedTermSet":
            return m.group(1) + schema_json + m.group(3)
        return m.group(0)

    doc = re.sub(
        r'(<script type="application/ld\+json">\n?)(\s*\{.*?\})(\n?</script>)',
        patch_ld,
        doc,
        flags=re.S,
    )
    if doc != orig:
        p.write_text(doc, encoding="utf-8")
        print(f"  updated glossary.html with {sum(len(t) for _, _, t in GROUPS)} terms in {len(GROUPS)} groups")
    else:
        print(f"  glossary.html already up to date ({sum(len(t) for _, _, t in GROUPS)} terms)")


if __name__ == "__main__":
    main()
