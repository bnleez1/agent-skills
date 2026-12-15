---
name: substack-tagging
description: >-
  Assign disciplined, publication-aligned Substack tags to essays, field notes,
  research briefs, heuristic guides, podcasts, and companion transcripts using
  best-practice internal archive taxonomy (2–4 canonical tags per post, 4-slot
  formula, brand-safe governance, SEO separation, and Obsidian/Quartz frontmatter
  sync). Use when asked to tag a Substack post or podcast, audit Substack tags,
  choose canonical tags for a draft, or prepare Publish Settings metadata.
---

# Substack Tagging Workflow

Assign Substack tags as an **internal archive architecture tool** (`/t/<tag-slug>`), not as social media hashtags or Google keyword stuffing. Every tagging recommendation must keep the publication's archive clean, browsable, and aligned with the publication’s editorial focus (*English-language teaching + teacher education + pedagogical judgment + generative AI*).

For platform mechanics (Tags vs. Sections vs. Categories vs. SEO), worked examples, ecosystem asset mapping, and the quarterly audit playbook, see [references/taxonomy-reference.md](./references/taxonomy-reference.md).

---

## 1. Read the Draft or Episode Context

Before assigning tags, inspect the full draft, outline, podcast transcript, or show notes (or ask for the core argument/audience if only a title is provided). Identify:

1. **Format**: Written essay, classroom field note, practical decision aid/heuristic, research synthesis, or podcast episode / companion transcript.
2. **Core pedagogical problem**: What concrete teaching, assessment, writing, delegation, or transparency issue does the piece address?
3. **NDAA alignment** *(working framework)*: Which NDAA stage—Notice, Decide, Assess, or Adapt—is central to the piece, if any?
4. **Publication stream**: Main Substack stream vs. a dedicated Substack Section (e.g., if a Podcast ever becomes its own Section).

---

## 2. Apply the 4-Slot Tagging Formula

Select **2 to 4 tags total** (sweet spot: **3**; hard cap: **4**) strictly from the Canonical Tag Bank below.

| Slot | Layer | Rule | Purpose |
| :--- | :--- | :--- | :--- |
| **Slot 1** | Layer 1: Content Pillar | **Required (exactly 1)** | Anchors the piece in the editorial structure. |
| **Slot 2** | Layer 2: NDAA Stage | **Recommended (0–1; max 2)** | Connects to the signature framework (skip if purely meta/news). |
| **Slot 3** | Layer 3: Core Topics | **Required (1–2)** | Names the concrete teaching problem. |
| **Slot 4** | Layer 4: Format / Asset | **Optional (0–1)** | Added only for `Heuristics`, `Research Briefs`, or `Podcast`. |

> **Slot-count balancing:** Because the total must stay at **2–4 tags**, if you include a Layer 4 format tag (e.g., `Podcast` or `Heuristics`) *and* an NDAA tag, pick **1** Core Topic (1 + 1 + 1 + 1 = 4) rather than 2.

---

## 3. Canonical Tag Bank (16 Tags Max)

Use **exact Title Case spelling**—never lowercase variants, plural duplicates, or `#` hashtags.

### Layer 1: Core Content Pillars *(Pick exactly 1)*
- `Behind the Syllabus` (`/t/behind-the-syllabus`) — Curriculum design, learning objectives, lesson architecture, AI-integration choices, separating learning outcomes from task completion.
- `Student Voice & AI` (`/t/student-voice-ai`) — What students actually do, think, and experience with AI; learner autonomy, AI dependence, motivation, making student thinking visible.
- `Field Notes` (`/t/field-notes`) — Teacher-trainer reflections grounded in university EFL classes (anonymized), instructional experiments, classroom dilemmas, adaptable lessons.

### Layer 2: NDAA Framework Dimensions *(Working framework — pick 0–1; max 2)*
- `NDAA: Notice` (`/t/ndaa-notice`) — Professional awareness & vision: *What is actually changing in classrooms and student habits?*
- `NDAA: Decide` (`/t/ndaa-decide`) — Pedagogical judgment & delegation: *What should students learn, and when does AI help vs. hinder?*
- `NDAA: Assess` (`/t/ndaa-assess`) — Evidence of learning: *How do we evaluate reasoning, process, and independent capability?*
- `NDAA: Adapt` (`/t/ndaa-adapt`) — Ongoing professional adaptability: *How do teachers experiment, iterate, and retain human responsibility?*

