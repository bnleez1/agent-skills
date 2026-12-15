---
name: body-paragraph
description: >-
  Assess student body paragraphs and generate individualized Word (.docx)
  feedback using the MEAL Plan (Main Idea, Evidence, Analysis, Linking),
  (CLAR) Clarity and Style, and Managing Balance criteria. Adaptable to any
  academic writing context—both texts that require APA 7th citations and texts
  where citations are not required (ignoring APA citation/reference rules while
  retaining clarity, tone, and style standards), across proficiency levels and
  scored or ungraded formats.
---

# Body Paragraph Assessment & Feedback

Evaluate student body paragraphs against the course criteria—**(MEAL) Plan – Body Paragraph Development**, **(CLAR) Clarity and Style**, and **Clarity and Style: Managing Balance**—and produce clean, actionable feedback packaged as a Microsoft Word (`.docx`) document.

## 1. Determine the Assessment Parameters

Before reading student files, establish the four independent parameters below from the user's prompt (or infer from the workspace/folder context):

1. **Citations & APA Requirement (Independent Toggle)**:
   - **With Citations**: Evidence must be backed by credible sources and evaluated against APA 7th in-text citation rules (`&` vs. `and`, comma before year, `et al.`, Sentence 2 cited evidence rule).
   - **Without Citations**: **Ignore APA citation and reference requirements entirely.** Do not require citations, do not penalize uncited support, and do not mention APA formatting in feedback. Concrete examples, factual details, observations, sensory details, or logical reasons serve as **Evidence (E)** at Sentence 2. Continue to assess all clarity, academic tone, conciseness, structural prominence, and epistemic balance criteria as usual.
2. **Proficiency / Course Calibration**:
   - **Upper-level / Academic (e.g., BA in ELT)**: Enforce full scholarly register, precision, and syntactic complexity.
   - **Foundational / CEFR-Calibrated (e.g., Writing I at CEFR A2)**: Apply the same MEAL and Clarity & Style principles fairly for the target CEFR level—reward clear communication, prompt adherence, and emerging MEAL control without penalizing learners for lacking C1 vocabulary.
3. **Scoring**:
   - **Ungraded / Formative**: Qualitative feedback only (clean per-student sections).
   - **Scored (e.g., `0.0–10.0` in tenths)**: Include a color-coded **Gradebook Summary** table and band breakdown alongside individual feedback cards.
4. **Paragraph Mode & Feedback Length**:
   - Check whether submissions are literature-review/argumentative paragraphs or assigned rhetorical modes (Description, Narration, Process, Comparison, Cause & Effect, Opinion, Expository, Argumentative) paired with a holistic rubric.
   - Default to **3–4 sentences** per student (or 4–5 if requested).

