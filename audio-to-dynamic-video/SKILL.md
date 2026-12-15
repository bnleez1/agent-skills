---
name: audio-to-dynamic-video
description: >-
  Convert raw audio recordings (lectures, class briefings, podcasts, voice
  memos) into polished, YouTube-ready dynamic 1080p videos. Automatically
  trims pre-talk chatter, finds a logical conclusion, removes dead space and
  tech-loading pauses, surfaces on-screen questions being answered (including
  off-mic student Q&A), renders dynamic HTML/SVG charts, diagrams, and text
  callouts with zero blank screens, exports 1080p H.264 MP4 with 320 kbps
  stereo AAC audio normalized to -14 LUFS, and generates YouTube show notes
  with exact post-cut chapters and Q&A timestamps. Use whenever the user asks
  to turn an audio file into a dynamic video, YouTube lecture video, or visual
  explainer with charts, text, Q&A, and show notes.
---

# Audio-to-Dynamic-Video Skill

Transform a raw audio file (`.m4a`, `.mp3`, `.wav`, `.ogg`, etc.) into a
tightly edited, visually dynamic 1080p YouTube video featuring charts, diagrams,
text callouts, on-screen questions being answered, a subtle audio waveform bar,
and broadcast/YouTube-standard audio (`320 kbps` AAC, `-14 LUFS`).

## Core Principles

1. **Review-First Pipeline**: Always transcribe, build the cut + visual plan,
   run `--dry-run`, and present the summary table for user approval before
   rendering PNGs or encoding video (unless the user explicitly asks for a
   single-pass automatic render).
2. **Logical Framing**: Strip pre-talk casual chatter before the speaker
   addresses the audience, and end cleanly at the speaker's logical conclusion
   (removing trailing silence or stray post-talk noise).
3. **Aggressive Dead-Space & Tech-Delay Removal**: Cut long loading delays
   (e.g., slow internet, searching for files/links), false starts, and mid-talk
   dead space (`>= 0.85s`), leaving a natural `~0.28s–0.32s` breath gap with
   `15 ms` micro-fades so cuts never click or sound rushed.
4. **Zero Blank Screens & Question-Driven Visuals**: Cover 100% of the cleaned
   timeline with crisp 1080p HTML/SVG visual scenes (charts, flowcharts,
   timelines, checklists, comparison cards). Every scene should display a
   persistent **"Question Being Answered"** banner at the top. When a student or
   audience member asks an off-mic/inaudible question, cut the dead gap and
   display a **Student Q&A Card** reconstructing the question from the speaker's
   answer.
5. **YouTube-Ready Delivery**: Default export is `1920x1080` (`16:9`), `30 fps`,
   H.264 (`libx264`, High profile, `yuv420p`, `-movflags +faststart`), with
   **48 kHz stereo AAC-LC at `320 kbps`** and **2-pass EBU R128 loudness
   normalization to `-14 LUFS`** (`TP=-1.0 dBTP`, `LRA=11`).

---

## Step-by-Step Workflow

### Step 1: Transcribe & Analyze Audio

Run [transcribe_audio.py](./scripts/transcribe_audio.py) via `uv` with
`faster-whisper` and **`av<16`** (required to avoid PyAV `metadata_errors`
incompatibility with `faster-whisper`):

```bash
uv run --with faster-whisper --with "av<16" python3 \
  ./audio-to-dynamic-video/scripts/transcribe_audio.py \
  "<input_audio_path>" \
  --output-dir "<work_dir>" \
  --model small \
  --language en
```

Key flags:
- `--model`: `tiny`, `base`, `small` (default), `medium`, or `large-v3`
- `--language`: ISO code (e.g., `en`, `es`) to skip auto-detection
- `--min-gap`: minimum word-to-word gap in seconds to flag in the gap report (default `0.85`)
- `--boost-window START:END`: optional repeatable flag to loudness-boost and
  re-transcribe quiet gaps (useful for verifying whether a long pause contains
  an off-mic student question)

Outputs in `<work_dir>`:
- `analysis.json` — media metadata, segments, word-level timestamps, and gaps.
- `transcript_clean.txt` — compact `[MM:SS.ss - MM:SS.ss] (sec-sec) text`
  transcript for fast full-talk reading.
- `gaps_report.txt` — sorted list of all word gaps `>= min-gap` with adjacent
  words for exact cut placement.

---

### Step 2: Inspect Transcript & Build `video_plan.json`

Read `<work_dir>/transcript_clean.txt` and `<work_dir>/gaps_report.txt`. Consult
[video_plan_schema.md](./references/video_plan_schema.md) for the exact schema,
then write `<work_dir>/video_plan.json`:

1. **Identify Logical Start & End**:
   - Cut all pre-talk chatter (`0.0 -> logical_start`, `reason: "other"`).
   - Cut trailing dead space after the logical conclusion (`logical_end -> duration`, `reason: "other"`).
2. **Identify Major Tech Delays & False Starts**:
   - Cut slow-internet waits, screen-navigation fumbling, and aborted takes
     (`reason: "false_start"` or `"silence"`).
   - If a long gap occurs right after *"Any questions? Yes..."*, check it with
     `--boost-window`. If the audience voice is off-mic/inaudible, cut the dead
     gap and plan a **Student Q&A Card** synced to the speaker's answer.
