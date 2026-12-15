---
name: full-LitReview
description: >-
  Assess complete thesis papers and literature reviews by building on the
  sibling full-essay and body-paragraph skills. Adds four-level vertical
  alignment (supporting sentences → topic sentences → section/subheadings →
  thesis statement), Intro-to-Conclusion thesis restatement audit, Theme–Rheme
  progression, strict paragraph-level word and sentence count compliance
  (5–8 sentences for every paragraph; ~200 words for Intro/Conclusion;
  140–180 words for Body paragraphs), and optional 60-point thesis scoring and
  PDF/Word deliverables.
---

# Full Thesis Paper Assessment & Feedback

Evaluate complete thesis papers (or literature reviews) by combining the sibling `full-essay` and `body-paragraph` skills with thesis-level structural alignment, Theme–Rheme coherence, and strict paragraph-level word and sentence count audits.

> **Required Companion Skills:** Read and apply both sibling skills before assessing a thesis paper:
> - [full-essay/SKILL.md](../full-essay/SKILL.md) and [full-essay/references/intro-and-conclusion.md](../full-essay/references/intro-and-conclusion.md)
> - [body-paragraph/SKILL.md](../body-paragraph/SKILL.md) and its references ([meal-plan.md](../body-paragraph/references/meal-plan.md), [clarity-and-style.md](../body-paragraph/references/clarity-and-style.md), [docx-formatting-and-examples.md](../body-paragraph/references/docx-formatting-and-examples.md))
> - Thesis alignment, Theme–Rheme, and 60-point rubric reference: [references/alignment-and-theme-rheme.md](./references/alignment-and-theme-rheme.md)

## 1. Determine Scope, Eligibility, and Parameters

