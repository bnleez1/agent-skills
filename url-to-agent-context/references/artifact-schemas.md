# Artifact Schemas, Templates & Token Budgets

Use these exact templates and schemas during **Phase 3 (Bottom-Up Artifact Generation)** so every generated website folder has predictable structure for downstream AI agents.

---

## Per-File Size & Token Budgets

Keep summaries dense and high-signal. Never pad prose.

| File | Tier | Target Budget | Format |
| :--- | :---: | :--- | :--- |
| `AGENTS.md` | 0 | ≤ 120 lines (~250–400 tokens) | Markdown |
| `manifest.json` | 0 | Compact, 1 entry per artifact | JSON |
| `llms.txt` | 1 | ≤ 80 lines | Markdown (`llms.txt` spec) |
| `overview.md` | 1 | ≤ 400 words | Markdown + YAML |
| `sitemap.json` | 1 | Structured nav + captured pages | JSON |
| `site-shell.md` | 1 | ≤ 300 words | Markdown + YAML |
| `design/tokens.json` | 2 | Structured palette, type, spacing, radii | JSON |
| `design/design-system.md` | 2 | ≤ 500 words | Markdown + YAML |
| `design/components.md` | 2 | ≤ 600 words | Markdown + YAML |
| `brand/voice-and-tone.md` | 2 | ≤ 450 words | Markdown + YAML |
| `brand/positioning-and-icp.md` | 2 | ≤ 450 words | Markdown + YAML |
| `brand/offers.md` | 2 | ≤ 500 words | Markdown + YAML |
| `tech/architecture.md` | 2 | ≤ 450 words | Markdown + YAML |
| `tech/seo-and-metadata.md` | 2 | ≤ 400 words | Markdown + YAML |
| `tech/a11y-and-perf.md` | 2 | ≤ 400 words | Markdown + YAML |
| `pages/NN-<slug>.md` | 2 | Clean main content only (no chrome) | Markdown + YAML |
| `raw/*` | 3 | Unmodified source extracts | Raw / JSON |

---

## Tier 0 — Router & Inventory (Generate Last)

### `AGENTS.md`

```markdown
# Agent Context Router: <Site Name> (`<domain>`)

> **What this site is**: <2–3 sentence factual summary [OBSERVED]>
> **Canonical URL**: `<TARGET_URL>`
> **Captured**: `<ISO-8601-UTC>` | **Mode**: `browser` / `fetch_only` | **Pages**: `<N>`

## Reading Rules for Downstream Agents
1. **Start here only.** Do not bulk-read the entire directory.
2. Follow the **Task-Based Reading Routes** below to load only the files needed for your task.
3. Respect epistemic tags: `[OBSERVED]` = verified fact, `[INFERRED]` = synthesis, `[UNVERIFIED]` = missing/blocked.
4. Check `manifest.json` for exact token estimates and file statuses before loading large files.
5. Never load `raw/` unless verifying a specific schema or crawl rule.

## Task-Based Reading Routes

| If your task is... | Read ONLY these files first |
| :--- | :--- |
| Quick orientation / Q&A | `overview.md`, `llms.txt` |
| UI redesign / frontend clone / components | `site-shell.md`, `design/tokens.json`, `design/design-system.md`, `design/components.md` (+ `design/screenshots/` if needed) |
| Copywriting / marketing / positioning | `overview.md`, `brand/voice-and-tone.md`, `brand/positioning-and-icp.md`, `brand/offers.md` |
| Technical / SEO / accessibility audit | `sitemap.json`, `tech/architecture.md`, `tech/seo-and-metadata.md`, `tech/a11y-and-perf.md` |
| Verifying specific page copy or pricing | `sitemap.json` → open only the matching `pages/NN-<slug>.md` |

## Pack Status Summary
- **Core (Tier 1)**: `complete`
- **Design (`design/`)**: `complete` | `partial` | `skipped`
- **Brand (`brand/`)**: `complete` | `partial` | `skipped`
- **Tech (`tech/`)**: `complete` | `partial` | `skipped`
- **Pages (`pages/`)**: `<N>` pages captured

## Known Gaps & Limitations
- <e.g., "Screenshots skipped (`fetch_only` mode).">
- <e.g., "`/app` requires authentication (`[UNVERIFIED]`).">
```

### `manifest.json`

```json
{
  "schema_version": "1.0",
  "site_name": "Example Corp",
  "target_url": "https://example.com",
  "domain": "example.com",
  "captured_at": "2026-12-11T13:30:00Z",
  "capture_mode": "browser",
  "packs_requested": ["core", "design", "brand", "tech", "pages"],
  "pages_captured": 10,
  "pages_blocked": 0,
  "totals": {
    "files": 18,
    "approx_tokens_tier0": 320,
    "approx_tokens_all": 14500
  },
  "artifacts": [
    {
      "path": "AGENTS.md",
      "tier": 0,
      "pack": "core",
      "status": "complete",
      "bytes": 1280,
      "approx_tokens": 320,
      "summary": "Entry-point router with task-based reading routes and gap warnings."
    },
    {
      "path": "design/screenshots/",
      "tier": 2,
      "pack": "design",
      "status": "skipped_no_browser",
      "bytes": 0,
      "approx_tokens": 0,
      "summary": "Desktop and mobile screenshots (skipped when browser tooling is unavailable)."
    }
  ]
}
```

