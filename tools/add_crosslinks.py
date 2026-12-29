#!/usr/bin/env python3
"""Link older posts forward to newer ones they should have pointed at.

A post's related-reading block is written when it is published and never
revisited, so the seven posts written tonight had one to three inbound links
each while the posts they directly answer had none pointing forward. This adds
the missing direction — only where the connection is real, and only up to five
items per block so the list stays scannable.

Idempotent. Run from the site root.
"""
import os
import pathlib
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

# from  ->  [(target slug, why it belongs there)]
FORWARD = {
    "build-vs-buy-llm-gateway": ["llm-feature-pre-launch-checklist",
                                 "migrating-to-an-llm-gateway-without-downtime"],
    "llm-gateway-guide": ["what-openai-compatible-actually-means",
                          "llm-gateway-security-review"],
    "what-is-an-llm-gateway": ["llm-feature-pre-launch-checklist",
                               "migrating-to-an-llm-gateway-without-downtime"],
    "ai-vendor-data-questions": ["where-your-prompts-actually-go",
                                 "llm-gateway-security-review"],
    "llm-observability": ["where-your-prompts-actually-go",
                          "verifying-llm-gateway-honesty"],
    # per-key-llm-quotas (2026-08-25) answers the tenancy question this post and
    # the key-management one raise and leave open: rate limits are the provider
    # throttling you, key scope is one consumer's blast radius, and neither
    # covers several consumers sharing one pool.
    "llm-rate-limits": ["how-long-should-an-llm-request-wait",
                        "llm-retry-budget", "per-key-llm-quotas"],
    "streaming-llm-failover": ["how-long-should-an-llm-request-wait",
                               "migrating-to-an-llm-gateway-without-downtime"],
    "prompt-caching-explained": ["did-the-model-change-make-it-worse",
                                 "why-your-llm-bill-doesnt-match-the-price-list"],
    "openrouter-alternatives": ["llm-feature-pre-launch-checklist",
                                "verifying-llm-gateway-honesty"],

    # 2026-08-25: the three posts published on 08-20 were sitting on two inbound
    # links each while the posts that raise exactly their question pointed
    # nowhere. Each pairing below is the question-then-answer direction:
    # failover and rate limits both end at "so how many times do I retry",
    # key custody and prompt paths both end at "what will a security review
    # ask", and both cost posts end at "so why is the invoice a different
    # number". Same rule as the rest of the map -- only where the connection
    # is one a reader would follow.
    "model-failover": ["llm-retry-budget"],
    "how-long-should-an-llm-request-wait": ["llm-retry-budget"],
    "llm-api-key-management": ["llm-gateway-security-review", "per-key-llm-quotas"],
    "where-your-prompts-actually-go": ["llm-gateway-security-review",
                                       "dual-entity-enterprise-ai-procurement"],
    "llm-cost-control": ["why-your-llm-bill-doesnt-match-the-price-list",
                         "per-key-llm-quotas"],
    "llm-cost-attribution": ["why-your-llm-bill-doesnt-match-the-price-list",
                             "per-key-llm-quotas"],

    # 2026-12-25 (C11 internal-link audit): connect low-inlink engineering posts
    # from directly adjacent articles so no article sits isolated from its cluster.
    "self-hosted-vs-managed-llm-gateway": ["enterprise-llm-gateways-compared"],
    "what-openai-compatible-actually-means": ["enterprise-llm-gateways-compared"],
    "auto-routing-versus-a-pinned-model-id": ["enterprise-llm-gateways-compared"],
    "how-to-read-an-llm-price-list": ["enterprise-llm-gateways-compared"],
    "llm-gateway-security-review": ["llm-data-residency-and-gateway-guardrails"],
    "pii-masking-that-fails-closed": ["llm-data-residency-and-gateway-guardrails"],
    "lora-qlora-and-full-fine-tuning": ["gpu-memory-sizing-for-llm-fine-tuning-and-serving",
                                        "how-to-read-an-open-weight-model-licence"],
    "preference-tuning-with-dpo-explained": ["gpu-memory-sizing-for-llm-fine-tuning-and-serving"],
    "fast-model-weight-loading-for-llm-inference-cold-starts": ["gpu-memory-sizing-for-llm-fine-tuning-and-serving",
                                                              "keeping-gpus-fed-data-loading-bottleneck"],
    "fuse-csi-or-sdk-mounting-object-storage-for-ml": ["juicefs-alluxio-mountpoint-and-runix-fs"],
    "small-files-problem-in-ml-training": ["juicefs-alluxio-mountpoint-and-runix-fs",
                                           "keeping-gpus-fed-data-loading-bottleneck"],
    "keeping-gpus-fed-data-loading-bottleneck": ["juicefs-alluxio-mountpoint-and-runix-fs"],
    "ai-data-pipelines": ["synthetic-data-for-llm-training-verification-and-collapse"],
    "deduplication-exact-near-semantic": ["synthetic-data-for-llm-training-verification-and-collapse"],
    "split-by-source-not-by-row": ["synthetic-data-for-llm-training-verification-and-collapse"],
    "what-a-data-quality-report-should-contain": ["synthetic-data-for-llm-training-verification-and-collapse"],
    "the-harness-what-runs-an-ai-agent": ["tracking-and-capping-ai-agent-token-costs"],
    "llm-budgets-per-team-and-per-feature": ["tracking-and-capping-ai-agent-token-costs"],
    "per-key-llm-quotas": ["tracking-and-capping-ai-agent-token-costs"],
    "what-is-a-coding-agent": ["tracking-and-capping-ai-agent-token-costs"],
    "introducing-runix": ["why-five-layers"],
    "ai-agents-by-domain": ["why-five-layers",
                            "ai-operating-system-architecture"],
    "training-data-provenance-and-licence": ["how-to-read-an-open-weight-model-licence"],
    "evaluate-a-coding-agent-on-your-own-repository": ["ai-agents-by-domain"],
    "why-five-layers": ["dual-entity-enterprise-ai-procurement",
                        "enterprise-llm-gateways-compared"],
    "single-tenant-model-serving-explained": ["self-hosted-open-weight-models-vs-cloud-apis",
                                              "fine-tune-prompt-or-retrieve"],
    "gpu-memory-sizing-for-llm-fine-tuning-and-serving": ["self-hosted-open-weight-models-vs-cloud-apis",
                                                          "checkpoint-saving-and-kv-cache-offloading-on-object-storage"],
    "how-to-read-an-open-weight-model-licence": ["self-hosted-open-weight-models-vs-cloud-apis",
                                                 "training-data-provenance-and-licence"],
    "fine-tune-prompt-or-retrieve": ["self-hosted-open-weight-models-vs-cloud-apis",
                                     "gpu-memory-sizing-for-llm-fine-tuning-and-serving"],
    "how-to-benchmark-an-llm-gateway": ["verifying-llm-gateway-honesty",
                                        "enterprise-llm-gateways-compared"],
    "why-your-llm-bill-doesnt-match-the-price-list": ["verifying-llm-gateway-honesty",
                                                      "llm-budgets-per-team-and-per-feature"],
    "tool-calling-and-structured-outputs-across-providers": ["verifying-llm-gateway-honesty",
                                                             "tracking-and-capping-ai-agent-token-costs"],
    # 2026-12-28 (C34 Week 1-2 & bilingual /zh/ cross-link pass): strengthen
    # bilingual cluster reachability across Gateway, FS/Cache, Models and Agents.
    "llm-router-vs-llm-gateway": ["enterprise-llm-gateways-compared",
                                  "dual-entity-enterprise-ai-procurement"],
    "tracking-and-capping-ai-agent-token-costs": ["what-is-a-coding-agent",
                                                  "tool-calling-and-structured-outputs-across-providers"],
    "object-storage-is-not-a-file-system": ["checkpoint-saving-and-kv-cache-offloading-on-object-storage",
                                            "multi-tier-cache-for-ai-training-data"],
    "juicefs-alluxio-mountpoint-and-runix-fs": ["checkpoint-saving-and-kv-cache-offloading-on-object-storage",
                                                "introducing-runix-fs"],
    "introducing-runix-fs": ["juicefs-alluxio-mountpoint-and-runix-fs",
                             "multi-tier-cache-for-ai-training-data"],
    "rebuild-ai-unix": ["why-five-layers",
                        "what-is-a-coding-agent"],
    # 2026-12-29 (C26 flagship AI operating system architecture guide & C52 Week-2 cross-link pass)
    "when-the-bucket-is-the-truth-two-mount-modes": ["ai-operating-system-architecture",
                                                     "fuse-csi-or-sdk-mounting-object-storage-for-ml"],
    "evaluate-the-tuned-model-against-your-baseline": ["ai-operating-system-architecture",
                                                       "self-hosted-open-weight-models-vs-cloud-apis"],
    "migrating-to-an-llm-gateway-without-downtime": ["ai-operating-system-architecture",
                                                     "llm-router-vs-llm-gateway"],
    "synthetic-data-for-llm-training-verification-and-collapse": ["deduplication-exact-near-semantic",
                                                                  "ai-operating-system-architecture"],
    "verified-coding-tasks-fail-to-pass": ["ai-agents-by-domain"],
}

