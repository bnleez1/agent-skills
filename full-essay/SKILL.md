---
name: full-essay
description: >-
  Assess complete multi-paragraph essays (Introduction, Body Paragraphs, and
  Conclusion) and generate individualized Word (.docx) feedback. Combines
  Introduction and Conclusion development criteria (funnel/inverted-funnel
  structure, hook, problem context, contrasting thesis, restated thesis,
  significance, and closing statement) with the sibling body-paragraph skill
  (MEAL Plan, Clarity & Style, Managing Balance). Adaptable to both cited
  (APA 7th) and uncited academic essays, across proficiency levels and scored
  or ungraded formats.
---

# Full Essay Assessment & Feedback

Evaluate complete academic essays—**Introduction**, **Body Paragraphs**, **Conclusion**, and **Whole-Essay Alignment**—and package individualized feedback in a Microsoft Word (`.docx`) document.

> **Required Companion Skill:** For all body-paragraph evaluation, clarity/style standards, and `.docx` formatting/verification workflows, read and apply the sibling `body-paragraph` skill:
> - [body-paragraph/SKILL.md](../body-paragraph/SKILL.md)
> - [body-paragraph/references/meal-plan.md](../body-paragraph/references/meal-plan.md)
> - [body-paragraph/references/clarity-and-style.md](../body-paragraph/references/clarity-and-style.md)
> - [body-paragraph/references/docx-formatting-and-examples.md](../body-paragraph/references/docx-formatting-and-examples.md)

## 1. Determine the Assessment Parameters

