# Video Plan Schema (`video_plan.json`)

`video_plan.json` is the single source of truth shared by `render_slides.py`
and `build_video.py`.

## Complete Example

```json
{
  "version": 1,
  "settings": {
    "target_lufs": -14.0,
    "target_tp": -1.0,
    "target_lra": 11.0,
    "audio_bitrate": "320k",
    "audio_sample_rate": 48000,
    "audio_channels": 2,
    "audio_fade_ms": 15,
    "merge_gap_sec": 0.08,
    "min_keep_sec": 0.12,
    "video_width": 1920,
    "video_height": 1080,
    "video_fps": 30,
    "video_crf": 18,
    "video_preset": "medium",
    "canvas_bg": "#0f172a",
    "waveform_overlay": true,
    "waveform_height": 44,
    "waveform_color": "#38bdf8"
  },
  "cuts": [
    {
      "start": 0.0,
      "end": 401.55,
      "reason": "other",
      "label": "Pre-class casual conversation before addressing students"
    },
    {
      "start": 530.80,
      "end": 591.45,
      "reason": "silence",
      "label": "Waiting ~60s for slow internet & switching to Google Drive"
    },
    {
      "start": 690.50,
      "end": 720.85,
      "reason": "false_start",
      "label": "Searching Google Classroom for the template (~30s)"
    }
  ],
  "scenes": [
    {
      "id": "slide_01_title_roadmap",
      "source_start": 401.55,
      "source_end": 448.30,
      "fade_in": 0.4,
      "fade_out": 0.3,
      "question": "What do we need to accomplish this week?",
      "description": "Title Card & 4-Step Session Roadmap",
      "html": "<!DOCTYPE html><html>...</html>",
      "image": "/path/to/work_dir/slides/slide_01_title_roadmap.png"
    },
    {
      "id": "slide_02_decision_tree",
      "source_start": 1647.00,
      "source_end": 1717.00,
      "fade_in": 0.3,
      "fade_out": 0.3,
      "question": "Should I fix originality or detailed feedback first?",
      "description": "Branching Revision Decision Tree",
      "title": "Which Revision Path Should You Follow?",
      "subtitle": "Check your originality score first",
      "dot": "digraph G { ... }"
    }
  ]
}
```

## Field Reference

### `settings` (all keys optional with YouTube-ready defaults)

| Field | Type | Default | Notes |
| :--- | :--- | :--- | :--- |
| `target_lufs` | float | `-14.0` | Integrated loudness target (EBU R128 2-pass `loudnorm`). Set `null` to skip normalization. |
| `target_tp` | float | `-1.0` | True peak ceiling in dBTP. |
| `target_lra` | float | `11.0` | Loudness range target in LU. |
| `audio_bitrate` | string | `"320k"` | AAC-LC output bitrate. |
| `audio_sample_rate` | int | `48000` | Audio sample rate in Hz (YouTube standard: `48000`). |
| `audio_channels` | int | `2` | Output channels (`2` = stereo; mono inputs are upmixed cleanly to balanced L/R). |
| `audio_fade_ms` | number | `15` | Micro fade-in/out (ms) on every cut edge to prevent clicks/pops. |
| `merge_gap_sec` | number | `0.08` | Cuts separated by less than this gap are merged. |
| `min_keep_sec` | number | `0.12` | Keep-segments shorter than this are absorbed into adjacent cuts. |
| `video_width` | int | `1920` | Output video width (`1920` for 1080p YouTube). |
| `video_height` | int | `1080` | Output video height (`1080` for 1080p YouTube). |
| `video_fps` | number | `30` | Output frame rate (`30` recommended). |
| `video_crf` | int | `18` | H.264 CRF quality (`18–22` recommended; lower = higher quality). |
| `video_preset` | string | `"medium"` | x264 preset (`fast`, `medium`, `slow`). |
| `canvas_bg` | string | `"#0f172a"` | Base canvas color behind scenes. |
| `waveform_overlay` | bool | `true` | Draws a subtle live audio-reactive waveform bar along the bottom edge. |
| `waveform_height` | int | `44` | Height (px) of the bottom waveform strip. |
| `waveform_color` | string | `"#38bdf8"` | Hex color of the live waveform trace. |

### `cuts` (array of objects)

All timestamps are in **source audio seconds** (from `analysis.json` / `transcript_clean.txt`).

- `start` (float, required): Cut start time in seconds.
- `end` (float, required): Cut end time in seconds (`end > start`).
- `reason` (string, required): `"silence"`, `"filler"`, `"false_start"`, `"repetition"`, or `"other"`.
- `label` (string, optional): Short human-readable description shown during review.

> **Tip for dead space**: For a word gap `s -> e` (`>= 0.85s`), cut `s + 0.16` to `e - 0.16` so `~0.32s` of natural breath room remains.

### `scenes` (array of objects, required)

Scenes should cover the entire kept timeline continuously (no blank gaps).

- `id` (string, required): Unique identifier (used as filename `<id>.png`).
- `source_start` / `source_end` (float): Recommended. Source-audio timestamps automatically mapped onto the post-cut cleaned timeline.
- `cleaned_start` / `cleaned_end` (float): Alternative if specifying post-cut timestamps directly.
- `fade_in` / `fade_out` (float, default `0.3`): Alpha fade duration in seconds.
- `question` (string, optional): The explicit or implicit question answered during this scene (shown in the review summary and rendered in the slide's top banner).
- `description` (string, optional): Human-readable visual description shown during review.
- `html` (string, optional): Complete self-contained 1920x1080 HTML document.
- `html_file` (string, optional): Path to an external `.html` file.
- `dot` (string, optional): Graphviz DOT source (`digraph G { ... }`), automatically wrapped in a styled slide frame with `question`, `title`, and `subtitle`.
- `title` / `subtitle` (string, optional): Used with `dot` slides.
- `image` (string, optional): Path to the rendered PNG (populated automatically by `render_slides.py`).
