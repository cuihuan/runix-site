# Runix Lab Website

Source repository for [runixcloud.io](https://runixcloud.io) (global English and
`/zh/` Simplified Chinese), the official website of **Runix Lab** (*Rebuild AI Unix*).

Runix Lab is operated through two independent legal entities:
- **Runix AI Inc** (Wyoming, United States, Company No. `2026-002036618`)
- **Runix Cloud Limited** (Hong Kong, BRN `81929192`)

Plain static HTML, one design-system stylesheet (`assets/style.css`), deterministic
Python generators, and automated QA gates deployed to Cloudflare Pages.

## Five-Layer AI Operating System (`tools/stack.py`)

Single source of truth for the homepage architecture canvas, navigation, JSON-LD
entity graph, `llms-full.txt`, and `entity.json`:

| Layer | Role | Modules & Access Tiers | Canonical Pages |
|---|---|---|---|
| **05 Agents** | Domain Apps | `Runix Code`, `Runix Science`, `Runix Robotics`, `Runix Industry`, `Runix Finance`, `Runix Legal` (plus `Runix Comic`) — *Whitelist* | `/agents`, `/code`, `/comic` |
| **04 Gateway** | Unified Routing | `Model Gateway` (`Runix Router`, *Open Access*), `Benchmark Gateway` (`Runix Bench`, *Open Access / MIT*), `Sandbox Gateway` (*Early Access*), `Data Gateway` (*Whitelist*) | `/router`, `/router-models`, `/bench` |
| **03 Models** | Model Tiers | `Foundation Models` (*Open via Router*), `Open-Weight Models` (*Early Access*), `Domain Models` (*Early Access*), `Edge Models` (*Whitelist*) | `/models` |
| **02 Data** | Domain Data | `Code`, `Science`, `Robotics`, `Cyber`, `Finance`, `Legal Data` (*Early Access*) + `Data Lake` (*Early Access*) and `Data Pipeline` (*Whitelist*) | `/data`, `/pipeline`, 6 `*-data` guides |
| **01 Infrastructure** | Core Foundation | `Runix FS` (*Early Access*), `Runix Cache` (*Early Access*), `Runix Sandbox` (*Whitelist*), `Runix Multi-FS` (*Whitelist*), `Runix Payment` (*Early Access*), `Runix CDN` (*Planned*) | `/fs` |

## Official Verification & AI Discovery Surfaces

- Corporate profiles & PDF brochures: https://runixcloud.io/resources
- Dual-entity legal facts: https://runixcloud.io/about
- Global Chinese edition: https://runixcloud.io/zh/
- Machine-readable AI indices: `/llms.txt`, `/llms-full.txt`, `/zh/llms.txt`, `/entity.json`
- Product guides & engineering notes: `/docs/`, `/blog/`, `/glossary`, `/faq`, `/feed.xml`
- Open-source companion repositories: [Runix-lab](https://github.com/Runix-lab), [Runix FS](https://github.com/Runix-lab/runix-fs), [LLM Gateway Bench](https://github.com/cuihuan/llm-gateway-bench)

## Working on this repository

- `DESIGN.md` defines typography, spacing, tokens and automated lint checks (`tools/design_lint.py`).
- `tools/stack.py` owns the five-layer architecture model; `tools/flagship_nav.py` owns header/footer navigation; `tools/render_identity.py` owns static dual-entity identity blocks and homepage Organization JSON-LD; `tools/enrich_seo.py` owns page-level structured data.
- `tools/build_cn.py` generates the `/zh/` edition, `/sitemap-zh.xml`, and `/zh/llms.txt` from `i18n/zh-CN.json` and `i18n/llms-zh.txt`.
- `./deploy.sh` runs all pre-deploy gates (QA, design lint, HTML structure, console, payments unit tests, Chinese translation coverage, Chrome visual/layout/perf checks), deploys the main site, verifies live headers/content, pings IndexNow, syncs all product subsites, and updates `origin/site`.

Public repository: all source files, comments and commits are written in English (Chinese strings live exclusively under `i18n/`).