Establish these four independent parameters before reading student essays (infer from the user's prompt or workspace context):

1. **Citations & APA Requirement (Independent Toggle)**:
   - **With Citations**: Require APA 7th citations where applicable (fact/statistic hooks, ≥1 primary-research citation in the Introduction's problem context, Sentence 2 cited evidence in every body paragraph, and an APA 7th References list), a bidirectional 1-to-1 match between in-text citations and References, and valid scholarly sources (avoiding for-profit `.com`/`.net` websites, dictionaries, and encyclopedias).
   - **Without Citations**: **Ignore APA citation and reference rules entirely.** Do not require citations in the hook, problem context, or body paragraphs, and do not mention APA formatting in feedback. Concrete facts, examples, observations, or logical reasons fulfill evidence and context. Continue to evaluate clarity, academic tone, conciseness, structural prominence, and epistemic balance as usual.
2. **Proficiency / Course Calibration**:
   - **Upper-level / Academic**: Enforce full scholarly register, syntactic variety, and precision.
   - **Foundational / CEFR-Calibrated (e.g., A2–B1)**: Apply the same structural and style principles fairly for the target CEFR level.
3. **Scoring**:
   - **Ungraded / Formative**: Qualitative feedback only.
   - **Scored (e.g., `0.0–10.0` in tenths or rubric points)**: Include a color-coded **Gradebook Summary** table and band/score breakdown alongside individual feedback.
4. **Feedback Scope & Length**:
   - Follow the user's requested length (e.g., a concise 4–6 sentence holistic feedback paragraph per student, or a structured section-by-section breakdown covering Intro / Body / Conclusion / Style).

Check the target directory for any attached holistic rubric, prompt sheet, roster, or prior-round feedback `.docx` before grading.

## 2. Read and Prepare Student Submissions

Follow Step 2 of [body-paragraph/SKILL.md](../body-paragraph/SKILL.md) to handle mixed `.pdf`, `.docx`, `.jpg`/`.png`, and `.heic` (via `heif-convert`) files, multi-page merges, duplicate uploads, truncated drafts, prior-round comparisons, and missing roster students.

## 3. Whole-Essay Assessment Criteria

Load [references/intro-and-conclusion.md](./references/intro-and-conclusion.md) for the complete Introduction and Conclusion criteria, and the `body-paragraph` references for MEAL, Clarity & Style, and Managing Balance.

### Mandatory Paragraph Length & Sentence-Count Standard (All Paragraphs)
Before writing feedback, compute exact word and sentence counts for **every paragraph** in the essay (Introduction, each Body paragraph, and Conclusion). **Regardless of paragraph type**, every paragraph must meet:
- **Word count**: **140–180 words**
- **Sentence count**: **5–8 sentences**

Flag any paragraph—Introduction, Body, or Conclusion—that falls outside **140–180 words** or **5–8 sentences**. *(Note: When this skill is invoked by `full-LitReview`, thesis-paper overrides apply: ~200 words for Intro/Conclusion and 140–180 words for Body paragraphs, still 5–8 sentences for all paragraphs.)*

### Pillar A: Introduction Paragraph (General → Specific Funnel)
- **Length**: **140–180 words** and **5–8 sentences**.
- **Purpose**: Concisely establish the essay's rationale by framing a problem relevant to the target audience.
- **Hook (1 sentence)**: Must be a **famous quote** (attributed to the speaker or `"anonymous"`), an **essential (profound) question** (the *only* question permitted in the essay), or an **impactful fact/statistic** (the only hook type requiring an APA citation when citations are used). Avoid rhetorical questions and multi-sentence hooks.
- **Context of the Problem (3–5 sentences)**: Explain *what, how, why* and relevant background. **Focus strictly on the problem** (do not prematurely argue the solution). When citations are required, include **at least one primary-research citation**.
- **Thesis Statement (1 sentence, final sentence)**: Opens with a **contrasting transition** (introductory phrase, subordinating clause, or sentence connector) shifting from the problem to a clearly stated **"answer" / potential solution**, and previews the **2–4 main points** developed in the body paragraphs.

### Pillar B: Body Paragraphs (Delegate to `body-paragraph` Skill)
Apply all four pillars of [body-paragraph/SKILL.md](../body-paragraph/SKILL.md) to **each body paragraph**:
- **MEAL structure & length**: **140–180 words** and **5–8 sentences**, valid MEAL sequence (`MEEAAL`, `MEEAAAL`, `MEEAEAL`, `MEAEAL`), Evidence anchored at Sentence 2, Analysis always *after* Evidence, no transitions/copula verbs/pronouns/questions opening topic sentences.
- **Unity, Cohesion, Coherence**: Single controlling idea per paragraph, varied internal transitions, logical flow.
- **Clarity, Style & Managing Balance**: Real grammatical subjects, dynamic active verbs, minimal nominalizations, calibrated hedging (no overclaiming), parallelism, no fragments (`FRAG`), 10–40 word sentence variety (avg 15–25), formal register (avoiding contractions, idioms, weak modifiers, and vague avoidance-list nouns).
- **APA 7th Citations**: Evaluated **only** when citations are required; ignored entirely when citations are not required.

### Pillar C: Conclusion Paragraph (Specific → General Inverted Funnel)
- **Length**: **140–180 words** and **5–8 sentences**.
- **Purpose**: Remind the reader of the thesis and expand outward to broader significance and contexts.
- **Restated & Reworded Thesis (1 sentence, first sentence)**: Rewords the thesis from the Introduction (never copied verbatim); most specific sentence of the conclusion.
- **Significance (3–5 sentences)**: Explains the broader significance, relevance, or "big idea" of the thesis, connects to wider contexts, and may offer **future predictions** (typically the **only** place future tense is appropriate in the essay). Should not introduce new body-level evidence or unrelated arguments.
- **Closing Statement (1 sentence, final sentence)**: Most general/broad statement in the paragraph, leaving a lasting takeaway—ideally the writer's own original closing thought/saying (or a well-chosen famous quote).

### Pillar D: Whole-Essay Alignment, Syntactic Variety & Repetition Audit
- **Thesis–Body Alignment**: Verify that the **2–4 points** previewed in the thesis match the body paragraphs' **Topic Sentences (M)** in both content and sequence.
- **Inter-Paragraph Flow**: Check that each body paragraph's **Linking Sentence (L)** bridges smoothly into the next body paragraph (eliminating any need for transitions at the start of body topic sentences).
- **Funnel Symmetry**: Confirm the Introduction narrows cleanly (`General → Specific`) and the Conclusion widens cleanly (`Specific → General`), with the thesis and restated thesis framing the body paragraphs.
- **Sentence-Type Variety**: Analyze the distribution of **simple**, **compound**, **complex**, and **compound-complex** sentences across the essay. Reward deliberate syntactic variety (e.g., pairing concise simple sentences for emphasis with complex/compound-complex sentences for nuance) and flag monotonous reliance on a single sentence type.
- **Lexical & Grammatical Overuse**: Audit the entire essay for overused **words** (repeated nouns, verbs, adjectives, or weak modifiers), **phrases** (repeated transitions, stock openers like *"This shows that"* or *"In addition"*), and **grammatical structures** (consecutive sentences starting with the same subject/pattern, repeated copula *to be* clauses, repetitive passive constructions, or identical subordinating templates). Quote the repeated items and suggest varied replacements.
- **Global Consistency**: Consistent terminology, third-person academic voice, and tense control (future tense reserved for conclusion predictions).
- **APA 7th, Bidirectional Citation ↔ Reference Audit & Source Validity *(only when citations are required; ignore entirely when uncited)***:
  - Audit in-text citation formatting (narrative vs. parenthetical, `&` vs. `and`, `et al.`, comma before year) and References list formatting.
  - **In-text citation → Reference check**: Verify that **every** in-text citation (narrative and parenthetical) has a corresponding entry in the References list; explicitly list any cited source missing from References.
  - **Reference → In-text citation check**: Verify that **every** entry in the References list is cited at least once in the text; explicitly list any uncited (orphan) entries in References.
  - **Author/Year consistency**: Flag any discrepancies in author spelling, author order, or publication year between an in-text citation and its matching References entry.
  - **Reference validity & academic source credibility**: Review **every** entry in the References list to verify it is a valid, credible, scholarly source (e.g., peer-reviewed journal articles, scholarly books/chapters, or authoritative `.edu`/`.gov`/research-organization reports). Explicitly flag:
    - **For-profit / commercial websites** (e.g., `.com`, `.net`, `.co`, blogs, commercial portals, or SEO/content sites—distinguishing genuine peer-reviewed journal articles/books hosted on publisher domains like `sciencedirect.com`, `springer.com`, `tandfonline.com`, or `wiley.com` from non-scholarly commercial webpages).
    - **Dictionaries and encyclopedias** (e.g., Wikipedia, Britannica, Merriam-Webster, Oxford/Cambridge dictionaries, and general reference sites).
    - **Invalid, incomplete, or unverifiable references** (e.g., bare URLs, missing bibliographic metadata such as journal/publisher/year, or questionable/unverifiable entries).

## 4. Write Individualized Essay Feedback

1. **Tone & Address**: Direct second-person address (*"Your essay..."*, *"To strengthen your introduction..."*) ready to paste into Google Classroom.
2. **Constructive Arc**:
   - **Strengths first**: Highlight what works well across the essay (e.g., funnel structure, thesis roadmap, MEAL progression across body paragraphs, hedging, or closing takeaway).
   - **Prioritized structural revisions**: Address the highest-impact issues across **Introduction**, **Body Paragraphs** (citing specific paragraph numbers and short quoted excerpts), **Conclusion**, and **Thesis–Body Alignment**.
   - **Style, syntactic variety, repetition & mechanics**: Bundle sentence-type variety (simple/compound/complex/compound-complex), overused words/phrases/grammatical structures, and clarity/conciseness/grammar/spelling cleanly at the end. **When citations are required**, also explicitly report APA formatting issues, any bidirectional Citation ↔ Reference mismatches (in-text citations missing from References, uncited References entries, or author/year discrepancies), and any flagged non-scholarly or invalid references (for-profit `.com`/`.net` websites, dictionaries, encyclopedias, or unverifiable entries).
3. **Respect requested format**: Keep to the user's requested sentence count (or structured rubric breakdown) and CEFR/scoring calibration.

## 5. Package Deliverables & Verify

Follow the `.docx` generation and verification workflow in [body-paragraph/references/docx-formatting-and-examples.md](../body-paragraph/references/docx-formatting-and-examples.md):
1. Generate the `.docx` via `uv run --with python-docx python3 <script.py>` using the matching layout (Formative ungraded vs. Scored Gradebook Summary + Student Cards with `keep_with_next`).
2. Run programmatic assertions for sentence count (if a strict count was requested), score range (`0.0–10.0` in tenths), and student completeness; when citations are required, confirm that both the bidirectional Citation ↔ Reference cross-check (every citation matched to a Reference and vice versa, with matching authors/years) and the Reference Validity Audit (flagging for-profit `.com`/`.net` websites, dictionaries, encyclopedias, and invalid/unverifiable entries) were completed and reflected in each student's feedback.
3. Convert to PDF via `libreoffice --headless --convert-to pdf` in `/tmp` and visually inspect pagination/tables with `read_file` when appropriate.
