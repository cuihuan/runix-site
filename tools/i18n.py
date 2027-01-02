"""The two editions of the site: English at runixcloud.io, Chinese at runixcloud.com.

One definition, read by flagship_nav.py (the language link in the header),
build_cn.py (which pages ship in Chinese) and deploy_cn.sh. A page ships in
Chinese only when it is listed here; every other path on runixcloud.com
redirects to the English page, and links to it from a Chinese page point at
runixcloud.io directly.
"""

EN = "https://runixcloud.io"
# Whether runixcloud.com serves the Chinese edition yet (blocked until ICP
# filing clears on Alibaba Cloud Hangzhou).
ZH_LIVE = False
# Serve the full Chinese edition in-place under https://runixcloud.io/zh/
# while runixcloud.com awaits ICP approval, so global visitors get instant
# one-click EN <-> ZH switching and valid hreflang links today.
ZH_SUBPATH = True
ZH_PREFIX = "/zh"
ZH = "https://runixcloud.com"
ZH_LANG = "zh-CN"
ZH_HREFLANG = "zh-Hans"

# Pages with a Chinese edition: the brand, all eight products, Solutions,
# Resources/Brochures, Region selector, core docs and flagship writing.
CN_PAGES = [
    "index.html", "bench.html", "fs.html", "router.html", "models.html", "data.html",
    "agents.html", "about.html", "404.html",
    # second wave: the rest of the stack, pricing, core docs and flagship writing
    "pipeline.html", "code.html", "comic.html", "solutions.html", "plans.html",
    "docs/index.html", "docs/fs.html", "docs/bench.html", "docs/data.html", "docs/models.html",
    "blog/rebuild-ai-unix.html", "blog/how-to-benchmark-an-llm-gateway.html",
    "blog/juicefs-alluxio-mountpoint-and-runix-fs.html", "blog/introducing-runix-fs.html",
    # third wave: buyer diligence, legal readiness, brochures and region hub
    "faq.html", "security.html", "access.html", "reliability.html", "roadmap.html",
    "code-data.html", "docs/router.html", "resources.html", "region.html",
    # fourth wave (14-day SEO/GEO autopilot Cycle #1): bilingual glossary & model price catalogue
    "glossary.html", "router-models.html",
    # fifth wave (14-day SEO/GEO autopilot Cycle #2): flagship gateway definition & comparison posts
    "blog/what-is-an-llm-gateway.html", "blog/llm-router-vs-llm-gateway.html",
    # sixth wave (14-day SEO/GEO autopilot Cycle #3): buyer-intent gateway comparison posts
    "blog/openrouter-alternatives.html", "blog/build-vs-buy-llm-gateway.html",
    # seventh wave (14-day SEO/GEO autopilot Cycle #5): AI filesystem & five-layer architecture core posts
    "blog/object-storage-is-not-a-file-system.html", "blog/why-five-layers.html",
    # eighth wave (14-day SEO/GEO autopilot Cycle #9): LLM prompt caching & cost attribution classic posts
    "blog/prompt-caching-explained.html", "blog/llm-cost-attribution.html",
    # ninth wave (14-day SEO/GEO autopilot Cycle #11): models & fine-tuning core posts
    "blog/fine-tune-prompt-or-retrieve.html", "blog/single-tenant-model-serving-explained.html",
    # tenth wave (14-day SEO/GEO autopilot Cycle #14): data pipelines & fail-closed PII masking classic posts
    "blog/ai-data-pipelines.html", "blog/pii-masking-that-fails-closed.html",
    # eleventh wave (14-day SEO/GEO autopilot Cycle #16): GPU checkpointing, KV cache offloading & multi-tier cache posts
    "blog/checkpoint-saving-and-kv-cache-offloading-on-object-storage.html", "blog/multi-tier-cache-for-ai-training-data.html",
    # twelfth wave (14-day SEO/GEO autopilot Cycle #19): coding agent & agent harness runtime posts
    "blog/what-is-a-coding-agent.html", "blog/the-harness-what-runs-an-ai-agent.html",
    # thirteenth wave (14-day SEO/GEO autopilot Cycle #20): AI for Science & Finance domain data pages
    "ai-for-science-data.html", "finance-data.html",
    # fourteenth wave (14-day SEO/GEO autopilot Cycle #21): LLM gateway security review & data residency guardrails posts
    "blog/llm-gateway-security-review.html", "blog/llm-data-residency-and-gateway-guardrails.html",
    # fifteenth wave (14-day SEO/GEO autopilot Cycle #23): LLM model failover & self-hosted vs managed gateway posts
    "blog/model-failover.html", "blog/self-hosted-vs-managed-llm-gateway.html",
    # sixteenth wave (14-day SEO/GEO autopilot Cycle #25): Cybersecurity & Legal domain data pages
    "cybersecurity-data.html", "legal-data.html",
    # seventeenth wave (14-day SEO/GEO autopilot Cycle #28): enterprise LLM gateways compared & dual-entity procurement guides
    "blog/enterprise-llm-gateways-compared.html", "blog/dual-entity-enterprise-ai-procurement.html",
    # eighteenth wave (14-day SEO/GEO autopilot Cycle #31): open-weight fine-tuning & GPU VRAM sizing guides
    "blog/lora-qlora-and-full-fine-tuning.html", "blog/gpu-memory-sizing-for-llm-fine-tuning-and-serving.html",
    # nineteenth wave (14-day SEO/GEO autopilot Cycle #33): embodied AI data & platform teams solution hub
    "embodied-ai-data.html", "for-platform-teams.html",
    # twentieth wave (14-day SEO/GEO autopilot Cycle #34): model teams & regulated industries solution hubs
    "for-model-teams.html", "for-regulated-industries.html",
    # twenty-first wave (14-day SEO/GEO autopilot Cycle #35): engineering orgs & research labs solution hubs
    "for-engineering-orgs.html", "for-research-labs.html",
    # twenty-second wave (14-day SEO/GEO autopilot Cycle #37): LLM token billing reconciliation & team/feature budget guides
    "blog/why-your-llm-bill-doesnt-match-the-price-list.html", "blog/llm-budgets-per-team-and-per-feature.html",
    # twenty-third wave (14-day SEO/GEO autopilot Cycle #39): AI agent token cost control & cross-provider tool-calling compatibility guides
    "blog/tracking-and-capping-ai-agent-token-costs.html", "blog/tool-calling-and-structured-outputs-across-providers.html",
    # twenty-fourth wave (14-day SEO/GEO autopilot Cycle #40): LLM gateway selection & OpenAI-compatible contract guides
    "blog/llm-gateway-guide.html", "blog/what-openai-compatible-actually-means.html",
    # twenty-fifth wave (14-day SEO/GEO autopilot Cycle #44): self-hosted open-weight vs cloud APIs & gateway honesty verification guides
    "blog/self-hosted-open-weight-models-vs-cloud-apis.html", "blog/verifying-llm-gateway-honesty.html",
    # twenty-sixth wave (14-day SEO/GEO autopilot Cycle #45): Chinese blog index hub & Runix brand introduction
    "blog/index.html", "blog/introducing-runix.html",
    # twenty-seventh wave (14-day SEO/GEO autopilot Cycle #46): enterprise LLM API key custody & per-key quota governance
    "blog/llm-api-key-management.html", "blog/per-key-llm-quotas.html",
    # twenty-eighth wave (14-day SEO/GEO autopilot Cycle #47): gateway observability & streaming LLM failover guides
    "blog/llm-observability.html", "blog/streaming-llm-failover.html",
    # twenty-ninth wave (14-day SEO/GEO autopilot Cycle #50): zero-downtime LLM gateway migration & AI vendor data procurement checklist
    "blog/migrating-to-an-llm-gateway-without-downtime.html", "blog/ai-vendor-data-questions.html",
    # thirtieth wave (14-day SEO/GEO autopilot Cycle #51): AI filesystem Kubernetes mounting & LLM inference weight loading guides
    "blog/fuse-csi-or-sdk-mounting-object-storage-for-ml.html", "blog/fast-model-weight-loading-for-llm-inference-cold-starts.html",
    # thirty-first wave (14-day SEO/GEO autopilot Cycle #52): training data provenance (SPDX) & three-tier deduplication guides
    "blog/training-data-provenance-and-licence.html", "blog/deduplication-exact-near-semantic.html",
    # thirty-second wave (14-day SEO/GEO autopilot Cycle #53): domain-specific AI agents post & Runix Pipeline engagement docs
    "blog/ai-agents-by-domain.html", "docs/pipeline.html",
    # thirty-third wave (14-day SEO/GEO autopilot Cycle #55): LLM rate limits & prompt data-flow tracing guides
    "blog/llm-rate-limits.html", "blog/where-your-prompts-actually-go.html",
    # thirty-fourth wave (14-day SEO/GEO autopilot Cycle #56): Runix Code rollout docs & GPU data-loading bottleneck guide
    "docs/code.html", "blog/keeping-gpus-fed-data-loading-bottleneck.html",
    # thirty-fifth wave (20-round overhaul R15): Studios solution, Comic docs & latest architecture/edge posts
    "for-studios.html", "docs/comic.html",
    "blog/ai-operating-system-architecture.html", "blog/edge-small-models-in-production.html",
]


