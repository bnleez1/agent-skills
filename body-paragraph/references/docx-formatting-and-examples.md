# Word (`.docx`) Formatting, Verification, and Model Feedback Examples

## 1. Generating `.docx` Files in This Environment
`python-docx` is not installed in the system Python, and `pandoc` is not installed. Always run `.docx` generation scripts via `uv`:

```bash
uv run --with python-docx python3 /tmp/generate_feedback.py
```

For visual inspection of pagination/tables, convert to PDF with LibreOffice and view with `read_file`:

```bash
libreoffice --headless --convert-to pdf --outdir /tmp "/path/to/Feedback.docx"
```

---

## 2. Standard `.docx` Styling Specifications

### Format A: Formative Body Paragraph Feedback (Academic Writing — Ungraded)
Matches the established Week 15 Round 1 / Round 2 style:
- **Page setup**: US Letter (`8.5" × 11.0"`), margins `0.8"` top/bottom, `0.85"` left/right.
- **Font family**: `Calibri` throughout.
- **Document Title**: `16 pt`, Bold, `#1E3A5F`, `space_before=0`, `space_after=4 pt`.
- **Criteria Subtitle**: `10 pt`, Italic, `#475569`, `space_before=0`, `space_after=12 pt`.
  - Example: `Evaluated against the Body Paragraph Criteria: (MEAL) Plan – Body Paragraph Development, (CLAR) Clarity and Style, and Clarity and Style: Managing Balance.`
- **Per-Student Block**:
  - **Student Name**: `13 pt`, Bold, `#1E3A5F`, `space_before=10 pt` (`4 pt` for first student), `space_after=2 pt`, `keep_with_next=True`.
  - **Metadata Line**: `9.5 pt`, Italic, `#64748B`, `space_before=0`, `space_after=4 pt`, `keep_with_next=True`.
    - Example: `Reviewed: Paragraphs 3 and 4 (example-paragraph-3.pdf, example-paragraph-4.pdf)`
  - **Feedback Paragraph**: `10.5 pt`, Regular, `#1E293B`, `space_before=0`, `space_after=8 pt`, `line_spacing=1.15`.

### Format B: Scored Body Paragraph Feedback (Writing I — 0.0–10.0 in Tenths)
Matches the established Week 16 Monday A2-calibrated style:
- **Header & Criteria Summary**: Title banner (`#1E3A5F`), course/date/CEFR calibration note (explicitly noting APA citations excluded), class average, score range, and band distribution.
- **Gradebook Summary Table**:
  - Columns: `#`, `Student Name`, `Topic / Mode` (if applicable), `Score (/10.0)`, `Band`.
  - Color-coded band pills/shading:
    - Band 5 Exemplary (`9.0–10.0`): soft green tint
    - Band 4 Proficient (`7.0–8.9`): soft blue tint
    - Band 3 Developing (`5.0–6.9`): soft amber tint
    - Band 2 Beginning (`3.0–4.9`): soft red/coral tint
    - Band 1 Emerging (`0.0–2.9`): soft rose/gray tint
  - Note non-submitting roster students below the table.
- **Individual Student Feedback Cards**:
  - Header line with `#`, Student Name, Assigned Mode/Topic (if applicable), and bold **Score: `X.X / 10.0`**.
  - `3–4 sentences` of direct, A2-calibrated feedback.
  - Set `keep_with_next=True` on card header/metadata paragraphs and `cantSplit` on table rows so student cards never break across pages.

---

## 3. Automated Sentence-Count Verification Snippet
Include a check like this in the generation script before saving so every student strictly meets the 3–4 sentence requirement (ignoring abbreviations like `et al.`, `e.g.`, `i.e.`, and decimals like `7.5`):

```python
import re

def count_sentences(text: str) -> int:
    cleaned = re.sub(r'\b(et al|e\.g|i\.e|Dr|Mr|Ms|Prof|vs)\.', r'\1<DOT>', text)
    cleaned = re.sub(r'(\d)\.(\d)', r'\1<DOT>\2', cleaned)
    # Strip quoted periods inside parentheses or quotes if needed, then split on terminal punctuation
    parts = [p.strip() for p in re.split(r'[.!?]+(?=\s+|$)', cleaned) if p.strip()]
    return len(parts)

for student in students:
    sc = count_sentences(student["feedback"])
    assert 3 <= sc <= 4, f"{student['name']} has {sc} sentences (expected 3–4)!"
    if "score" in student:
        assert 0.0 <= student["score"] <= 10.0, f"Invalid score for {student['name']}"
```

---

## 4. Fictional Model Feedback Examples

### Example 1 — Academic Writing (APA Required, 4 Sentences)

> **Example student A**
>
> *Reviewed: Paragraph 3*
>
> Your opening claim establishes a clear reason for giving learners more time to plan an answer. You follow it with a classroom observation and explain how planning time helped learners cite evidence from the reading. If you keep the summary of a published study in sentence four, add an APA in-text citation and a matching reference entry. Use the final sentence to connect the observation to your essay’s argument about participation.

### Example 2 — Academic Writing (Strong Draft, 4 Sentences)

> **Example student B**
>
> *Reviewed: Paragraphs 3 and 4*
>
> Both paragraphs follow a clear MEAL progression and connect their evidence to the claim. Paragraph 4 is especially effective because it explains how comparing two draft openings helped students articulate what changed. In paragraph 3, identify which observation supports the claim about peer feedback so readers can follow the reasoning. Check that each closing sentence points to the next idea in the essay.

### Example 3 — Academic Writing (Unchanged Resubmission, 4 Sentences)

> **Example student C**
>
> *Reviewed: Paragraph 4 (unchanged from Round 1)*
>
> The resubmitted paragraph matches the prior version and still opens with a clear claim about the value of margin notes. The example shows a learner explaining a revision, but the paragraph moves on before connecting that explanation to the claim. Add analysis of what the explanation reveals about the learner’s decision. Use the closing sentence to link that point to the essay’s focus on feedback.
