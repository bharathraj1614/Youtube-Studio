"""Deterministic final-package QA validator (FFprobe, -14 LUFS, motion, thumbnails, 9 languages)."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

TIER1_LANGUAGES = ["es", "pt", "de", "fr", "ja", "ko", "hi", "ar"]
SRT_TIME_RE = re.compile(r"(\d{2}:\d{2}:\d{2},\d{3})\s+-->\s+(\d{2}:\d{2}:\d{2},\d{3})")


def _srt_to_ms(ts: str) -> int:
    hms, ms = ts.split(",")
    h, m, s = [int(x) for x in hms.split(":")]
    return ((h * 3600) + (m * 60) + s) * 1000 + int(ms)


def probe_media(video_path: Path) -> dict[str, Any]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
        "-of",
        "json",
        str(video_path),
    ]
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    return json.loads(res.stdout)


def measure_lufs(media_path: Path) -> tuple[float, float]:
    """Measure integrated LUFS and true peak dBTP via ffmpeg ebur128."""
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(media_path),
        "-af",
        "ebur128=peak=true",
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    text = res.stderr
    # Parse Summary block at the bottom of ebur128 output
    summary_idx = text.rfind("Summary:")
    tail = text[summary_idx:] if summary_idx != -1 else text[-1200:]
    m_i = re.search(r"I:\s+(-?\d+\.\d+)\s+LUFS", tail)
    m_tp = re.search(r"Peak:\s+(-?\d+\.\d+)\s+dBFS", tail)
    lufs = float(m_i.group(1)) if m_i else -99.0
    tp = float(m_tp.group(1)) if m_tp else 0.0
    return lufs, tp


def sample_frame_motion(video_path: Path, timestamps: list[float]) -> tuple[float, float]:
    """Sample pairs of frames separated by 1.0s to verify active visual motion and non-blank luminance."""
    lums: list[float] = []
    diffs: list[float] = []
    for ts in timestamps:
        imgs = []
        for offset in (0.0, 1.0):
            cmd = [
                "ffmpeg",
                "-v",
                "error",
                "-ss",
                f"{ts + offset:.2f}",
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                "320x180",
                "-",
            ]
            res = subprocess.run(cmd, capture_output=True)
            if len(res.stdout) == 320 * 180 * 3:
                arr = np.frombuffer(res.stdout, dtype=np.uint8).reshape((180, 320, 3)).astype(np.float32)
                imgs.append(arr)
                lums.append(float(arr.mean()))
        if len(imgs) == 2:
            diffs.append(float(np.abs(imgs[1] - imgs[0]).mean()))
    min_lum = min(lums) if lums else 0.0
    avg_diff = float(np.mean(diffs)) if diffs else 0.0
    return min_lum, avg_diff


def validate_srt(srt_path: Path) -> list[str]:
    errors: list[str] = []
    if not srt_path.is_file():
        return [f"Missing subtitle file: {srt_path}"]
    text = srt_path.read_text(encoding="utf-8")
    matches = SRT_TIME_RE.findall(text)
    if len(matches) < 5:
        return [f"Subtitle file {srt_path.name} has too few cues ({len(matches)})"]
    prev_start = -1
    for idx, (s_ts, e_ts) in enumerate(matches):
        s_ms = _srt_to_ms(s_ts)
        e_ms = _srt_to_ms(e_ts)
        if e_ms <= s_ms:
            errors.append(f"{srt_path.name} cue #{idx+1} invalid duration {s_ts} -> {e_ts}")
        if s_ms < prev_start:
            errors.append(f"{srt_path.name} cue #{idx+1} non-monotonic start {s_ts}")
        prev_start = s_ms
    return errors


def validate_package(ep_dir: Path) -> tuple[list[str], dict[str, Any]]:
    errors: list[str] = []
    report: dict[str, Any] = {}

    master_mp4 = ep_dir / "output" / "ep01_master_16x9.mp4"
    sub_mp4 = ep_dir / "output" / "ep01_subtitled_preview_16x9.mp4"
    short_mp4 = ep_dir / "output" / "ep01_hook_short_9x16.mp4"

    for p in (master_mp4, sub_mp4, short_mp4):
        if not p.is_file():
            errors.append(f"Missing rendered video deliverable: {p}")

    if master_mp4.is_file():
        info = probe_media(master_mp4)
        dur = float(info["format"]["duration"])
        v_streams = [s for s in info["streams"] if s["codec_type"] == "video"]
        a_streams = [s for s in info["streams"] if s["codec_type"] == "audio"]
        if not v_streams or not a_streams:
            errors.append("Master MP4 missing video or audio stream")
        else:
            vw, vh = int(v_streams[0]["width"]), int(v_streams[0]["height"])
            if (vw, vh) != (1920, 1080):
                errors.append(f"Master MP4 must be 1920x1080; got {vw}x{vh}")
            if v_streams[0]["r_frame_rate"] not in ("24/1", "24000/1001"):
                errors.append(f"Master MP4 must be 24 FPS; got {v_streams[0]['r_frame_rate']}")
        if not (480.0 <= dur <= 620.0):
            errors.append(f"Master MP4 duration {dur:.1f}s outside 8-10 min target [480, 620]")

        lufs, tp = measure_lufs(master_mp4)
        if not (-14.8 <= lufs <= -13.2):
            errors.append(f"Master MP4 integrated loudness {lufs:.2f} LUFS outside -14.0 ± 0.8 LUFS target")
        if tp > -0.5:
            errors.append(f"Master MP4 true peak {tp:.2f} dBFS exceeds -0.5 dBFS ceiling")

        sample_ts = [max(2.0, dur * f) for f in (0.03, 0.15, 0.30, 0.45, 0.62, 0.78, 0.92)]
        min_lum, avg_motion = sample_frame_motion(master_mp4, sample_ts)
        if min_lum < 4.0:
            errors.append(f"Master MP4 sampled frame nearly black (min luminance={min_lum:.2f})")
        if avg_motion < 0.15:
            errors.append(f"Master MP4 appears static (avg frame delta={avg_motion:.3f})")

        report["master_16x9"] = {"duration_sec": round(dur, 2), "lufs": lufs, "true_peak_dbfs": tp, "avg_motion": round(avg_motion, 3)}

    if short_mp4.is_file():
        s_info = probe_media(short_mp4)
        s_dur = float(s_info["format"]["duration"])
        sv = [s for s in s_info["streams"] if s["codec_type"] == "video"][0]
        if (int(sv["width"]), int(sv["height"])) != (1080, 1920):
            errors.append(f"Hook Short MP4 must be 1080x1920; got {sv['width']}x{sv['height']}")
        if not (25.0 <= s_dur <= 59.5):
            errors.append(f"Hook Short MP4 duration {s_dur:.1f}s must be < 60s")
        s_lufs, _ = measure_lufs(short_mp4)
        if not (-15.0 <= s_lufs <= -13.0):
            errors.append(f"Hook Short loudness {s_lufs:.2f} LUFS out of target range [-15, -13]")
        report["short_9x16"] = {"duration_sec": round(s_dur, 2), "lufs": s_lufs}

    # Check A/B/C Thumbnails
    for v in ("A", "B", "C"):
        t_path = ep_dir / "thumbnails" / f"thumb_{v}.png"
        if not t_path.is_file():
            errors.append(f"Missing thumbnail variant: {t_path}")
        else:
            with Image.open(t_path) as im:
                if im.size not in ((1920, 1080), (1280, 720)):
                    errors.append(f"Thumbnail {v} invalid size {im.size}")
                arr = np.asarray(im.convert("RGB"), dtype=np.float32)
                if float(arr.std()) < 18.0:
                    errors.append(f"Thumbnail {v} contrast too flat (std={arr.std():.1f})")

    if not (ep_dir / "thumbnails" / "glance_test_sheet.png").is_file():
        errors.append("Missing thumbnails/glance_test_sheet.png")

    # Check English + 8 Tier-1 Subtitles
    en_srt = ep_dir / "subtitles" / "en.srt"
    en_vtt = ep_dir / "subtitles" / "en.vtt"
    errors.extend(validate_srt(en_srt))
    if not en_vtt.is_file() or "WEBVTT" not in en_vtt.read_text(encoding="utf-8"):
        errors.append("Missing or invalid subtitles/en.vtt")

    for lang in TIER1_LANGUAGES:
        lang_srt = ep_dir / "localization" / lang / f"subtitles_{lang}.srt"
        lang_meta = ep_dir / "localization" / lang / f"metadata_{lang}.json"
        errors.extend(validate_srt(lang_srt))
        if not lang_meta.is_file():
            errors.append(f"Missing localized metadata JSON for '{lang}'")

    manifest_path = ep_dir / "youtube_upload_manifest.json"
    if not manifest_path.is_file():
        errors.append("Missing youtube_upload_manifest.json")
    else:
        report["manifest_title"] = json.loads(manifest_path.read_text(encoding="utf-8")).get("primary_title")

    return errors, report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate complete Episode Release Package")
    parser.add_argument("episode_dir", type=Path, help="Path to episodes/<ep_slug>")
    args = parser.parse_args(argv)

    errors, report = validate_package(args.episode_dir)
    if errors:
        print(json.dumps({"status": "FAILED", "report": report, "errors": errors}, indent=2))
        return 1

    print(json.dumps({"status": "APPROVED", "report": report}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
