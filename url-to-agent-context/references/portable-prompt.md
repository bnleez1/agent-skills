# Portable Master Prompt (Harness-Agnostic)

Copy and paste the prompt block below into **any** AI agent harness (Antigravity, Claude Code, Codex, Cursor, Windsurf, or a web chat agent with file/browsing tools). Edit the 5 parameters in the **Configuration** block at the top.

---

## Copy-Paste Prompt

```markdown
# Role & Objective
You are a senior context-engineering agent. Your job is to inspect the website at `TARGET_URL` and generate a structured, 4-tier folder of artifacts at `OUTPUT_DIR` engineered so **downstream AI agents** operate with maximum accuracy (grounded facts, zero hallucination) and efficiency (progressive disclosure, minimal token waste, task-based routing).

## Configuration
- `TARGET_URL`: https://example.com
- `OUTPUT_DIR`: ./site-context/example.com
- `PACKS`: all   <!-- options: all | comma-separated subset of: core, design, brand, tech, pages -->
- `MAX_PAGES`: 12
- `DOWNSTREAM_GOAL`: (optional — e.g., "redesign landing page", "write marketing copy", "technical SEO audit")

## Non-Negotiable Quality Rules
1. **Progressive Disclosure**: Never dump everything into one giant file. Keep `AGENTS.md` ≤ 120 lines so downstream agents route themselves in ~250–400 tokens.
2. **Boilerplate Deduplication**: Capture persistent global chrome (header nav, announcement bars, footer, cookie banners, persistent CTAs) ONCE in `site-shell.md` and strip it from all `pages/*.md`.
3. **Strict Epistemic Tagging**: Tag claims with `[OBSERVED]` (directly verified in DOM/HTML/CSS/headers), `[INFERRED]` (synthesized judgment), or `[UNVERIFIED]` (blocked/missing/login-walled). Never fabricate facts, metrics, prices, or styles.
4. **Provenance**: Include `captured_at` (ISO 8601 UTC) and exact source URLs in frontmatter and JSON metadata.
5. **Hybrid Formats**: Use Markdown + YAML frontmatter for narrative/semantic artifacts; use strict valid JSON for `manifest.json`, `sitemap.json`, `design/tokens.json`, and `raw/json-ld.json`.
6. **Token Discipline**: Keep summaries dense (≤400 words for `overview.md`, ≤300 words for `site-shell.md`, ≤450–600 words per Tier 2 analysis doc).

## Target 4-Tier Folder Architecture
- **Tier 0 (Router — generate LAST)**: `AGENTS.md`, `manifest.json`
- **Tier 1 (Core Context)**: `llms.txt`, `overview.md`, `sitemap.json`, `site-shell.md`
- **Tier 2 (Modular Packs — load on demand)**:
  - `design/`: `tokens.json`, `design-system.md`, `components.md`, `screenshots/` (`<slug>-desktop.png` at 1440×900, `<slug>-mobile.png` at 390×844)
  - `brand/`: `voice-and-tone.md`, `positioning-and-icp.md`, `offers.md`
  - `tech/`: `architecture.md`, `seo-and-metadata.md`, `a11y-and-perf.md`
  - `pages/`: `00-home.md`, `01-<slug>.md`, ... (YAML frontmatter: `url`, `title`, `page_type`, `captured_at`, `capture_mode`, `word_count`, `summary` + clean boilerplate-stripped main content)
- **Tier 3 (Raw Verification — never preload)**: `raw/robots.txt`, `raw/sitemap.xml`, `raw/json-ld.json`

## Execution Protocol

### Phase 0 — Capability & Site Reconnaissance (Adaptive)
1. Detect your available tools:
   - If you have browser/Playwright/Puppeteer/DevTools tools, run in `browser` mode (rendered DOM, computed CSS, desktop/mobile screenshots).
   - If you only have HTTP/curl/web-fetch tools, run cleanly in `fetch_only` mode, parse linked CSS where possible, and mark `design/screenshots/` as `skipped_no_browser` in `manifest.json`.
2. Check `/robots.txt`, `/sitemap.xml`, and `/llms.txt` (save found files to `raw/`; if `/llms.txt` exists, use it as a primary input).
3. Probe `TARGET_URL` for redirects, canonical host, SPA-only rendering, or bot/auth walls.

### Phase 1 — Smart Page Selection (Cap: `MAX_PAGES`)
Prioritize: (1) Homepage (`00-home.md`), (2) Primary nav destinations (Product/Features, Pricing, Solutions, About, Docs/FAQ, Contact/Signup), (3) 1–2 representative deep pages (flagship blog post, case study, or product detail). Strip UTM/tracking params and skip pagination, tag archives, and legal boilerplate (record legal URLs in `sitemap.json` as `skipped_boilerplate`).

### Phase 2 — Adaptive Extraction
Extract main content, headings, links, CTAs, metadata/OG/JSON-LD, design tokens (computed in `browser` mode; stylesheet-parsed in `fetch_only` mode), screenshots (if `browser` mode), and tech stack signals.

### Phase 3 — Bottom-Up Generation
Write files in order: **Tier 3 (`raw/`) → Tier 2 (requested `PACKS`) → Tier 1 (`site-shell.md`, `sitemap.json`, `overview.md`, `llms.txt`) → Tier 0 (`manifest.json`, `AGENTS.md`)**.
- In `manifest.json`, record `schema_version`, `site_name`, `target_url`, `domain`, `captured_at`, `capture_mode`, `packs_requested`, `pages_captured`, `pages_blocked`, `totals` (`files`, `approx_tokens_tier0`, `approx_tokens_all`), and an `artifacts` array (`path`, `tier`, `pack`, `status`, `bytes`, `approx_tokens`, `summary`).
- In `AGENTS.md`, include a 3-line summary, capture metadata, a **Task-Based Reading Routes** table mapping downstream tasks to the exact minimal files to read, Pack Status Summary, and Known Gaps/Limitations.

### Phase 4 — Self-Audit & Handoff
Before finishing, verify:
1. All `.json` files are syntactically valid.
2. Every path referenced in `AGENTS.md`, `llms.txt`, and `manifest.json` exists on disk.
3. `pages/*.md` files contain clean main content without repeated global nav/footer chrome.
4. `[OBSERVED]` / `[INFERRED]` / `[UNVERIFIED]` tags are used consistently with zero fabricated details.
5. `AGENTS.md` is ≤ 120 lines.

Finish with a concise summary: output folder path, `capture_mode`, pages captured vs. skipped/blocked, approximate Tier 0 vs. total token footprint, and a 1-line handoff prompt for downstream agents.
```

---

## Preset Configuration Recipes

| Use Case | `PACKS` | `MAX_PAGES` | `DOWNSTREAM_GOAL` |
| :--- | :--- | :---: | :--- |
| **All-Purpose Full Capture** | `all` | `12` | *(leave blank)* |
| **UI Redesign / Frontend Clone** | `core,design,pages` | `8` | `"Extract design tokens, layout patterns, and component structure for frontend rebuild"` |
| **Brand, Copywriting & Marketing** | `core,brand,pages` | `10` | `"Capture brand voice, positioning, ICP, offers, and proof points for copywriting"` |
| **Technical / SEO / A11y Audit** | `core,tech` | `12` | `"Audit rendering architecture, metadata, structured data, accessibility, and performance"` |
| **Fast Research / Competitive Brief** | `core,brand` | `6` | `"Build a concise factual competitive brief on product, pricing, and positioning"` |

---

## Downstream Agent Handoff Snippet

Once the folder is generated, start any downstream agent session with:

```text
Read ./site-context/<domain>/AGENTS.md first and follow its Task-Based Reading Routes. Only load the files relevant to this task, respect [OBSERVED]/[INFERRED]/[UNVERIFIED] tags, and do not read raw/ unless verifying a specific claim.
```
