---
name: url-to-agent-context
description: >-
  Inspect any website URL and build a structured, 4-tier folder of agent-ready
  artifacts (Tier 0 router AGENTS.md + manifest.json, Tier 1 core brief +
  llms.txt + sitemap.json + site-shell.md, Tier 2 on-demand modular packs for
  design/, brand/, tech/, and boilerplate-stripped pages/, plus Tier 3 raw/
  verification files). Uses adaptive capture (browser/DevTools when available,
  clean HTTP/fetch fallback otherwise), strict epistemic tagging, and per-file
  token budgets so downstream AI agents run with maximum accuracy and minimal
  token waste. Use whenever the user asks to crawl, ingest, map, or turn a
  website URL into an agent-ready context folder, site brief, or AI knowledge
  pack, or asks for the portable prompt to do so in another harness.
---

# URL-to-Agent-Context Workflow

Turn any website URL into a **4-tier, modular, token-efficient artifact folder** engineered for downstream AI agents. Every artifact is designed around **progressive disclosure**: downstream agents read a ~200–300 token router (`AGENTS.md` + `manifest.json`) first, then load *only* the specific modular packs needed for their task.

For exact file templates, JSON schemas, and per-file token budgets, read [references/artifact-schemas.md](./references/artifact-schemas.md).
If the user wants a standalone copy-paste prompt for another harness (Claude Code, Codex, Cursor, ChatGPT), provide [references/portable-prompt.md](./references/portable-prompt.md).

---

## 1. Establish Run Configuration

Extract or default these five parameters before starting:

| Parameter | Default | Notes |
| :--- | :--- | :--- |
| `TARGET_URL` | *(required)* | Canonical root or entry URL (e.g., `https://example.com`). |
| `OUTPUT_DIR` | `./site-context/<domain>` | Output folder path; `<domain>` is host without `www.` (e.g., `stripe.com`). |
| `PACKS` | `all` | `all` or any comma-separated subset of `core`, `design`, `brand`, `tech`, `pages`. (`core` + Tier 0 are always generated.) |
| `MAX_PAGES` | `12` | Smart cap for page capture (recommended 8–15). Increase only if requested. |
| `DOWNSTREAM_GOAL` | *(optional)* | E.g., `"redesign landing page"`, `"write comparison blog"`, `"audit SEO"`. Prioritizes emphasis without breaking the standard folder layout. |

---

## 2. Core Context-Engineering Rules (Non-Negotiable)

Apply these rules across every file generated:

1. **Progressive Disclosure**: Never dump everything into one giant file. Keep Tier 0 (`AGENTS.md`) under **120 lines** so any downstream agent can route itself in one glance.
2. **Boilerplate Deduplication**: Capture persistent global chrome (header nav, mega-menus, announcement bars, footer links, cookie banners, persistent CTAs) **once** in `site-shell.md`. Strip all repeated chrome from `pages/*.md`.
3. **Strict Epistemic Tagging**: Tag every non-trivial claim or observation so downstream agents never confuse guesses with facts:
   - `[OBSERVED]` — Directly verified in rendered DOM, HTML, CSS, HTTP headers, or network payloads.
   - `[INFERRED]` — Synthesized judgment (e.g., target ICP, positioning rationale, design intent).
   - `[UNVERIFIED]` — Behind login, bot-blocked, JS-only without browser access, or missing.
4. **Provenance & Staleness**: Record `captured_at` (ISO 8601 UTC) and exact source URLs in YAML frontmatter and JSON metadata.
5. **Hybrid Formats**: Use **Markdown + YAML frontmatter** for semantic/narrative context; use **valid JSON** (`manifest.json`, `sitemap.json`, `design/tokens.json`, `raw/json-ld.json`) for deterministic data.
6. **Zero Fabrication**: If a page is blocked (403/CAPTCHA/login) or a capture requires a browser you do not have, mark its status honestly (`partial`, `blocked`, or `skipped_no_browser`) instead of inventing details.
7. **Token Budgets**: Follow the target word/line budgets in [references/artifact-schemas.md](./references/artifact-schemas.md) to keep signal density high.

---

## 3. Four-Tier Folder Architecture

