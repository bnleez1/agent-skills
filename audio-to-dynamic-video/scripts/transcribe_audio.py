#!/usr/bin/env python3
"""Transcribe an audio file with word-level timestamps and analyze dead-space gaps.

Run with uv so faster-whisper uses a compatible PyAV (<16):
  uv run --with faster-whisper --with "av<16" python3 transcribe_audio.py \
    "<input_audio>" --output-dir "<work_dir>" --model small --language en
"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd[:8])} ...\n{proc.stderr[-1500:]}"
        )
    return proc


def probe_audio(path: Path) -> dict[str, Any]:
    proc = run_cmd([
        "ffprobe", "-v", "error",
        "-show_format", "-show_streams",
        "-of", "json", str(path),
    ])
    data = json.loads(proc.stdout)
    fmt = data.get("format", {})
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not a_stream:
        raise RuntimeError(f"No audio stream found in {path}")
    duration = float(fmt.get("duration") or a_stream.get("duration") or 0.0)
    return {
        "path": str(path),
        "duration": round(duration, 3),
        "codec": a_stream.get("codec_name"),
        "sample_rate": int(a_stream.get("sample_rate") or 0),
        "channels": int(a_stream.get("channels") or 1),
        "bit_rate": int(fmt.get("bit_rate") or a_stream.get("bit_rate") or 0),
    }


def fmt_ts(sec: float) -> str:
    mins = int(sec // 60)
    rem = sec - mins * 60
    return f"{mins:02d}:{rem:05.2f}"


def parse_window(spec: str) -> tuple[float, float]:
    parts = spec.split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid --boost-window '{spec}'; expected START:END in seconds.")
    s, e = float(parts[0]), float(parts[1])
    if e <= s:
        raise ValueError(f"Invalid --boost-window '{spec}'; END must be > START.")
    return s, e


def inspect_boosted_windows(
    input_path: Path,
    model: Any,
    language: str | None,
    windows: list[str],
) -> None:
    print("\n=== Boosted Window Inspection ===")
    with tempfile.TemporaryDirectory() as tmpdir:
        for idx, spec in enumerate(windows, start=1):
            s, e = parse_window(spec)
            clip_wav = Path(tmpdir) / f"boost_{idx}.wav"
            run_cmd([
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{s:.3f}", "-t", f"{e - s:.3f}",
                "-i", str(input_path),
                "-af", "loudnorm=I=-14:TP=-1.0:LRA=11",
                "-ar", "16000", "-ac", "1", str(clip_wav),
            ])
            segs, _ = model.transcribe(str(clip_wav), language=language)
            print(f"[{fmt_ts(s)} - {fmt_ts(e)}] ({s:.2f}s -> {e:.2f}s):")
            found = False
            for seg in segs:
                txt = seg.text.strip()
                if txt:
                    found = True
                    print(f"  +{seg.start:5.2f}s..{seg.end:5.2f}s: {txt}")
            if not found:
                print("  (no intelligible speech detected)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Transcribe audio and generate gap analysis.")
    parser.add_argument("input", help="Source audio file path")
    parser.add_argument("--output-dir", required=True, help="Directory for analysis outputs")
    parser.add_argument("--model", default="small", help="Whisper model (tiny, base, small, medium, large-v3)")
    parser.add_argument("--language", default=None, help="ISO language code (e.g. en, es)")
    parser.add_argument("--min-gap", type=float, default=0.85, help="Minimum word gap (sec) to report")
    parser.add_argument(
        "--boost-window",
        action="append",
        default=[],
        help="Optional START:END (sec) window(s) to loudness-boost and re-transcribe for off-mic questions",
    )
    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.output_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print(
            "ERROR: faster-whisper not installed. Run with:\n"
            "  uv run --with faster-whisper --with 'av<16' python3 transcribe_audio.py ...",
            file=sys.stderr,
        )
        return 1

    print(f"[1/4] Probing audio: {input_path.name}")
    meta = probe_audio(input_path)
    print(
        f"      Duration: {fmt_ts(meta['duration'])} ({meta['duration']:.2f}s) | "
        f"{meta['codec']} {meta['sample_rate']}Hz {meta['channels']}ch"
    )

    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    if args.boost_window:
        inspect_boosted_windows(input_path, model, args.language, args.boost_window)

    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = Path(tmpdir) / "audio_16k.wav"
        print("[2/4] Extracting 16kHz mono WAV...")
        run_cmd([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(input_path),
            "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
            str(wav_path),
        ])

        print(f"[3/4] Transcribing with faster-whisper ({args.model}, cpu/int8)...")
        segments_iter, info = model.transcribe(
            str(wav_path),
            language=args.language,
            word_timestamps=True,
            vad_filter=False,
            initial_prompt="Um, uh, like, you know, okay, alright, so.",
        )

        segments: list[dict[str, Any]] = []
        words: list[dict[str, Any]] = []
        wid = 0
        for seg in segments_iter:
            seg_words = []
            for w in seg.words or []:
                entry = {
                    "id": wid,
                    "word": w.word.strip(),
                    "start": round(float(w.start), 3),
                    "end": round(float(w.end), 3),
                    "prob": round(float(w.probability), 3),
                }
                words.append(entry)
                seg_words.append(entry)
                wid += 1
            segments.append({
                "start": round(float(seg.start), 3),
                "end": round(float(seg.end), 3),
                "text": seg.text.strip(),
                "words": seg_words,
            })

    print("[4/4] Computing gaps and writing outputs...")
    gaps: list[dict[str, Any]] = []
    for i in range(len(words) - 1):
        g_start = words[i]["end"]
        g_end = words[i + 1]["start"]
        g_dur = round(g_end - g_start, 3)
        if g_dur >= args.min_gap:
            gaps.append({
                "start": g_start,
                "end": g_end,
                "duration": g_dur,
                "prev_word": words[i]["word"],
                "next_word": words[i + 1]["word"],
            })

    fillers = [
        w for w in words
        if w["word"].lower().strip(".,?!'\"") in {"um", "uh", "uhm", "er", "erm", "ah", "hmm"}
    ]

    analysis = {
        "media": meta,
        "language": info.language,
        "segments": segments,
        "words": words,
        "gaps": gaps,
        "candidate_fillers": fillers,
    }

    analysis_path = out_dir / "analysis.json"
    analysis_path.write_text(json.dumps(analysis, indent=2, ensure_ascii=False), encoding="utf-8")

    clean_lines = [
        f"[{fmt_ts(s['start'])} - {fmt_ts(s['end'])}] ({s['start']:.2f}-{s['end']:.2f}) {s['text']}"
        for s in segments
    ]
    clean_path = out_dir / "transcript_clean.txt"
    clean_path.write_text("\n".join(clean_lines) + "\n", encoding="utf-8")

    gap_lines = [
        f"# Word gaps >= {args.min_gap:.2f}s: {len(gaps)} (total {sum(g['duration'] for g in gaps):.1f}s)"
    ]
    for g in gaps:
        gap_lines.append(
            f"{fmt_ts(g['start'])} ({g['start']:7.2f} -> {g['end']:7.2f}, {g['duration']:5.2f}s) "
            f"\"{g['prev_word']}\" ... \"{g['next_word']}\""
        )
    gaps_path = out_dir / "gaps_report.txt"
    gaps_path.write_text("\n".join(gap_lines) + "\n", encoding="utf-8")

    print(
        f"Done! Language={info.language}, Words={len(words)}, "
        f"Gaps(>={args.min_gap}s)={len(gaps)}, Fillers={len(fillers)}"
    )
    print(f"  Analysis:   {analysis_path}")
    print(f"  Transcript: {clean_path}")
    print(f"  Gaps:       {gaps_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
