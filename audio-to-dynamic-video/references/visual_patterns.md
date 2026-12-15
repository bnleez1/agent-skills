# Dynamic Visual Patterns & Design System

All scenes are rendered at `1920x1080` via headless Chromium (`render_slides.py`).
Keep every HTML slide **100% self-contained** (inline CSS + inline SVG, system
sans-serif font stack) so rendering is instant and works completely offline.

## Design Rules for Audio-to-Video Explainers

- **Canvas**: `html, body { margin: 0; padding: 0; width: 100vw; height: 100vh; overflow: hidden; }`
- **Safe Margins**: Keep content at least `72px` from left/right edges, `56px` from top, and **`96px` from the bottom** so the live waveform strip (`44px`) and YouTube scrub bar never overlap text.
- **Persistent Question Banner**: Every slide (except the opening Title Card, if preferred) includes a top pill showing the **Question Being Answered** (e.g., `Q: What originality score am I aiming for?`). For reconstructed off-mic audience questions, use the **Student Q&A** accent badge (`#f59e0b` amber).
- **Chapter Progress Indicator**: Show subtle step/scene progress (`09 / 24` or a thin progress track above the bottom waveform zone) so viewers always feel forward momentum.
- **Typography & Contrast**:
  - Slide title: `48px–58px`, weight `800`, `#f8fafc`
  - Question pill: `22px–26px`, weight `700`
  - Body / chart labels: `>= 26px`, `#cbd5e1` / `#e2e8f0`
  - Conciseness: Max 6–10 words per node/bullet; max 3–5 points per card.
- **Cohesive Palette (Slate Dark Default)**:
  - Canvas background: `radial-gradient(circle at 18% 18%, #1e293b 0%, #0f172a 72%)`
  - Card surface: `rgba(30, 41, 59, 0.90)` with `1.5px solid rgba(148, 163, 184, 0.22)`
  - Primary accent (Sky): `#38bdf8`
  - Secondary accent (Indigo): `#818cf8`
  - Positive / Target (Emerald): `#34d399`
  - Caution / Student Q&A (Amber): `#f59e0b`
  - Alert / Priority #1 (Rose): `#fb7185`

---

## Shared Slide Shell (Copy & Adapt Per Scene)

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; }
  html {
    margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden;
  }
  body {
    margin: 0; width: 100%; height: 100%; overflow: hidden;
    background: radial-gradient(circle at 18% 18%, #1e293b 0%, #0f172a 72%);
    font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
    color: #f8fafc;
    display: flex; flex-direction: column;
    padding: 56px 88px 104px 88px;
  }
  .top-bar {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 28px;
  }
  .q-pill {
    display: inline-flex; align-items: center; gap: 14px;
    background: rgba(56, 189, 248, 0.14);
    border: 1.5px solid rgba(56, 189, 248, 0.45);
    border-radius: 999px; padding: 10px 26px;
    font-size: 24px; font-weight: 700; color: #e0f2fe;
  }
  .q-pill.student {
    background: rgba(245, 158, 11, 0.16);
    border-color: rgba(245, 158, 11, 0.55);
    color: #fef3c7;
  }
  .q-badge {
    background: #38bdf8; color: #0f172a; font-size: 18px; font-weight: 800;
    padding: 4px 12px; border-radius: 999px; text-transform: uppercase;
  }
  .q-pill.student .q-badge { background: #f59e0b; }
  .counter {
    font-size: 22px; font-weight: 700; color: #94a3b8; letter-spacing: 0.08em;
  }
  h1 {
    font-size: 54px; font-weight: 800; margin: 0 0 36px 0;
    letter-spacing: -0.02em; line-height: 1.12;
  }
  .stage {
    flex: 1; display: flex; flex-direction: column; justify-content: center;
  }
  .progress-track {
    position: fixed; left: 88px; right: 88px; bottom: 64px;
    height: 6px; background: rgba(148, 163, 184, 0.2); border-radius: 999px;
    overflow: hidden;
  }
  .progress-fill {
    height: 100%; background: linear-gradient(90deg, #38bdf8, #818cf8);
    border-radius: 999px;
  }
</style>
</head>
<body>
  <div class="top-bar">
    <div class="q-pill">
      <span class="q-badge">Question</span>
      <span>What originality score am I aiming for?</span>
    </div>
    <div class="counter">09 / 24</div>
  </div>
  <h1>Originality Score Targets</h1>
  <div class="stage">
    <!-- Insert chart, diagram, comparison, or timeline here -->
  </div>
  <div class="progress-track"><div class="progress-fill" style="width: 37.5%;"></div></div>
</body>
</html>
```

---

## Visual Pattern Library

### Pattern A: Threshold / Metric Horizontal Bar Chart
Use for percentage targets, score ranges, rubrics, or numeric benchmarks.
- Render horizontal stacked or tiered bars with bold percentage labels (`85–100% Ideal` in `#34d399`, `70–84% Good` in `#38bdf8`, `≤60% Revise First` in `#fb7185`) plus a short action callout next to each bar.

### Pattern B: Color-Coded Priority Triage / Funnel
Use when the speaker explains what to tackle first, second, and last (e.g., Red → Orange/Yellow → Green highlights).
- Show a left-hand **Priority Ladder** (Tier 1 Start Here, Tier 2 Second Pass, Tier 3 Leave Alone) paired with a right-hand **Annotated Example Mockup** highlighting sample lines in matching colors.

### Pattern C: Specificity / Comparison Spectrum
Use when contrasting two related concepts (e.g., Specific Evidence vs. General Original Analysis).
- Render an SVG dual-band or inverted-triangle spectrum with directional arrows (`More Specific / Source-Driven` ↔ `More General / Your Original Voice`) and 2–3 concrete attributes per side.

### Pattern D: Myth vs. Reality / Red-Flag vs. Green-Light Split Card
Use for misconceptions (*"Not accusing you of AI"* vs. *"Detects AI-like patterns"*) or phrases to avoid (*"In other words"* vs. *"Explain & connect"*).
- Two equal side-by-side cards (`display: grid; grid-template-columns: 1fr 1fr; gap: 36px;`), left card with rose border (`#fb7185`) and ✕ badge, right card with emerald border (`#34d399`) and ✓ badge.

### Pattern E: Horizontal Workflow / Process Flowchart
Use for 3–4 sequential steps (e.g., Upload First Draft → Gmail Invite → Shared Drive Folder → Edit Final Draft).
- Flex row of rounded step cards with pill badges (`STEP 1`, `STEP 2`, ...) connected by crisp inline SVG arrows (`#38bdf8`).

### Pattern F: Branching Decision Tree (HTML/SVG or Graphviz DOT)
Use for conditional logic (e.g., *Score ≥ 70%? Yes → Apply Feedback / No → Revise Red Text → Re-check*).
- Provide a `dot` graph in `video_plan.json` (which `render_slides.py` compiles via `dot -Tsvg` and wraps inside the shared slide shell with `question`, `title`, and `subtitle`) or author an inline SVG decision tree.

### Pattern G: Visual Timeline / Milestone Chart
Use for deadlines, multi-week schedules, or project phases.
- Horizontal timeline spine with milestone nodes (date badge above, deliverable card below) and a highlighted window bracket (e.g., *"1-Week Revision Window"*).

### Pattern H: Student Q&A Card (For Off-Mic / Live Questions)
Use whenever an audience member asks a question (especially when the off-mic gap was cut).
- Use `.q-pill.student` with badge `Student Q&A`, display the reconstructed question prominently in a quoted amber-accented callout box, followed by 2–3 crisp answer bullets synced to the speaker's response.