Valid `status` values: `"complete"`, `"partial"`, `"blocked"`, `"skipped_no_browser"`, `"skipped_not_requested"`.

---

## Tier 1 — Core Context

### `llms.txt`

Follows the standard `llms.txt` layout:

```markdown
# <Site Name>

> <One-paragraph factual summary of what the site offers and who it serves.>

## Core Context
- [Overview](overview.md): Executive summary, value proposition, and key entities
- [Site Shell](site-shell.md): Global navigation, footer, and persistent CTAs
- [Sitemap](sitemap.json): Structured information architecture and page index

## Modular Packs
- [Design Tokens](design/tokens.json): Colors, typography, spacing, and radii
- [Design System](design/design-system.md): Visual hierarchy and layout rules
- [Voice & Tone](brand/voice-and-tone.md): Brand voice rules and exemplar copy
- [Offers & Pricing](brand/offers.md): Products, plans, and conversion paths
- [Technical Architecture](tech/architecture.md): Stack, rendering, and integrations

## Key Pages
- [Home](pages/00-home.md): <1-line summary> (<canonical URL>)
- [Pricing](pages/01-pricing.md): <1-line summary> (<canonical URL>)
```

### `overview.md`

```markdown
---
source_url: https://example.com
captured_at: 2026-12-11T13:30:00Z
tier: 1
pack: core
---

# <Site Name> — Executive Overview

## Identity & Core Value Proposition
- **One-liner**: <tagline or hero promise> `[OBSERVED]`
- **Category**: <e.g., B2B SaaS / Developer Tool / Editorial Publication> `[OBSERVED/INFERRED]`
- **Primary Audience**: <who the site addresses> `[INFERRED]`

## Core Products / Offerings
- <Bullet list with source URLs `[OBSERVED]`>

## Primary Conversion Actions
- <Primary CTA, secondary CTA, signup/demo flow `[OBSERVED]`>

## Key Entities, Proof Points & Numbers
- <Named customers, metrics, integrations, locations, pricing anchors `[OBSERVED]`>
```

### `sitemap.json`

```json
{
  "target_url": "https://example.com",
  "captured_at": "2026-12-11T13:30:00Z",
  "primary_nav": [
    { "label": "Features", "url": "https://example.com/features" },
    { "label": "Pricing", "url": "https://example.com/pricing" }
  ],
  "footer_groups": [
    {
      "heading": "Company",
      "links": [
        { "label": "About", "url": "https://example.com/about" },
        { "label": "Privacy", "url": "https://example.com/privacy" }
      ]
    }
  ],
  "pages": [
    {
      "url": "https://example.com/",
      "local_path": "pages/00-home.md",
      "page_type": "home",
      "status": "captured",
      "title": "Example — Home"
    },
    {
      "url": "https://example.com/privacy",
      "local_path": null,
      "page_type": "legal",
      "status": "skipped_boilerplate",
      "title": "Privacy Policy"
    }
  ]
}
```

### `site-shell.md`

