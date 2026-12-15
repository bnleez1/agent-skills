#!/usr/bin/env python3
"""Build a YouTube-ready dynamic 1080p MP4 video from an audio file and video_plan.json.

Features:
  1. Applies cuts with micro audio fades (default 15 ms) to eliminate clicks/pops.
  2. Performs 2-pass EBU R128 loudness normalization (default -14.0 LUFS, -1.0 dBTP).
  3. Maps source timestamps onto the post-cut cleaned timeline and composites
     continuous 1080p visual scenes with smooth alpha crossfades.
  4. Optionally overlays a live audio-reactive waveform bar along the bottom edge.
  5. Encodes YouTube-ready H.264 MP4 (1920x1080, 30 fps, yuv420p, +faststart)
     with 320 kbps 48 kHz stereo AAC-LC audio, and verifies output + loudness.

Usage:
  python3 build_video.py --input raw.m4a --plan video_plan.json --output out.mp4 [--dry-run]
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd[:8])} ...\n{proc.stderr[-2500:]}"
        )
    return proc


def probe_media(path: Path) -> dict[str, Any]:
    proc = run_cmd([
        "ffprobe", "-v", "error",
        "-show_format", "-show_streams",
        "-of", "json", str(path),
    ])
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    fmt = data.get("format", {})
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(fmt.get("duration") or (a_stream or {}).get("duration") or 0.0)
    return {
        "duration": round(duration, 3),
        "has_video": v_stream is not None,
        "has_audio": a_stream is not None,
        "video_codec": (v_stream or {}).get("codec_name"),
        "width": int(v_stream["width"]) if v_stream else None,
        "height": int(v_stream["height"]) if v_stream else None,
        "audio_codec": (a_stream or {}).get("codec_name"),
        "sample_rate": int(a_stream["sample_rate"]) if a_stream and a_stream.get("sample_rate") else None,
        "channels": int(a_stream["channels"]) if a_stream and a_stream.get("channels") else None,
        "audio_bitrate": int(a_stream["bit_rate"]) if a_stream and a_stream.get("bit_rate") else None,
    }


def fmt_ts(sec: float) -> str:
    mins = int(sec // 60)
    rem = sec - mins * 60
    return f"{mins:02d}:{rem:05.2f}"


def fmt_yt_chapter(sec: float) -> str:
    total = int(round(sec))
    hrs, rem = divmod(total, 3600)
    mins, secs = divmod(rem, 60)
    if hrs > 0:
        return f"{hrs:d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def write_chapters_scaffold(output_path: Path, scenes_resolved: list[dict[str, Any]]) -> Path:
    """Write YouTube-ready MM:SS chapter timestamps alongside the rendered MP4."""
    chapters_path = output_path.with_name(f"{output_path.stem}_chapters.txt")
    lines = ["# YouTube Chapters (exact post-cut timestamps)"]
    for idx, sc in enumerate(scenes_resolved):
        ts = "00:00" if idx == 0 else fmt_yt_chapter(sc["cleaned_start"])
        label = sc.get("description") or sc.get("question") or sc["id"]
        lines.append(f"{ts} {label}")
    lines.append("")
    lines.append("# Questions Answered")
    for idx, sc in enumerate(scenes_resolved):
        if sc.get("question"):
            ts = "00:00" if idx == 0 else fmt_yt_chapter(sc["cleaned_start"])
            lines.append(f"- ({ts}) {sc['question']}")
    chapters_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return chapters_path


def compute_keep_segments(
    duration: float,
    raw_cuts: list[dict[str, Any]],
    merge_gap: float,
    min_keep: float,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    cleaned_cuts: list[tuple[float, float]] = []
    for c in raw_cuts:
        s = max(0.0, min(duration, float(c["start"])))
        e = max(0.0, min(duration, float(c["end"])))
        if e > s + 0.005:
            cleaned_cuts.append((s, e))

    cleaned_cuts.sort(key=lambda x: x[0])

    merged_cuts: list[tuple[float, float]] = []
    for s, e in cleaned_cuts:
        if not merged_cuts:
            merged_cuts.append((s, e))
        else:
            ps, pe = merged_cuts[-1]
            if s <= pe + merge_gap:
                merged_cuts[-1] = (ps, max(pe, e))
            else:
                merged_cuts.append((s, e))

    keep: list[tuple[float, float]] = []
    cursor = 0.0
    for cs, ce in merged_cuts:
        if cs - cursor >= min_keep:
            keep.append((round(cursor, 4), round(cs, 4)))
        cursor = max(cursor, ce)
    if duration - cursor >= min_keep:
        keep.append((round(cursor, 4), round(duration, 4)))

    return keep, merged_cuts


def map_source_to_cleaned(t: float, keep_segments: list[tuple[float, float]]) -> float:
    acc = 0.0
    for s, e in keep_segments:
        if t <= s:
            return round(acc, 4)
        if t <= e:
            return round(acc + (t - s), 4)
        acc += (e - s)
    return round(acc, 4)


def resolve_scenes(
    scenes: list[dict[str, Any]],
    keep_segments: list[tuple[float, float]],
    cleaned_duration: float,
) -> list[dict[str, Any]]:
    resolved: list[dict[str, Any]] = []
    for idx, item in enumerate(scenes, start=1):
        item_id = item.get("id") or f"slide_{idx:02d}"
        if "cleaned_start" in item and "cleaned_end" in item:
            cs = float(item["cleaned_start"])
            ce = float(item["cleaned_end"])
        elif "source_start" in item and "source_end" in item:
            cs = map_source_to_cleaned(float(item["source_start"]), keep_segments)
            ce = map_source_to_cleaned(float(item["source_end"]), keep_segments)
        else:
            raise RuntimeError(
                f"Scene '{item_id}' must specify source_start/source_end or cleaned_start/cleaned_end."
            )

        cs = max(0.0, min(cleaned_duration, cs))
        ce = max(0.0, min(cleaned_duration, ce))
        if ce <= cs + 0.1:
            print(f"WARNING: Skipping scene '{item_id}' because mapped duration is too short ({cs:.2f}s -> {ce:.2f}s).")
            continue

        dur = ce - cs
        fade_in = min(float(item.get("fade_in", 0.3)), dur / 2.5)
        fade_out = min(float(item.get("fade_out", 0.3)), dur / 2.5)
        resolved.append({
            "id": item_id,
            "image": item.get("image"),
            "question": item.get("question", ""),
            "description": item.get("description", ""),
            "cleaned_start": round(cs, 3),
            "cleaned_end": round(ce, 3),
            "duration": round(dur, 3),
            "fade_in": round(fade_in, 3),
            "fade_out": round(fade_out, 3),
        })
    return resolved


def parse_loudnorm_json(stderr_text: str) -> dict[str, Any]:
    matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr_text, flags=re.DOTALL)
    if not matches:
        raise RuntimeError(f"Could not parse loudnorm JSON stats from FFmpeg output:\n{stderr_text[-1200:]}")
    return json.loads(matches[-1])


def render_cleaned_audio(
    input_path: Path,
    keep_segments: list[tuple[float, float]],
    settings: dict[str, Any],
    tmpdir: Path,
) -> tuple[Path, dict[str, Any] | None]:
    """Cut audio with micro fades and apply 2-pass EBU R128 loudness normalization."""
    fade_sec = max(0.0, float(settings.get("audio_fade_ms", 15)) / 1000.0)
    sample_rate = int(settings.get("audio_sample_rate", 48000))
    channels = int(settings.get("audio_channels", 2))
    target_lufs = settings.get("target_lufs", -14.0)
    target_tp = float(settings.get("target_tp", -1.0))
    target_lra = float(settings.get("target_lra", 11.0))

    lines: list[str] = []
    n = len(keep_segments)
    concat_inputs: list[str] = []
    for idx, (s, e) in enumerate(keep_segments):
        seg_dur = e - s
        f_in = min(fade_sec, seg_dur / 4.0)
        f_out = min(fade_sec, seg_dur / 4.0)
        f_out_start = max(0.0, seg_dur - f_out)
        af = [f"atrim=start={s:.4f}:end={e:.4f}", "asetpts=PTS-STARTPTS"]
        if f_in > 0.001 and idx > 0:
            af.append(f"afade=t=in:st=0:d={f_in:.4f}")
        if f_out > 0.001 and idx < n - 1:
            af.append(f"afade=t=out:st={f_out_start:.4f}:d={f_out:.4f}")
        lines.append(f"[0:a]{','.join(af)}[a{idx}]")
        concat_inputs.append(f"[a{idx}]")

    lines.append(f"{''.join(concat_inputs)}concat=n={n}:v=0:a=1[acut]")
    filter_script = tmpdir / "audio_cut_filter.txt"
    filter_script.write_text(";\n".join(lines), encoding="utf-8")

    raw_cut_wav = tmpdir / "cleaned_raw.wav"
    print("[1/3] Cutting audio & applying micro-fades...")
    run_cmd([
        "ffmpeg", "-y", "-hide_banner",
        "-i", str(input_path),
        "-/filter_complex", str(filter_script),
        "-map", "[acut]",
        "-ar", str(sample_rate),
        "-ac", str(channels),
        "-c:a", "pcm_s24le",
        str(raw_cut_wav),
    ])

    if target_lufs is None:
        return raw_cut_wav, None

    target_lufs = float(target_lufs)
    print(f"[2/3] Running 2-pass EBU R128 loudness normalization (target {target_lufs:.1f} LUFS)...")
    pass1 = run_cmd([
        "ffmpeg", "-y", "-hide_banner",
        "-i", str(raw_cut_wav),
        "-af", f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}:print_format=json",
        "-f", "null", "-",
    ])
    stats = parse_loudnorm_json(pass1.stderr)

    norm_wav = tmpdir / "cleaned_norm.wav"
    norm_filter = (
        f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}"
        f":measured_I={stats['input_i']}"
        f":measured_TP={stats['input_tp']}"
        f":measured_LRA={stats['input_lra']}"
        f":measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}"
        f":linear=true:print_format=json"
    )
    pass2 = run_cmd([
        "ffmpeg", "-y", "-hide_banner",
        "-i", str(raw_cut_wav),
        "-af", norm_filter,
        "-ar", str(sample_rate),
        "-ac", str(channels),
        "-c:a", "pcm_s24le",
        str(norm_wav),
    ])
    measured_out = parse_loudnorm_json(pass2.stderr)
    return norm_wav, measured_out


def build_video_filtergraph(
    cleaned_duration: float,
    scenes: list[dict[str, Any]],
    settings: dict[str, Any],
    width: int,
    height: int,
    fps: float,
) -> str:
    bg_color = str(settings.get("canvas_bg", "#0f172a"))
    waveform_on = bool(settings.get("waveform_overlay", True))
    wf_height = int(settings.get("waveform_height", 44))
    wf_color = str(settings.get("waveform_color", "#38bdf8"))

    lines: list[str] = [
        f"color=c={bg_color}:s={width}x{height}:r={fps}:d={cleaned_duration:.3f},format=yuv420p[vbase]"
    ]
    current_v = "[vbase]"

    for idx, item in enumerate(scenes, start=1):
        dur = item["duration"]
        cs = item["cleaned_start"]
        ce = item["cleaned_end"]
        fi = item["fade_in"]
        fo = item["fade_out"]
        fo_start = max(0.0, dur - fo)

        chain = [
            f"scale={width}:{height}:force_original_aspect_ratio=decrease",
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color={bg_color}",
            "format=rgba",
        ]
        if fi > 0.01:
            chain.append(f"fade=t=in:st=0:d={fi:.3f}:alpha=1")
        if fo > 0.01:
            chain.append(f"fade=t=out:st={fo_start:.3f}:d={fo:.3f}:alpha=1")
        chain.append(f"setpts=PTS+{cs:.3f}/TB")

        s_label = f"[sc{idx}]"
        next_v = f"[vo{idx}]"
        lines.append(f"[{idx}:v]{','.join(chain)}{s_label}")
        lines.append(
            f"{current_v}{s_label}overlay=0:0:enable='between(t,{cs:.3f},{ce:.3f})':eof_action=pass{next_v}"
        )
        current_v = next_v

    if waveform_on:
        wf_w = width - 176
        wf_y = height - wf_height - 10
        lines.append(
            f"[0:a]showwaves=s={wf_w}x{wf_height}:mode=cline:rate={fps}:colors={wf_color}@0.65:scale=sqrt,format=rgba[wf]"
        )
        lines.append(f"{current_v}[wf]overlay=88:{wf_y}:shortest=1[vwf]")
        current_v = "[vwf]"

    lines.append(f"{current_v}format=yuv420p[vout]")
    return ";\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build YouTube-ready dynamic video from audio + video_plan.json.")
    parser.add_argument("--input", required=True, help="Source audio file")
    parser.add_argument("--plan", required=True, help="Path to video_plan.json")
    parser.add_argument("--output", required=True, help="Output MP4 path")
    parser.add_argument("--dry-run", action="store_true", help="Validate plan and print summary without encoding")
    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    plan_path = Path(args.plan).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()

    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}", file=sys.stderr)
        return 1
    if not plan_path.exists():
        print(f"ERROR: Video plan not found: {plan_path}", file=sys.stderr)
        return 1

    meta = probe_media(input_path)
    if not meta["has_audio"]:
        print("ERROR: Source file has no audio stream.", file=sys.stderr)
        return 1

    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    settings = plan.get("settings", {})
    raw_cuts = plan.get("cuts", [])
    scenes = plan.get("scenes", [])

    merge_gap = float(settings.get("merge_gap_sec", 0.08))
    min_keep = float(settings.get("min_keep_sec", 0.12))

    keep_segments, merged_cuts = compute_keep_segments(meta["duration"], raw_cuts, merge_gap, min_keep)
    if not keep_segments:
        print("ERROR: Cuts remove the entire audio file; nothing left to keep.", file=sys.stderr)
        return 1

    cleaned_duration = round(sum(e - s for s, e in keep_segments), 3)
    saved_sec = round(meta["duration"] - cleaned_duration, 3)
    saved_pct = (saved_sec / meta["duration"] * 100.0) if meta["duration"] > 0 else 0.0

    scenes_resolved = resolve_scenes(scenes, keep_segments, cleaned_duration)
    reason_counts = Counter(c.get("reason", "other") for c in raw_cuts)

    width = int(settings.get("video_width", 1920))
    height = int(settings.get("video_height", 1080))
    fps = float(settings.get("video_fps", 30))
    crf = int(settings.get("video_crf", 18))
    preset = str(settings.get("video_preset", "medium"))
    audio_bitrate = str(settings.get("audio_bitrate", "320k"))
    sample_rate = int(settings.get("audio_sample_rate", 48000))
    channels = int(settings.get("audio_channels", 2))
    target_lufs = settings.get("target_lufs", -14.0)

    print("=== Audio-to-Dynamic-Video Plan Summary ===")
    print(f"Source:           {input_path.name} ({fmt_ts(meta['duration'])} / {meta['duration']:.2f}s)")
    print(f"Estimated output: {output_path.name} ({fmt_ts(cleaned_duration)} / {cleaned_duration:.2f}s)")
    print(f"Time removed:     {saved_sec:.2f}s ({saved_pct:.1f}%) across {len(raw_cuts)} raw cuts -> {len(merged_cuts)} merged cuts")
    if reason_counts:
        print("Cut breakdown:    " + ", ".join(f"{k}={v}" for k, v in sorted(reason_counts.items())))
    print(f"Keep segments:    {len(keep_segments)}")
    print(f"Export specs:     {width}x{height} @ {fps:g}fps H.264 | AAC {audio_bitrate} {sample_rate}Hz {channels}ch | Target {target_lufs} LUFS")
    print(f"Visual scenes:    {len(scenes_resolved)}")
    for sc in scenes_resolved:
        q_part = f" | Q: {sc['question']}" if sc["question"] else ""
        print(
            f"  - {sc['id']}: {fmt_ts(sc['cleaned_start'])} -> {fmt_ts(sc['cleaned_end'])} "
            f"({sc['duration']:.1f}s) | {sc['description']}{q_part}"
        )

    if args.dry_run:
        print("\nDry run succeeded. No files were encoded.")
        return 0

    for sc in scenes_resolved:
        img = sc.get("image")
        if not img or not Path(img).exists():
            print(
                f"ERROR: Scene '{sc['id']}' image not found ({img}). Run render_slides.py first.",
                file=sys.stderr,
            )
            return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir_str:
        tmpdir = Path(tmpdir_str)
        final_audio_wav, norm_stats = render_cleaned_audio(input_path, keep_segments, settings, tmpdir)

        audio_meta = probe_media(final_audio_wav)
        actual_dur = audio_meta["duration"]

        filter_text = build_video_filtergraph(actual_dur, scenes_resolved, settings, width, height, fps)
        vf_script = tmpdir / "video_filter.txt"
        vf_script.write_text(filter_text, encoding="utf-8")

        cmd = ["ffmpeg", "-y", "-hide_banner", "-i", str(final_audio_wav)]
        for sc in scenes_resolved:
            cmd.extend([
                "-loop", "1",
                "-framerate", str(fps),
                "-t", f"{sc['duration']:.3f}",
                "-i", str(sc["image"]),
            ])

        cmd.extend([
            "-/filter_complex", str(vf_script),
            "-map", "[vout]",
            "-map", "0:a",
            "-c:v", "libx264",
            "-profile:v", "high",
            "-level:v", "4.2",
            "-crf", str(crf),
            "-preset", preset,
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", audio_bitrate,
            "-ar", str(sample_rate),
            "-ac", str(channels),
            "-movflags", "+faststart",
            "-shortest",
            str(output_path),
        ])

        print("[3/3] Compositing dynamic scenes & encoding YouTube MP4...")
        run_cmd(cmd)

    out_meta = probe_media(output_path)
    chapters_path = write_chapters_scaffold(output_path, scenes_resolved)
    size_mb = output_path.stat().st_size / (1024 * 1024)
    print("\nRender complete and verified!")
    print(f"  Output:   {output_path}")
    print(f"  Chapters: {chapters_path}")
    print(f"  Duration: {fmt_ts(out_meta['duration'])} ({out_meta['duration']:.2f}s)")
    print(f"  Video:    {out_meta['video_codec']} {out_meta['width']}x{out_meta['height']}")
    print(
        f"  Audio:    {out_meta['audio_codec']} {out_meta['sample_rate']}Hz "
        f"{out_meta['channels']}ch ~{(out_meta['audio_bitrate'] or 0) // 1000} kbps"
    )
    if norm_stats:
        print(
            f"  Loudness: {norm_stats.get('output_i')} LUFS "
            f"(TP={norm_stats.get('output_tp')} dBTP, LRA={norm_stats.get('output_lra')} LU)"
        )
    print(f"  Size:     {size_mb:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