If the folder contains additional context files (e.g., a holistic rubric PDF, topic/prompt assignment sheet, board-work photo, or a previous round's feedback `.docx`), read them first to align expectations, check for unchanged resubmissions, and match existing formatting.

## 2. Read and Prepare Student Submissions

Student work commonly arrives as mixed handwritten scans and digital files (`.pdf`, `.jpg`, `.jpeg`, `.png`, `.heic`, `.docx`):

1. **List all files** in the target `Student Work` directory and check for any class roster or assignment table.
2. **Convert `.heic` files** before viewing (since `read_file` does not decode HEIC directly):
   ```bash
   heif-convert input.heic /tmp/converted_name.jpg
   ```
3. **Inspect every submission** using `read_file` (images and PDFs) or Python (`zipfile`/`xml` or `uv run --with python-docx`) for `.docx` files.
4. **Reconcile edge cases** before grading:
   - **Multi-page submissions** (e.g., `Student1.pdf`, `Student2.pdf`): combine into one assessment per student.
   - **Duplicate uploads**: note the duplicate and assess once.
   - **Swapped/rotated scans or truncated drafts**: note the artifact explicitly in the student's metadata line.
   - **Prior rounds**: if assessing Round 2+, compare against the prior round to verify whether the student actually revised.
   - **Missing students**: if a roster is provided, list non-submitting students at the end of the summary.

## 3. Core Assessment Criteria

Apply all four pillars below, adjusting strictness for CEFR level and APA requirements. Load the detailed reference guides when evaluating specific issues:
- MEAL structure, topic sentence rules, and coherence formulas: [references/meal-plan.md](./references/meal-plan.md)
- Clarity, style, structural prominence, epistemic balance, and avoidance lists: [references/clarity-and-style.md](./references/clarity-and-style.md)

### Pillar A: MEAL Plan Architecture & Length
- **Length**: Target **5–8 well-constructed sentences** and **under 225 words** (Writing I assignments may specify 140–180 words). Flag under-developed (≤4 sentences) or over-long (≥9 sentences or ≥225 words) paragraphs.
- **Main Idea (M — Topic Sentence)**: Original claim (no citation); single focused idea; not too general or too specific. Avoid copula verbs (*to be*), sentence-initial transitions (introductory phrases, connectors, or opening subordinating clauses), personal pronouns (*I, we, you*), questions, and imperatives.
- **Evidence (E)**: Relevant, specific, credible support. **Must appear immediately in Sentence 2**. When citations are required, support must be cited in APA 7th (avoiding freestanding definition paragraphs or author-centric framing that buries the finding). When citations are not required, concrete examples, factual details, or logical reasons fulfill Evidence—ignore APA citation rules completely.
- **Analysis (A)**: Original reasoning (no citation) explaining *how* and *why* the evidence supports the main idea. Must always **follow** the evidence it interprets and stay balanced with E (never stack 3–4 evidence sentences with little analysis, or vice versa).
- **Linking / Summarizing (L)**: Original closing sentence (no citation) that bridges to the next body paragraph or summarizes the section takeaway.
- **Valid MEAL sequences**: `MEEAAL`, `MEEAAAL`, `MEEAEAL`, `MEAEAL`. **Invalid**: `*EMEAL`, `*MEEEEAL`, `*MEAAAL`, `*MEAEL`, `*MEAELA`.

### Pillar B: Rhetorical Canons
- **Unity**: Every sentence stays focused on one controlling idea (and matches the assigned prompt/mode).
- **Cohesion**: Smooth sentence-to-sentence connections using varied transitions (mix connectors, introductory phrases, and subordinating clauses—never rely on one type, and never start the topic sentence with a transition).
- **Coherence**: Logical progression without cognitive leaps, premature analysis before evidence, or abrupt shifts.

### Pillar C: Clarity & Style — Managing Balance
- **Structural Prominence**: Put the real actor/concept in the grammatical subject, use dynamic active verbs, and place the strongest takeaway at the sentence climax (end). Eliminate empty expletives (*There are...*), padded metadiscourse (*It is important to note that...*, *This shows that...*), and nominalizations (*the implementation of* → *implementing* / active verb).
- **Epistemic Calibration**: Match certainty to the evidence. Reward measured hedging (*suggests*, *may*, *indicates*); flag overclaiming (*proves*, *always*, *never*, *clearly*, *it is a fact*).
- **Sentence Craft**: Vary sentence lengths (10–40 words, average 15–25), enforce grammatical **parallelism** in series/correlative pairs, and flag **sentence fragments (`FRAG`)**, run-ons, and comma splices.

### Pillar D: Academic Register, Mechanics & APA (when applicable)
- **Register**: Formal third-person academic English; no contractions (*can't* → *cannot*), colloquialisms/idioms, clichés, weak modifiers (*very, really, basically*), or vague overgeneralized nouns (*people, things, tools, stuff* — see full 60-word list in [references/clarity-and-style.md](./references/clarity-and-style.md)). Expand acronyms on first mention (e.g., *machine translation (MT)*).
- **L1 Transfer & Mechanics**: Catch Spanish calques (e.g., *opportunity areas*, *their lacks*, *focusing in*), subject-verb agreement, tense shifts, possessive apostrophes, and recurring spelling errors.
- **APA 7th Citations (ONLY when citations are required)**: Parenthetical citations use `&` and a comma before the year—`(Author & Author, 2023)`; narrative citations use `and`—`Author and Author (2023)`; `et al.` requires a period after `al.` and no comma before `et`. When citations are **not** required, skip this check entirely—keep only the general clarity, tone, and style standards above.

## 4. Write Individualized Student Feedback

Follow these conventions for every student's feedback paragraph:
1. **Exact sentence count**: Strictly **3–4 sentences** (unless the user requests 4–5 sentences or a full diagnostic report).
2. **Constructive arc**:
   - **Sentence 1 (Strengths)**: Name specific things the student did well—cite their actual MEAL sequence (e.g., `M–E–A–A–L`), strong topic sentence, effective hedging, parallel structure, or relevant evidence.
   - **Sentences 2–3 (Prioritized Revisions)**: Address the highest-impact structural, stylistic, or prompt-alignment issues first, quoting short exact excerpts from the student's draft and giving concrete fixes.
   - **Sentence 3 or 4 (Mechanics & Polish)**: Bundle minor grammar, APA formatting, transition, or spelling fixes cleanly in the final sentence.
3. **Direct second-person address**: Write directly to the student (*"Your paragraph..."*, *"To strengthen..."*) so the instructor can copy-paste feedback straight into Google Classroom.
4. **CEFR Calibration (Writing I)**: When assessing at A2, evaluate fairly for an A2 writer—reward clear communication, prompt adherence, and emerging MEAL control without penalizing students for lacking C1 academic vocabulary. Anchor scores consistently on the 0.0–10.0 scale (e.g., Band 5 Exemplary `9.0–10.0`, Band 4 Proficient `7.0–8.9`, Band 3 Developing `5.0–6.9`, Band 2 Beginning `3.0–4.9`, Band 1 Emerging `0.0–2.9`).

## 5. Package Deliverables & Verify

See [references/docx-formatting-and-examples.md](./references/docx-formatting-and-examples.md) for the exact `.docx` styling specifications, Python generation template, and model feedback examples.

1. **Generate the `.docx`** using `uv run --with python-docx python3 <script.py>` (system Python does not have `python-docx` pre-installed).
   - **Formative / Academic Writing format**: Document title, criteria subtitle, and one clean section per student (Student Name, `Reviewed: ...` metadata line, 3–4 sentence feedback paragraph).
   - **Scored / Writing I format**: Title banner, criteria/calibration note, color-coded **Gradebook Summary** table (roster #, name, mode/topic, score `/10.0`, band), followed by **Individual Student Feedback** cards with `keep_with_next` enabled so cards do not split awkwardly across pages.
   - **Optional deliverables** (only when requested): In-depth diagnostic Markdown/Word report (cohort matrix + sentence-by-sentence MEAL table + model revision) or instructor group-debrief PowerPoint (`.pptx`) / spreadsheet.
2. **Programmatic validation**: Before finishing, assert inside the generation script that:
   - Every student's feedback has the exact required sentence count (e.g., `3 <= count <= 4`, accounting for abbreviations like `et al.` and decimals).
   - Every score (if scored) is within `0.0–10.0` formatted to one decimal place.
   - All submitted students are accounted for and saved to the exact requested output path.
3. **Visual check**: Convert the `.docx` to PDF via `libreoffice --headless --convert-to pdf` in `/tmp` and inspect with `read_file` if layout or pagination is complex (especially for tables and feedback cards).