def path_of(page):
    """index.html -> /, fs.html -> /fs, docs/index.html -> /docs/."""
    if page == "index.html":
        return "/"
    if page.endswith("/index.html"):
        return "/" + page[: -len("index.html")]
    return "/" + page[: -len(".html")]


# Hosting (2026-11-27): runixcloud.com is to be served from the Alibaba
# Cloud server in Hangzhou once its ICP filing is approved. A site filed in
# mainland China carries the "mainland" profile: the pages that sell access to
# overseas model providers are left out of it (their links go to the English
# site), and Router is not offered in mainland China in any case. The
# runix-cn.pages.dev preview carries the full edition.
MAINLAND_EXCLUDE = ["router.html", "docs/router.html", "router-models.html"]
# The approved ICP filing number for runixcloud.com. Empty until the filing is
# approved; once set, deploy.sh also publishes the mainland edition to the
# Hangzhou server (tools/deploy_cn_aliyun.sh) and every footer carries it.
ICP_NUMBER = ""


def pages_for(profile):
    if profile == "mainland":
        return [p for p in CN_PAGES if p not in MAINLAND_EXCLUDE]
    return list(CN_PAGES)


CN_PATHS = {path_of(p) for p in CN_PAGES if p != "404.html"}


def counterpart(path, to):
    """The URL of `path` in the other edition, or that edition's home page when
    the page has no Chinese edition."""
    if to == "zh" and not ZH_LIVE and ZH_SUBPATH:
        if path not in CN_PATHS:
            return ZH_PREFIX + "/"
        return ZH_PREFIX + ("/" if path == "/" else path)
    base = ZH if to == "zh" else EN
    if to == "zh" and path not in CN_PATHS:
        return ZH + "/"
    return base + path


def zh_public_base():
    """Canonical public URL base for the active Chinese edition."""
    return ZH if ZH_LIVE else (EN + ZH_PREFIX)