3. **Trim Mid-Talk Dead Space**:
   - For every remaining word gap `>= 0.85s` inside the talk, cut from
     `gap_start + 0.16` to `gap_end - 0.16` (leaving `0.32s` natural breath
     room).
4. **Cut Clean Non-Lexical Fillers (Optional)**:
   - Cut isolated `um`, `uh`, `uhm`, `er`, `ah`, `hmm` (`>= 0.12s`) when clean.
5. **Design Continuous Dynamic Visual Scenes (`scenes` array)**:
   - Divide the talk into logical beats (typically 20–75 seconds per scene,
     zero uncovered gaps from start to end).
   - Pair every scene with the **specific question being answered** and choose
     the best visual format from [visual_patterns.md](./references/visual_patterns.md):
     - **Title & Session Roadmap** (opening)
     - **Metric / Threshold Bar Charts & Gauges** (percentages, scores, targets)
     - **Color-Coded Priority Triage / Funnels** (severity tiers, review order)
     - **Specificity / Comparison Spectrums** (contrasting concepts)
     - **Flowcharts & Branching Decision Trees** (workflows, if/then paths)
     - **Visual Timelines / Gantt Charts** (deadlines, milestones)
     - **Myth vs. Reality / Red-Flag vs. Green-Light Cards** (misconceptions, do/don't)
     - **Student Q&A Cards** (reconstructed off-mic questions + concise answers)
     - **Closing Summary / Action Card** (final takeaways)
   - Specify `source_start` and `source_end` in original audio seconds;
     `build_video.py` maps them automatically onto the post-cut timeline.

---

### Step 3: Dry-Run & User Approval

Validate the plan without encoding:

```bash
python3 ./audio-to-dynamic-video/scripts/build_video.py \
  --input "<input_audio_path>" \
  --plan "<work_dir>/video_plan.json" \
  --output "<output_mp4_path>" \
  --dry-run
```

Present a concise review summary to the user:
- **Time savings**: original duration -> cleaned duration (`%` removed).
- **Logical start & conclusion**: exact timestamps and quoted boundaries.
- **Cut breakdown**: counts by reason + major tech-delay/false-start cuts.
- **Storyboard table**: cleaned timestamps, visual/chart type, and question
  being answered for every scene.
- **Export specs**: resolution, FPS, audio bitrate (`320 kbps`), loudness
  (`-14 LUFS`), and output path.

Wait for user approval or adjustments before proceeding to Step 4.

---

### Step 4: Author & Render Visual Slides

Author self-contained HTML/CSS/SVG (or Graphviz DOT) for each scene following
[visual_patterns.md](./references/visual_patterns.md) (consistent palette,
`>= 28px` body text, safe margins, persistent question banner + chapter progress
bar, leaving `64px` clear at the bottom if the live waveform overlay is
enabled).

Render all slides to `1920x1080` PNGs:

```bash
python3 ./audio-to-dynamic-video/scripts/render_slides.py \
  --plan "<work_dir>/video_plan.json" \
  --output-dir "<work_dir>/slides"
```

Spot-check key chart/diagram PNGs with `read_file` to verify typography,
alignment, and contrast before encoding.

---

### Step 5: Encode & Verify Final YouTube Video

Run [build_video.py](./scripts/build_video.py) to cut and micro-fade the audio,
apply **2-pass EBU R128 loudness normalization (`-14 LUFS`)**, composite all
1080p scenes with smooth crossfades and optional animated audio waveform, and
verify both `ffprobe` streams and measured integrated loudness:

```bash
python3 ./audio-to-dynamic-video/scripts/build_video.py \
  --input "<input_audio_path>" \
  --plan "<work_dir>/video_plan.json" \
  --output "<output_mp4_path>"
```

Confirm before reporting completion:
- Exit code `0` and `ffprobe` confirms `1920x1080`, `h264`, `yuv420p`, `30 fps`,
  `aac`, `48000 Hz`, `2 channels (stereo)`, `~320 kbps`.
- Measured integrated loudness is within `±0.5 LU` of the target (`-14.0 LUFS`).
- Final duration matches the dry-run estimate.

### Step 6: Generate YouTube Show Notes & Chapters

`build_video.py` automatically writes a post-cut timestamp scaffold
(`<output_stem>_chapters.txt`) alongside the MP4. Use it (together with the
transcript and `video_plan.json`) to create a polished, ready-to-paste
`<output_stem>_ShowNotes.md` next to the video containing:
- **Suggested YouTube Title & Description** (concise 1–2 paragraph overview)
- **Key Deadlines / Takeaways at a Glance** (scannable bullets)
- **YouTube Chapters** (`00:00`, `MM:SS` format using the exact verified
  post-cut timestamps so YouTube auto-generates clickable chapters)
- **Questions Answered in This Video** (numbered index of all on-screen
  questions and reconstructed Student Q&A with timestamps)

Report the video path, show notes path, file size, duration, and verified audio
specs to the user.
