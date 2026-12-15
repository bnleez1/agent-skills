---
name: toefl-short-lectures
description: >-
  Generate a complete TOEFL iBT short-lecture assessment package in a target
  directory: five unseen academic short lectures packaged in one Word (.docx)
  document, a key vocabulary study guide (.pdf), a Google Apps Script (.gs)
  Google Form quiz with shuffled items/options, Gmail registration, and
  configurable open/close triggers, plus a ParloCue (.parlocue) project
  with randomly assigned English neural voices and 5-second heading pauses.
  Use when asked to create TOEFL-like short lectures, vocabulary PDFs,
  timed/shuffled Google Form quizzes, or ParloCue audio scripts for a class.
---

# TOEFL Short Lectures Package & ParloCue Workflow

Produce all four deliverables from a single canonical data source in Python so that lecture transcripts, comprehension items, vocabulary quotes, quiz keys, and ParloCue lines stay 100% synchronized.

## 1. Audit Previously Covered Topics

Before choosing topics, search the course workspace for existing lecture titles so students receive genuinely unseen topics:

```bash
rg -n '"title":' "<previous-lecture-folder>"
```

Select **5 unseen TOEFL iBT topics** across 5 distinct academic disciplines (e.g., Earth Science, Life Science, Humanities/Archaeology, Arts/Architecture, Physical Science/Astronomy).

## 2. Author Canonical Content

Create a Python generator script (e.g., in the conversation scratch directory) containing `LECTURES` and `VOCABULARY`:

1. **Five Spoken Lectures (~400–450 words, ~2 min 45 sec each):**
   - Natural spoken professor register: signposting, rhetorical questions, clear definitions, concrete examples, and spoken transitions.
   - Split into 4–5 paragraphs separated by `\n\n`.
2. **Comprehension Items (5–6 per lecture, 4 options each):**
   - Cover standard TOEFL iBT question types: *Gist-Content (Main Idea)*, *Detail*, *Function / Speaker's Intent*, *Attitude / Perspective*, and *Inference*.
   - Mark the single correct option `"isCorrect": true` and include a concise `"explanation"` rationale.
3. **Key Vocabulary (6 terms per lecture, 30 total):**
   - For each term include: `word`, `pos`, `ipa`, `definition`, `quote` (verbatim from the lecture), `collocations`, and `synonyms`.

## 3. Generate Word (`.docx`) and Vocabulary Guide (`.pdf`)

Run the generator with `uv` so `python-docx` and `reportlab` are available without polluting the system Python environment:

```bash
uv run --with python-docx --with reportlab python3 generate_package.py
```

- **Word Document (`.docx`):** Include a title header (course, date, testing window), an overview table of all 5 lectures, and one section per lecture (page-broken) with metadata, contextual direction, spoken transcript, and comprehension questions with `[CORRECT]` markers and rationales.
- **Vocabulary PDF (`.pdf`):** Format with `reportlab` (`letter` size, clean typography), starting each lecture's 6 terms on its own page. Verify page count with `pdfinfo <file>.pdf`.

## 4. Generate & Validate Google Apps Script (`.gs`)

Emit `<name>.gs` in the target directory using the pattern in [apps-script-template.md](./references/apps-script-template.md):

1. **Shuffling:** Apply Fisher-Yates `shuffleArray` to `lecture.questions.slice()` within each lecture section **and** to `qData.options.slice()` for every item while preserving `opt.isCorrect` and feedback.
2. **Gmail Registration:**
   - Call `form.setCollectEmail(true)` and `form.setLimitOneResponsePerUser(true)`.
   - Add a required short-answer item `"Gmail Address (Required):"` with `FormApp.createTextValidation().requireTextIsEmail().build()`.
3. **Testing Window:**
   - Use the dates, times, and time zone specified for the course.
   - Set `OPEN_TIMESTAMP` and `CLOSE_TIMESTAMP` as ISO 8601 timestamps with the correct UTC offset for each date.
   - Start the form closed (`form.setAcceptingResponses(false)`) and schedule `openQuiz` / `closeQuiz` time-based triggers via `setupScheduledTriggers()`.
4. **Syntax Check:** Validate the `.gs` file via stdin (Node rejects `.gs` file extensions directly):
   ```bash
   node --check < "<target_dir>/<script>.gs"
   ```

## 5. Build & Validate ParloCue Project (`.parlocue`)

1. **Select `N + 10` Random English Voices (5 Lecture Speakers + 10 Additional Voices):**
   Query available voices with `parlocue voices --locale en --json`. Deduplicate by clean base voice name (stripping trailing `Multilingual` / `Expressive`) and randomly sample `N + 10` distinct voices (for 5 lectures, sample `15` distinct English voices across varied locales/accents).
2. **Construct `.parlocue` JSON (`version: 1`, `defaultPauseMs: 600`):**
   - Create one active speaker entry per lecture (`id`: `"s1"`..`"s5"`, `voice`: sampled `shortName`, `pitch: 0`, `rate: 0`, `defaultPauseMs: 600`).
   - Append **10 additional randomized speaker voices** (`id`: `"s6"`..`"s15"`) using the remaining 10 sampled voices, with `name` set to each voice's clean display name, `pitch: 0`, `rate: 0`, `defaultPauseMs: 600`, palette `color`, and `"autoPool": true` so the right-hand speaker column always provides 10 ready-to-choose alternative voices beyond the speakers used in the script (and refreshes them cleanly each time the project is opened in ParloCue).
   - For each lecture, add a **heading line** (`"Lecture N: <Title>"`) with `"pauseMs": 5000` (5-second pause after every heading).
   - Add each body paragraph from the lecture transcript as a subsequent line with `"pauseMs": 600` assigned to that lecture's `speakerId`.
3. **Validate & Open:**
   ```bash
   parlocue check "<target_dir>/<project>.parlocue" --json
   ```
   Confirm `"ok": true` in the JSON output. If requested, launch in the desktop app with `parlocue open "<target_dir>/<project>.parlocue"`.