### Layer 3: Core Pedagogical Topics *(Pick 1–2)*
- `Pedagogical Judgment` (`/t/pedagogical-judgment`) — Teacher decision-making, professional expertise, why judgment outlasts tool tricks, human responsibility.
- `Assessment Redesign` (`/t/assessment-redesign`) — Rubrics, process-based evaluation, oral/in-class verification, distinguishing AI-assisted vs. independent performance.
- `AI Delegation` (`/t/ai-delegation`) — Which instructional/planning tasks teachers (or students) can responsibly offload to AI vs. retain.
- `Academic Writing` (`/t/academic-writing`) — EFL writing instruction, drafting, feedback, discourse, revision, writing pedagogy in an AI era.
- `Novice Teachers` (`/t/novice-teachers`) — Pre-service and early-career EFL/ESL teachers (<3 years), teacher education gaps, entering the profession.
- `AI Transparency` (`/t/ai-transparency`) — Classroom AI policies, APA acknowledgement, AI appendices, documenting prompt iterations and editorial choices.

### Layer 4: Reusable Asset / Format Tags *(Optional — pick 0–1)*
- `Heuristics` (`/t/heuristics`) — A decision aid, checklist, rule of thumb, or matrix teachers can apply immediately.
- `Research Briefs` (`/t/research-briefs`) — An original synthesis or pedagogical implication drawn from recent EFL/GenAI scholarship.
- `Podcast` (`/t/podcast`) — An audio episode or companion transcript published inside the main stream (omit if published in a separate dedicated Podcast Section).

---

## 4. Enforce Governance & Anti-Patterns

Before finalizing tags, verify that none of the following anti-patterns slipped in:

1. **Brand-diluting AI hype tags:** Never suggest `ChatGPT`, `Prompt Engineering`, `AI Prompts`, `AI Tools`, `AI News`, `EdTech`, or `Productivity`.
2. **One-off micro-tags (3-Post Test):** Never invent a new tag for a single essay's metaphor, series number, or semester (e.g., `Prompt Lists`, `Essay 2`, `Fall 2026`). Only propose a new canonical tag if the author will plausibly publish **3–5+ posts** under it within 12 months *and* total canonical tags stay within 12–16.
3. **Synonym creep:** Never pair near-duplicates (e.g., `Assessment` + `Assessment Redesign`, `Rubrics` + `Assessment Redesign`, or `EFL`/`ESL`/`ELT`/`English Teaching`). The entire publication is already about English-language teaching—do not tag `ELT`.
4. **Over-tagging:** Never exceed 4 tags.
5. **Formatting errors:** No `#` symbols, no trailing punctuation, exact canonical Title Case (preserve the `NDAA: ` prefix on Layer 2 tags).
6. **SEO misplacement:** Do **not** stuff search keywords into tags. Place external search keywords in Substack's `Post Settings → SEO Options` (SEO Title, Meta Description, and URL Slug).

---

## 5. Output Format

Present recommendations cleanly so the user can copy-paste directly into Substack Publish Settings and their Obsidian note:

1. **Recommended Tags (2–4)** — Exact canonical names with their Layer/Slot labels and resulting `/t/<slug>` URLs.
2. **Rationale (1–2 sentences per tag)** — Why each tag fits and, if relevant, one plausible swap depending on the draft's emphasis.
3. **Tags Intentionally Skipped** — Briefly call out tempting off-brand or redundant tags avoided (e.g., `ChatGPT`, `Rubrics`, `ELT`).
4. **Obsidian / Quartz YAML Frontmatter Snippet** — Ready to paste in the publication’s article template:
   ```yaml
   substack_tags:
     - Behind the Syllabus
     - "NDAA: Decide"
     - Pedagogical Judgment
   ```
   *(Quote `NDAA: ...` entries in YAML because they contain a colon followed by a space.)*
5. **Optional SEO Settings (`Post Settings → SEO Options`)** — When helpful, include a suggested **SEO Title**, **Meta Description**, and **URL Slug** so keyword optimization stays out of the tag field.

---

## 6. Publish-Screen Verification Checklist

Verify every recommendation against these six checks before returning it:

- [ ] **Count:** Total tags between 2 and 4 (ideal: 3).
- [ ] **Pillar:** Exactly 1 Layer-1 Pillar tag selected.
- [ ] **Exact match:** Every tag matches the Canonical Tag Bank verbatim (Title Case, no typos, no `#`).
- [ ] **3-Post Test:** No newly invented tag unless it will hold 3–5+ posts this year.
- [ ] **SEO separation:** Search keywords routed to `SEO Options`, not tags.
- [ ] **YAML safety:** Any `NDAA: ...` tag in YAML frontmatter is double-quoted so YAML parsers do not treat it as a nested mapping.