1. **Citations & APA 7th**: Thesis papers **require APA 7th citations and references** by default (fact/statistic hooks, ≥1 primary-research citation in the Introduction's problem context, Sentence 2 cited evidence in body paragraphs, and a formatted References list). If the user explicitly specifies an uncited draft, follow the `body-paragraph` / `full-essay` toggle and ignore APA citation/reference rules while keeping all clarity, tone, and style standards.
2. **Batch Folder Safety (when assessing a cohort directory)**:
   - Ignore `*Backup` folders and empty folders.
   - If the user asks to assess only unprocessed drafts, check whether a student folder contains only the single original draft file—skip folders that already contain generated feedback or `.docx` files, and **never delete, move, or overwrite a student's original draft file**.
3. **Deliverable Format**: Confirm whether the user wants:
   - A full **Thesis Feedback Report PDF** (`<StudentName>_Feedback.pdf`) with the 60-point scorecard and paragraph-by-paragraph metrics audit (and optionally a preserved `<StudentName>.docx` copy of the student's draft), **or**
   - A consolidated **Word (`.docx`)** feedback document across students.

## 2. Extract Text & Compute Exact Paragraph Metrics First

Before writing any qualitative feedback, extract the paper's full text cleanly (preserving title, section/subsection headings, paragraphs, and references), **compute exact word counts and sentence counts programmatically** for every paragraph, and (when citations are required) **extract all in-text citations and all References entries** to run a complete bidirectional 1-to-1 cross-check.

### Mandatory Length & Sentence-Count Standards

| Paragraph Type | Word Count Target | Sentence Count Target | Flag Condition |
| :--- | :---: | :---: | :--- |
| **Introduction** | **~200 words** (acceptable band: **180–220 words**) | **5–8 sentences** | Flag if outside 180–220 words or outside 5–8 sentences |
| **Body Paragraphs** | **140–180 words** | **5–8 sentences** | Flag if outside 140–180 words or outside 5–8 sentences |
| **Transitional Paragraphs** *(if present)* | Concise bridge (note word count) | **5–8 sentences** | Flag if outside 5–8 sentences |
| **Conclusion** | **~200 words** (acceptable band: **180–220 words**) | **5–8 sentences** | Flag if outside 180–220 words or outside 5–8 sentences |

Explicitly report both word count and sentence count for **every** paragraph in the audit, marking each as `Pass` or `Flag`.

## 3. Thesis-Level Assessment Criteria

Apply all criteria from `full-essay` (Introduction funnel, Conclusion inverted funnel) and `body-paragraph` (MEAL Plan, Clarity & Style, Managing Balance), **plus** the thesis-specific checks below (detailed in [references/alignment-and-theme-rheme.md](./references/alignment-and-theme-rheme.md)):

### Pillar A: Four-Level Vertical Alignment Chain
Verify tight hierarchical coherence from the smallest unit up to the thesis statement:
1. **Supporting Sentences → Topic Sentence (M)**: Every Evidence, Analysis, and Linking sentence inside a body paragraph must directly develop and stay unified with that paragraph's Topic Sentence—no tangential details, off-topic citations, or scope drift.
2. **Topic Sentences (M) → Section / Subsection (Sub)headings**: Every body paragraph's Topic Sentence must clearly correspond to its parent heading or subheading, remaining **more specific** than the heading and **more general** than its evidence sentences.
3. **Section / Subsection (Sub)headings → Thesis Statement**: Every major section heading (and its subheadings) must map directly to one of the **2–4 main points** previewed in the thesis statement, in matching logical order, with no orphan headings or missing thesis points.
4. **Intro Thesis ↔ Conclusion Restated Thesis**: Explicitly compare the **final sentence of the Introduction** against the **opening sentence of the Conclusion**:
   - Confirm the thesis is placed at the *end* of the Introduction (with a contrasting transition from the problem context) and restated at the *beginning* of the Conclusion.
   - Verify it is genuinely **reworded** (fresh syntax/phrasing, not copy-pasted verbatim) while preserving the **same core claim and scope** (no added/dropped main points or contradictory shift).

### Pillar B: Theme–Rheme Progression & Inter-Paragraph Coherence
- **Theme–Rheme Flow**: Check that sentences open with familiar/given information (**Theme**) linking back to the preceding sentence and deliver new, high-value information in the **Rheme** (end). Flag overloaded Themes, weak/empty Rhemes, inconsistent Themes, or repetitive sentence openings.
- **Inter-Paragraph Linking**: Confirm that each body paragraph's Linking Sentence (`L`) bridges cleanly to the next paragraph (and across section boundaries), avoiding transitions at the start of body topic sentences.

### Pillar C: Academic Style, Syntactic Variety, Overuse & APA 7th
- **Clarity, Voice & Mechanics**: Apply all `body-paragraph` clarity and style standards across the **entire** thesis: agents in grammatical subjects, actions in dynamic verbs, balanced active vs. passive voice, eliminating nominalization clutter, calibrated hedging vs. unsupported boosting, sentence completeness (no `FRAG`, run-ons, or comma splices), formal academic register, and strict avoidance of rhetorical questions or questions as headings.
- **Sentence-Type Analysis**: Audit sentence types across the thesis (**simple**, **compound**, **complex**, and **compound-complex** sentences), noting whether simple sentences are overused or used purposefully for emphasis, and flagging monotonous syntactic patterns.
- **Overuse of Words, Phrases & Grammatical Structures**: Identify recurring **words** (repeated nouns, verbs, adjectives, or weak modifiers), **phrases** (repeated transitions, stock metadiscourse like *"This shows that"* or *"In addition"*), and **grammatical structures** (consecutive sentences with identical subject openings, repeated copula *to be* clauses, repetitive passives, or recurring clause templates) across paragraphs and sections, citing concrete examples and varied alternatives.
- **APA 7th, Bidirectional Citation ↔ Reference Audit & Source Validity (when citations are required)**:
  - Audit in-text citation formatting (narrative vs. parenthetical, `&` vs. `and`, `et al.`, comma before year), heading hierarchy, and References list formatting.
  - **In-text citation → Reference check**: Verify that **every** in-text citation (narrative and parenthetical) has a corresponding entry in the References list; explicitly list any cited source missing from References.
  - **Reference → In-text citation check**: Verify that **every** entry in the References list is cited at least once in the text; explicitly list any uncited (orphan) entries in References.
  - **Author/Year consistency**: Flag any discrepancies in author spelling, author order, or publication year between an in-text citation and its matching References entry.
  - **Reference validity & academic source credibility**: Review **every** entry in the References list to verify it is a valid, credible, scholarly source (e.g., peer-reviewed journal articles, scholarly books/chapters, or authoritative `.edu`/`.gov`/research-organization reports). Explicitly flag:
    - **For-profit / commercial websites** (e.g., `.com`, `.net`, `.co`, blogs, commercial portals, or SEO/content sites—distinguishing genuine peer-reviewed journal articles/books hosted on publisher domains like `sciencedirect.com`, `springer.com`, `tandfonline.com`, or `wiley.com` from non-scholarly commercial webpages).
    - **Dictionaries and encyclopedias** (e.g., Wikipedia, Britannica, Merriam-Webster, Oxford/Cambridge dictionaries, and general reference sites).
    - **Invalid, incomplete, or unverifiable references** (e.g., bare URLs, missing bibliographic metadata such as journal/publisher/year, or questionable/unverifiable entries).

## 4. Quantitative Scoring (Default 60-Point Thesis Rubric)

When numerical scoring is requested (or no custom rubric is supplied), use the standard 60-point thesis scorecard and justify every deduction with specific textual evidence:

| Rubric Category | Max Points |
| :--- | :---: |
| Introduction & Conclusion Structure and Length (~200 words; 5–8 sentences) | **10** |
| Thesis, (Sub)heading, Topic Sentence & Supporting Sentence Alignment (incl. Thesis Restatement) | **15** |
| Paragraph Unity, Cohesion, Coherence & Theme–Rheme Flow | **10** |
| Body Paragraph Length (140–180 words) & Sentence Count (5–8 sentences) | **10** |
| Academic Style, Language, Voice & Sentence Mechanics | **10** |
| APA 7th Formatting, Citations & References *(or redistributed if uncited)* | **5** |
| **Total** | **60** |

## 5. Deliverables & Final Verification

### Feedback Report Structure (Per Student)
1. **Header & Executive Summary**: Student name, draft stage, total score (`X / 60` if scored), top strengths, and top 3–5 priority revisions.
2. **Quantitative Scorecard Table** *(if scored)*: Category scores summing accurately to `/ 60` with concise rationales.
3. **Vertical Alignment & Thesis Restatement Audit**:
   - Map `Intro Thesis → Section/(Sub)headings → Body Topic Sentences → Conclusion Restated Thesis` side by side so gaps or verbatim copying are immediately visible.
4. **Paragraph-by-Paragraph Metrics & Qualitative Audit**: Grouped by section heading (Introduction, each Body paragraph under its heading/subheading, Transitional paragraphs if any, Conclusion), reporting exact word count, sentence count, `Pass`/`Flag` status, MEAL sequence, alignment/Theme–Rheme notes, style/mechanics quotes, and actionable revisions.
5. **Global Syntactic Variety, Overuse, APA & Mechanics Summary**: Brief sentence-type breakdown (simple, compound, complex, compound-complex), flagged overused words/phrases/grammatical structures with concrete alternatives, recurring APA/grammar/register patterns across the paper, an explicit **Citation ↔ Reference Cross-Check** (listing every in-text citation missing from References, every References entry never cited in the text, and any author/year mismatches—or explicitly confirming a complete 1-to-1 match), and a **Reference Validity Audit** (flagging any for-profit `.com`/`.net` websites, dictionaries/encyclopedias, or invalid/unverifiable entries—or explicitly confirming all references are valid scholarly sources).

### Verification Checklist
- Confirm every paragraph in the thesis is accounted for with programmatically verified word and sentence counts.
- When citations are required, confirm the bidirectional Citation ↔ Reference cross-check was completed and explicitly reported (every in-text citation has a matching Reference entry, and every Reference entry is cited in-text, with matching authors and years).
- When citations are required, confirm every Reference entry was reviewed for validity and academic credibility, explicitly flagging any for-profit websites (`.com`, `.net`, etc.), dictionaries, encyclopedias, or invalid/unverifiable sources.
- Verify all scorecard categories sum accurately to the reported total (e.g., `/ 60`).
- Confirm original student draft files remain intact and untouched (and skipped/already-processed folders were not modified).
- Generate `.docx` files via `uv run --with python-docx` and PDFs via `libreoffice --headless --convert-to pdf` (or WeasyPrint/ReportLab if styled HTML/PDF is preferred); visually inspect rendered PDF pages with `read_file` to ensure clean page breaks and zero clipped or overlapping text.