# Curated hub and reference links appended into related-reading blocks where the
# article covers the exact product, benchmark, brochure or glossary concept.
HUB_LINKS = {
    "llm-data-residency-and-gateway-guardrails": [
        ("/router", "Runix Router: one OpenAI-compatible endpoint across providers"),
        ("/resources", "Runix Lab Resources: corporate brochures and dual-entity records"),
    ],
    "llm-gateway-security-review": [
        ("/router", "Runix Router: one OpenAI-compatible endpoint across providers"),
    ],
    "enterprise-llm-gateways-compared": [
        ("/docs/bench", "Runix Bench self-test guide: probe any gateway with your own key"),
        ("/glossary#llm-gateway", "Glossary: LLM gateway definition"),
    ],
    "self-hosted-vs-managed-llm-gateway": [
        ("/glossary#llm-gateway", "Glossary: LLM gateway definition"),
    ],
    "what-openai-compatible-actually-means": [
        ("/bench", "Runix Bench: open benchmark for gateway trust, price and latency"),
    ],
    "did-the-model-change-make-it-worse": [
        ("/bench", "Runix Bench: open benchmark for gateway trust, price and latency"),
        ("/glossary#gateway-benchmark", "Glossary: LLM gateway benchmark"),
    ],
    "llm-retry-budget": [
        ("/bench", "Runix Bench: open benchmark for gateway trust, price and latency"),
        ("/glossary#retry-budget", "Glossary: retry budget definition"),
    ],
    "how-long-should-an-llm-request-wait": [
        ("/glossary#ttft", "Glossary: time to first token (TTFT)"),
    ],
    "auto-routing-versus-a-pinned-model-id": [
        ("/bench", "Runix Bench: open benchmark for gateway trust, price and latency"),
    ],
    "how-to-read-an-llm-price-list": [
        ("/glossary#cost-attribution", "Glossary: cost attribution"),
    ],
    "llm-feature-pre-launch-checklist": [
        ("/bench", "Runix Bench: open benchmark for gateway trust, price and latency"),
        ("/resources", "Runix Lab Resources: corporate brochures and dual-entity records"),
    ],
    "per-key-llm-quotas": [
        ("/glossary#blast-radius", "Glossary: blast radius"),
    ],
    "llm-budgets-per-team-and-per-feature": [
        ("/resources", "Runix Lab Resources: corporate brochures and dual-entity records"),
    ],
    "introducing-runix": [
        ("/resources", "Runix Lab Resources: corporate brochures and dual-entity records"),
    ],
    "ai-data-pipelines": [
        ("/data", "Runix Data: domain datasets with provenance and quality reports"),
    ],
    "deduplication-exact-near-semantic": [
        ("/glossary#deduplication", "Glossary: deduplication"),
    ],
    "pii-masking-that-fails-closed": [
        ("/glossary#pii-masking", "Glossary: PII masking"),
    ],
    "training-data-provenance-and-licence": [
        ("/glossary#data-provenance", "Glossary: training data provenance (SPDX)"),
    ],
    "multi-tier-cache-for-ai-training-data": [
        ("/glossary#multi-tier-cache", "Glossary: multi-tier cache"),
        ("/data", "Runix Data: domain datasets with provenance and quality reports"),
    ],
    "checkpoint-saving-and-kv-cache-offloading-on-object-storage": [
        ("/glossary#kv-cache-offload", "Glossary: KV cache offload"),
        ("/models", "Runix Models: open-weight fine-tuning and single-tenant serving"),
    ],
    "fuse-csi-or-sdk-mounting-object-storage-for-ml": [
        ("/glossary#csi-driver", "Glossary: CSI driver"),
    ],
    "keeping-gpus-fed-data-loading-bottleneck": [
        ("/data", "Runix Data: domain datasets with provenance and quality reports"),
    ],
    "preference-tuning-with-dpo-explained": [
        ("/glossary#open-weight-fine-tuning", "Glossary: open-weight model fine-tuning"),
    ],
    "the-harness-what-runs-an-ai-agent": [
        ("/glossary#agent-harness", "Glossary: agent harness"),
    ],
    "what-is-a-coding-agent": [
        ("/router", "Runix Router: one OpenAI-compatible endpoint across providers"),
    ],
    "evaluate-a-coding-agent-on-your-own-repository": [
        ("/bench", "Runix Bench: open benchmark for gateway trust, price and latency"),
    ],
    "reviewable-by-default-agent-changes-as-diffs": [
        ("/router", "Runix Router: one OpenAI-compatible endpoint across providers"),
        ("/glossary#agent-harness", "Glossary: agent harness"),
    ],
    "how-to-make-a-comic-drama-with-ai": [
        ("/docs/comic", "Runix Comic workflow guide"),
        ("/agents", "Runix Agents by domain"),
    ],
    "comic-drama-vs-webtoon-vs-motion-comic": [
        ("/docs/comic", "Runix Comic workflow guide"),
        ("/agents", "Runix Agents by domain"),
    ],
    "dual-entity-enterprise-ai-procurement": [
        ("/resources", "Runix Lab Resources: corporate brochures and dual-entity records"),
        ("/security", "Runix Security: data handling, TLS posture and compliance status"),
    ],
    "self-hosted-open-weight-models-vs-cloud-apis": [
        ("/docs/models", "Runix Models engagement guide: licensing, tuning and dedicated serving"),
        ("/glossary#single-tenant-serving", "Glossary: single-tenant model serving"),
    ],
    "verifying-llm-gateway-honesty": [
        ("/docs/bench", "Runix Bench self-test guide: probe any gateway with your own key"),
        ("/glossary#gateway-benchmark", "Glossary: LLM gateway benchmark"),
    ],
    "ai-operating-system-architecture": [
        ("/glossary#ai-operating-system", "Glossary: AI operating system (AI Unix)"),
        ("/docs/", "Runix Docs: guides across all five layers"),
    ],
    "verified-coding-tasks-fail-to-pass": [
        ("/docs/code", "Runix Code rollout guide: cohorts, seats and review-gated workflows"),
    ],
    "split-by-source-not-by-row": [
        ("/docs/pipeline", "Runix Pipeline engagement guide: scoping, six stages and quality reports"),
    ],
    "what-a-data-quality-report-should-contain": [
        ("/docs/pipeline", "Runix Pipeline engagement guide: scoping, six stages and quality reports"),
    ],
    "edge-small-models-in-production": [
        ("/glossary#model-distillation", "Glossary: model distillation"),
        ("/docs/models", "Runix Models engagement guide: licensing, tuning and dedicated serving"),
    ],
}