```text
<OUTPUT_DIR>/
├── AGENTS.md                 # Tier 0: ~200-300 token router & task reading routes
├── manifest.json             # Tier 0: Machine-readable inventory, tiers, token estimates, statuses
├── llms.txt                  # Tier 1: Standard llms.txt curated index
├── overview.md               # Tier 1: Executive site brief, value prop, key entities (≤400 words)
├── sitemap.json              # Tier 1: Structured IA, nav hierarchy, page inventory
├── site-shell.md             # Tier 1: Global header, footer, banners, persistent CTAs (captured once)
├── design/                   # Tier 2 Pack (optional): UI/Frontend context
│   ├── tokens.json           #   Colors, typography, spacing, radii, shadows
│   ├── design-system.md      #   Layout grid, visual hierarchy, motion, responsive notes
│   ├── components.md         #   Reusable UI patterns (cards, forms, pricing tables, modals)
│   └── screenshots/          #   Desktop (1440x900) & mobile (390x844) PNGs (browser mode only)
├── brand/                    # Tier 2 Pack (optional): Marketing/Copy context
│   ├── voice-and-tone.md     #   Voice attributes, vocabulary, do/don't rules, exemplar lines
│   ├── positioning-and-icp.md#   Target audience, pain points, differentiators, proof points
│   └── offers.md             #   Products, pricing tiers, CTAs, lead magnets, guarantees
├── tech/                     # Tier 2 Pack (optional): Engineering/SEO/Audit context
│   ├── architecture.md       #   Framework, rendering mode, hosting/CDN, third-party scripts, APIs
│   ├── seo-and-metadata.md   #   Title/meta patterns, OG/Twitter tags, canonicals, schema types
│   └── a11y-and-perf.md      #   Semantic HTML, heading order, alt text, ARIA, perf signals
├── pages/                    # Tier 2 Pack (optional): Clean boilerplate-stripped page copies
│   ├── 00-home.md
│   ├── 01-pricing.md
│   └── ...
└── raw/                      # Tier 3: Archival verification only (never preload)
    ├── robots.txt
    ├── sitemap.xml
    └── json-ld.json
```

---

## 4. Execution Phases

### Phase 0 — Capability & Site Reconnaissance (Adaptive)

1. **Detect Tooling Mode**:
   - **`browser` mode**: You have access to a headless browser, Playwright, Puppeteer, or Chrome DevTools MCP capable of rendering JS, reading computed CSS, and taking screenshots.
   - **`fetch_only` mode**: You only have HTTP/curl/web-fetch tools. Proceed cleanly without failing; record `"capture_mode": "fetch_only"` in `manifest.json` and mark visual-only artifacts as `"skipped_no_browser"`.
2. **Fetch Discovery Endpoints** (save originals to `raw/` if found):
   - `<origin>/robots.txt` (respect disallow rules for automated crawling; note restrictions).
   - `<origin>/sitemap.xml` (or sitemap URL referenced in `robots.txt`).
   - `<origin>/llms.txt` and `<origin>/llms-full.txt` (if the site already publishes one, ingest it as a high-signal primary input!).
3. **Probe Homepage**:
   - Detect redirects, canonical domain, language/locale, and whether the site is an empty JS shell (SPA) or behind bot protection (Cloudflare challenge, 403, login wall).

---

### Phase 1 — Smart Page Selection (Up to `MAX_PAGES`)

Select the highest-signal pages using this priority order:

1. **Homepage** (`00-home.md`) — always first.
2. **Primary Navigation Destinations** — Product/Features, Pricing, Solutions/Use Cases, About/Company, Docs/Help/FAQ, Contact/Signup/Demo.
3. **Representative Deep Pages** (1–2 max unless `DOWNSTREAM_GOAL` dictates otherwise) — one flagship blog post, case study, or product detail page to capture templates and tone.

**Deduplication rules**:
- Strip tracking query params (`utm_*`, `ref`, `fbclid`, `gclid`).
- Skip pagination (`/page/2`), tag/archive indexes, legal boilerplate (privacy/terms — note their URLs in `sitemap.json` without full capture unless requested), and duplicate locale trees.

---

### Phase 2 — Adaptive Extraction

For each selected page:

