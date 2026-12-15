#!/usr/bin/env python3
"""Render dynamic 1080p visual slides defined in video_plan.json to PNGs
using headless Chromium (and Graphviz `dot` when a `dot` graph is provided).

Usage:
  python3 render_slides.py --plan video_plan.json --output-dir ./slides
"""

import argparse
import html as html_lib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


DOT_SLIDE_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; }}
  html {{
    margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden;
  }}
  body {{
    margin: 0; width: 100%; height: 100%; overflow: hidden;
    background: radial-gradient(circle at 18% 18%, #1e293b 0%, #0f172a 72%);
    font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
    color: #f8fafc;
    display: flex; flex-direction: column;
    padding: 56px 88px 104px 88px;
  }}
  .top-bar {{
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 24px;
  }}
  .q-pill {{
    display: inline-flex; align-items: center; gap: 14px;
    background: rgba(56, 189, 248, 0.14);
    border: 1.5px solid rgba(56, 189, 248, 0.45);
    border-radius: 999px; padding: 10px 26px;
    font-size: 24px; font-weight: 700; color: #e0f2fe;
  }}
  .q-badge {{
    background: #38bdf8; color: #0f172a; font-size: 18px; font-weight: 800;
    padding: 4px 12px; border-radius: 999px; text-transform: uppercase;
  }}
  .counter {{
    font-size: 22px; font-weight: 700; color: #94a3b8; letter-spacing: 0.08em;
  }}
  .header {{ margin-bottom: 24px; }}
  h1 {{ font-size: 50px; font-weight: 800; margin: 0 0 8px 0; letter-spacing: -0.02em; }}
  .subtitle {{ font-size: 26px; color: #94a3b8; margin: 0; }}
  .diagram {{
    flex: 1; width: 100%; max-height: 68vh;
    display: flex; align-items: center; justify-content: center;
  }}
  .diagram svg {{
    max-width: 100%; max-height: 100%; width: auto; height: auto;
  }}
  .progress-track {{
    position: fixed; left: 88px; right: 88px; bottom: 64px;
    height: 6px; background: rgba(148, 163, 184, 0.2); border-radius: 999px;
    overflow: hidden;
  }}
  .progress-fill {{
    height: 100%; background: linear-gradient(90deg, #38bdf8, #818cf8);
    border-radius: 999px; width: {progress_pct:.1f}%;
  }}
</style>
</head>
<body>
  <div class="top-bar">
    {question_html}
    <div class="counter">{idx:02d} / {total:02d}</div>
  </div>
  <div class="header">
    {title_html}
    {subtitle_html}
  </div>
  <div class="diagram">
    {svg_markup}
  </div>
  <div class="progress-track"><div class="progress-fill"></div></div>
</body>
</html>
"""


def find_browser() -> str:
    for candidate in ("chromium", "google-chrome", "chromium-browser"):
        path = shutil.which(candidate)
        if path:
            return path
    raise RuntimeError("Neither chromium nor google-chrome was found in PATH.")


def render_dot_to_svg(dot_source: str) -> str:
    dot_bin = shutil.which("dot")
    if not dot_bin:
        raise RuntimeError("Graphviz `dot` binary not found in PATH.")
    proc = subprocess.run(
        [dot_bin, "-Tsvg"],
        input=dot_source,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Graphviz dot failed:\n{proc.stderr}")
    svg = proc.stdout
    idx = svg.find("<svg")
    return svg[idx:] if idx != -1 else svg


def build_dot_html(item: dict[str, Any], idx: int, total: int) -> str:
    svg_markup = render_dot_to_svg(item["dot"])
    title = item.get("title", "")
    subtitle = item.get("subtitle", "")
    question = item.get("question", "")
    question_html = (
        f'<div class="q-pill"><span class="q-badge">Question</span>'
        f"<span>{html_lib.escape(question)}</span></div>"
        if question
        else "<div></div>"
    )
    title_html = f"<h1>{html_lib.escape(title)}</h1>" if title else ""
    subtitle_html = f'<p class="subtitle">{html_lib.escape(subtitle)}</p>' if subtitle else ""
    progress_pct = (idx / max(total, 1)) * 100.0
    return DOT_SLIDE_TEMPLATE.format(
        question_html=question_html,
        idx=idx,
        total=total,
        title_html=title_html,
        subtitle_html=subtitle_html,
        svg_markup=svg_markup,
        progress_pct=progress_pct,
    )


def render_html_to_png(
    browser: str,
    html_content: str,
    out_png: Path,
    width: int,
    height: int,
) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "slide.html"
        html_path.write_text(html_content, encoding="utf-8")

        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--virtual-time-budget=3000",
            f"--window-size={width},{height}",
            f"--screenshot={out_png}",
            f"file://{html_path}",
        ]
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if proc.returncode != 0 or not out_png.exists() or out_png.stat().st_size == 0:
            raise RuntimeError(
                f"Chromium screenshot failed for {out_png.name} (rc={proc.returncode}):\n"
                f"{proc.stderr[-1000:]}"
            )


def main() -> int:
    parser = argparse.ArgumentParser(description="Render scenes from video_plan.json to 1080p PNGs.")
    parser.add_argument("--plan", required=True, help="Path to video_plan.json")
    parser.add_argument("--output-dir", required=True, help="Directory for rendered PNGs")
    parser.add_argument("--width", type=int, default=None, help="Override width (default 1920)")
    parser.add_argument("--height", type=int, default=None, help="Override height (default 1080)")
    parser.add_argument("--no-update-plan", action="store_true", help="Do not write `image` paths back to plan")
    args = parser.parse_args()

    plan_path = Path(args.plan).expanduser().resolve()
    if not plan_path.exists():
        print(f"ERROR: Plan not found: {plan_path}", file=sys.stderr)
        return 1

    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    settings = plan.get("settings", {})
    width = args.width or int(settings.get("video_width") or 1920)
    height = args.height or int(settings.get("video_height") or 1080)

    scenes = plan.get("scenes", [])
    if not scenes:
        print("No scenes in video_plan.json; nothing to render.")
        return 0

    out_dir = Path(args.output_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    browser = find_browser()

    rendered = 0
    total = len(scenes)
    for idx, item in enumerate(scenes, start=1):
        item_id = item.get("id") or f"slide_{idx:02d}"
        out_png = out_dir / f"{item_id}.png"

        if item.get("html"):
            html_content = item["html"]
        elif item.get("html_file"):
            html_file = Path(item["html_file"]).expanduser()
            if not html_file.is_absolute():
                html_file = (plan_path.parent / html_file).resolve()
            html_content = html_file.read_text(encoding="utf-8")
        elif item.get("dot"):
            html_content = build_dot_html(item, idx, total)
        elif item.get("image") and Path(item["image"]).exists():
            print(f"[{idx}/{total}] {item_id}: using existing image {item['image']}")
            continue
        else:
            raise RuntimeError(
                f"Scene '{item_id}' must specify `html`, `html_file`, `dot`, or an existing `image`."
            )

        print(f"[{idx}/{total}] Rendering {item_id} ({width}x{height})...")
        render_html_to_png(browser, html_content, out_png, width, height)
        item["image"] = str(out_png)
        rendered += 1

    if not args.no_update_plan:
        plan_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Updated `image` paths in {plan_path}")

    print(f"Rendered {rendered} slide(s) to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