```markdown
---
source_url: https://example.com
captured_at: 2026-12-11T13:30:00Z
tier: 1
pack: core
---

# Global Site Shell (Deduplicated Chrome)

> This file captures persistent navigation, banners, and footer elements stripped from `pages/*.md`.

## Announcement / Top Bar
- <Text and link, or "None observed" `[OBSERVED]`>

## Primary Header Navigation
- **Logo / Home link**: <details>
- **Nav items**: <ordered list including dropdown sub-items>
- **Header CTAs**: <e.g., "Sign in", "Start free trial">

## Global Footer
- **Columns / Link groups**: <concise list>
- **Social / Contact / Legal**: <links, copyright, locale switcher>

## Persistent Overlays / Widgets
- <Cookie banner, chat widget, newsletter modal `[OBSERVED]`>
```

---

## Tier 2 — Modular Packs

### Pack: `design/`

#### `design/tokens.json`

```json
{
  "captured_at": "2026-12-11T13:30:00Z",
  "source": "computed_styles",
  "colors": {
    "background": "#ffffff",
    "surface": "#f8fafc",
    "text_primary": "#0f172a",
    "text_muted": "#475569",
    "accent_primary": "#2563eb",
    "accent_secondary": "#0ea5e9",
    "border": "#e2e8f0"
  },
  "typography": {
    "font_display": "Inter, sans-serif",
    "font_body": "Inter, sans-serif",
    "font_mono": "JetBrains Mono, monospace",
    "scale": {
      "h1": { "size": "48px", "weight": "700", "line_height": "1.1" },
      "h2": { "size": "32px", "weight": "600", "line_height": "1.2" },
      "body": { "size": "16px", "weight": "400", "line_height": "1.6" }
    }
  },
  "layout": {
    "max_width": "1280px",
    "radii": { "sm": "4px", "md": "8px", "lg": "16px", "pill": "9999px" },
    "shadows": { "card": "0 1px 3px rgba(0,0,0,0.08)" }
  },
  "notes": [
    "[OBSERVED] Extracted from homepage computed styles and :root CSS variables."
  ]
}
```

#### `design/design-system.md`
Sections: **Visual Aesthetic & Mood** `[INFERRED]`, **Grid & Spacing System** `[OBSERVED]`, **Color Usage Rules** `[OBSERVED]`, **Typography Hierarchy** `[OBSERVED]`, **Responsive & Dark-Mode Behavior** `[OBSERVED/UNVERIFIED]`, **Motion / Interaction Notes** `[OBSERVED]`.

#### `design/components.md`
Inventory of recurring UI patterns (Hero, Feature Grid, Pricing Table, Testimonial/Logo Strip, Form/CTA Block, FAQ Accordion, Navigation Drawer) with structure, variants, and page references `[OBSERVED]`.

#### `design/screenshots/` *(browser mode only)*
Naming convention: `<slug>-desktop.png` (`1440×900`) and `<slug>-mobile.png` (`390×844`), e.g., `home-desktop.png`, `home-mobile.png`, `pricing-desktop.png`.

---

### Pack: `brand/`

#### `brand/voice-and-tone.md`
Sections: **Voice Attributes** (3–5 adjectives with evidence `[INFERRED]`), **Vocabulary & Recurring Phrases** `[OBSERVED]`, **Style & Readability Patterns** (sentence length, POV, formatting) `[OBSERVED]`, **Do / Don't Guidelines** `[INFERRED]`, **Verbatim Exemplar Lines** (5–8 short quotes with source URLs `[OBSERVED]`).

#### `brand/positioning-and-icp.md`
Sections: **Target Audience / ICP** `[INFERRED]`, **Core Pain Points Addressed** `[OBSERVED]`, **Differentiators & Competitive Framing** `[OBSERVED/INFERRED]`, **Trust & Social Proof Signals** (logos, stats, certifications, testimonials) `[OBSERVED]`.

#### `brand/offers.md`
Sections: **Products / Services** `[OBSERVED]`, **Pricing Tiers & Billing Model** (exact figures or "Contact sales" / "Not listed" `[OBSERVED]`), **Conversion Paths & CTAs** `[OBSERVED]`, **Guarantees / Free Tiers / Lead Magnets** `[OBSERVED]`.

---

### Pack: `tech/`

#### `tech/architecture.md`
Sections: **Frontend Framework & Rendering** (SSR/SSG/CSR/SPA signals `[OBSERVED]`), **Hosting / CDN / Headers** `[OBSERVED]`, **Third-Party Scripts & Integrations** (analytics, CMS, payments, auth, chat `[OBSERVED]`), **Observed API / Data Endpoints** `[OBSERVED/UNVERIFIED]`.

#### `tech/seo-and-metadata.md`
Sections: **Title & Meta Description Patterns** `[OBSERVED]`, **OpenGraph / Twitter Cards** `[OBSERVED]`, **Canonicals, Hreflang & Robots Directives** `[OBSERVED]`, **Structured Data (JSON-LD Types Found)** `[OBSERVED]`, **Notable SEO Gaps** `[INFERRED]`.

#### `tech/a11y-and-perf.md`
Sections: **Semantic Landmarks & Heading Hierarchy** `[OBSERVED]`, **Image Alt Text & Form Labeling** `[OBSERVED]`, **Focus / Contrast / ARIA Observations** `[OBSERVED/UNVERIFIED]`, **Performance & Asset Weight Signals** `[OBSERVED]`.

---

### Pack: `pages/`

#### `pages/NN-<slug>.md`

```markdown
---
url: https://example.com/pricing
title: Pricing — Example Corp
page_type: pricing
captured_at: 2026-12-11T13:30:00Z
capture_mode: browser
word_count: 640
summary: Three tiers (Starter $0, Pro $29/mo, Enterprise custom) with annual 20% discount and 14-day trial.
---

# Pricing

<Clean, boilerplate-stripped Markdown of main content only. Preserve headings, tables, lists, and key CTA labels. Omit global header/footer/cookie banners.>
```

---

## Tier 3 — Raw Archival Reference (`raw/`)

Save unmodified verification files when available:
- `raw/robots.txt`
- `raw/sitemap.xml` (if > 2,000 URLs, save first 500 lines + a comment noting truncation)
- `raw/json-ld.json` (array of all extracted `<script type="application/ld+json">` blocks tagged with `source_url`)