# Six, not five. Every block is N posts plus one product page, so five meant
# four posts — and the posts that most needed a forward link were the ones
# already at the cap. Six keeps the list scannable and lets the relevant link
# land; anything past that stops being a recommendation and becomes an index.
MAX_ITEMS = 6


def headline(slug):
    html = pathlib.Path(f"blog/{slug}.html").read_text()
    m = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    return " ".join(re.sub(r"<[^>]+>", " ", m.group(1)).split())


added = 0
missing = 0
all_sources = list(dict.fromkeys(list(FORWARD.keys()) + list(HUB_LINKS.keys())))
for source in all_sources:
    targets = FORWARD.get(source, [])
    hubs = HUB_LINKS.get(source, [])
    path = pathlib.Path(f"blog/{source}.html")
    if not path.exists():
        print(f"  ! no such post: {source}")
        continue
    html = path.read_text()
    # [^>]* because the aside later gained aria-labelledby for the heading
    # association. The original pattern demanded the tag end right after the
    # class, so from that commit on this script matched nothing on every post,
    # printed a tidy "no related block" for each, and still exited 0 — which is
    # why nobody noticed for weeks. See the run check at the bottom.
    block = re.search(r'(<aside class="related"[^>]*>.*?<ul>)(.*?)(</ul>)', html, re.S)
    if not block:
        print(f"  ! {source} has no related block")
        missing += 1
        continue
    items = block.group(2)
    existing = len(re.findall(r"<li>", items))
    for slug in targets:
        if f'/blog/{slug}"' in items:
            continue
        if existing >= MAX_ITEMS:
            print(f"  - {source}: already at {MAX_ITEMS} items, skipping {slug}")
            continue
        items = f'\n    <li><a href="/blog/{slug}">{headline(slug)}</a></li>' + items
        existing += 1
        added += 1
        print(f"  {source} -> {slug}")
    for href, label in hubs:
        if f'href="{href}"' in items:
            continue
        if existing >= MAX_ITEMS:
            print(f"  - {source}: already at {MAX_ITEMS} items, skipping {href}")
            continue
        items = items.rstrip() + f'\n    <li><a href="{href}">{label}</a></li>\n  '
        existing += 1
        added += 1
        print(f"  {source} -> {href}")
    html = html[:block.start(2)] + items + html[block.end(2):]
    path.write_text(html)

print(f"  added {added} forward link(s)")

# A map of sources that matches none of them is not "nothing to do", it is a
# broken selector — the exact failure this script shipped with for weeks. Fail
# loudly instead of reporting a clean run.
if missing == len(all_sources):
    print(f"  !! none of the {len(all_sources)} sources matched — the related-block "
          f"selector no longer fits the markup")
    raise SystemExit(1)