- **In `browser` mode**:
  - Load page at desktop (`1440×900`) and wait for network/render stability.
  - Extract rendered main content, heading hierarchy (`h1`–`h3`), links, forms/CTAs, `<meta>` / OpenGraph / JSON-LD.
  - Extract computed styles on `body`, `h1`–`h3`, `a`, primary/secondary buttons, cards, and CSS custom properties (`:root`) for `design/tokens.json`.
  - Capture screenshots for key pages (at minimum: Homepage desktop `home-desktop.png` and mobile `390×844` `home-mobile.png`, plus 1–2 other flagship pages such as Pricing or Product).
  - Note observed tech stack signals (framework globals, asset URLs, analytics/scripts, XHR/fetch endpoints).
- **In `fetch_only` mode**:
  - Fetch HTML, extract `<meta>`, OpenGraph, canonical, JSON-LD, and clean main-content Markdown.
  - Inspect linked `<link rel="stylesheet">` CSS files (if reachable) to extract custom properties, font families, and palette colors; mark computed-only tokens as `[UNVERIFIED]`.
  - Skip `design/screenshots/` and record status `"skipped_no_browser"` in `manifest.json`.

---

### Phase 3 — Bottom-Up Artifact Generation

Always write files **bottom-up** so higher tiers accurately reflect what actually exists on disk:

1. **Tier 3 (`raw/`)**: Save `robots.txt`, `sitemap.xml` (truncated note if huge), and extracted `json-ld.json`.
2. **Tier 2 (Requested `PACKS`)**:
   - `pages/NN-<slug>.md` — Clean Markdown with standardized YAML frontmatter; global nav/footer stripped.
   - `design/` — `tokens.json`, `design-system.md`, `components.md`, `screenshots/`.
   - `brand/` — `voice-and-tone.md`, `positioning-and-icp.md`, `offers.md`.
   - `tech/` — `architecture.md`, `seo-and-metadata.md`, `a11y-and-perf.md`.
3. **Tier 1 (Core)**:
   - `site-shell.md` — Consolidated global nav, footer, banners, persistent CTAs.
   - `sitemap.json` — Complete observed IA + crawl status of each URL.
   - `overview.md` — Crisp ≤400-word executive brief.
   - `llms.txt` — Standard `llms.txt` index pointing to local artifacts and canonical URLs.
4. **Tier 0 (Router — Generated Last)**:
   - `manifest.json` — Exact file list, tier, pack, byte size, approximate token count (`~chars / 4`), status (`complete | partial | blocked | skipped_no_browser`), and 1-line summary for every generated file.
   - `AGENTS.md` — Strict ≤120-line entry point with: 3-line site summary, capture metadata (`capture_mode`, `captured_at`, `pages_captured`), **Task-Based Reading Routes** table, Pack Inventory, and Known Gaps/Warnings.

Consult [references/artifact-schemas.md](./references/artifact-schemas.md) for the exact template of every file.

---

### Phase 4 — Self-Audit & Handoff

Before finishing, run this verification gate:

- [ ] **JSON Validity**: Every `.json` file (`manifest.json`, `sitemap.json`, `design/tokens.json`, `raw/json-ld.json`) parses cleanly with zero syntax errors.
- [ ] **Link Integrity**: Every relative path referenced in `AGENTS.md`, `llms.txt`, and `manifest.json` exists on disk.
- [ ] **No Boilerplate Bloat**: Spot-check `pages/*.md` to confirm repeated navbars/footers were stripped and moved to `site-shell.md`.
- [ ] **Epistemic Discipline**: `[OBSERVED]` vs. `[INFERRED]` vs. `[UNVERIFIED]` tags are used consistently; no fabricated pricing, metrics, or styles.
- [ ] **Tier 0 Budget**: `AGENTS.md` is ≤120 lines and immediately actionable for a cold-start agent.

Finally, give the user a concise handoff report listing:
1. Output folder path and `capture_mode` (`browser` or `fetch_only`).
2. Pages captured vs. skipped/blocked.
3. Packs generated and total approximate token footprint (Tier 0 vs. full folder).
4. A 1-line instruction they can paste to any downstream agent:
   > `Read <OUTPUT_DIR>/AGENTS.md first and follow its task-based reading routes. Do not load Tier 3 raw/ files unless verifying a specific claim.`
