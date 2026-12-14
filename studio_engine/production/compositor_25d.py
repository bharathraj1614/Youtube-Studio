"""Tactile 2.5D Editorial Cinema Compositor (24 FPS camera parallax + 12 FPS on-twos rigs + Pixar Color Script)."""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from studio_engine.production.visual_modes_renderer import MODE_RENDERERS, render_mode_overlay_bgra


def _load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def _hex_to_rgb_vec(hx: str) -> np.ndarray:
    h = hx.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32)


def _prepare_overscan_plate(
    plate_path: Path | None,
    target_w: int,
    target_h: int,
    dominant_hex: str,
    secondary_hex: str,
    brightness: float = 0.74,
) -> np.ndarray:
    """Load and overscan (1.14x) an editorial or Stylized-3D plate for smooth 24 FPS camera drift/zoom."""
    ow, oh = int(target_w * 1.14), int(target_h * 1.14)
    if plate_path and plate_path.is_file():
        with Image.open(plate_path) as im:
            rgb = im.convert("RGB")
            src_w, src_h = rgb.size
            scale = max(ow / src_w, oh / src_h)
            nw, nh = int(math.ceil(src_w * scale)), int(math.ceil(src_h * scale))
            resized = rgb.resize((nw, nh), Image.Resampling.LANCZOS)
            left = max(0, (nw - ow) // 2)
            top = max(0, (nh - oh) // 2)
            cropped = resized.crop((left, top, left + ow, top + oh))
            arr = np.asarray(cropped, dtype=np.float32) * brightness
            return arr
    # Procedural gradient fallback matching Color Script
    c1 = _hex_to_rgb_vec(dominant_hex)
    c2 = _hex_to_rgb_vec(secondary_hex)
    y_grad = np.linspace(0.0, 1.0, oh, dtype=np.float32)[:, None, None]
    arr = c1 * (1.0 - y_grad) + c2 * y_grad
    return np.broadcast_to(arr, (oh, ow, 3)).copy()


def _build_paper_grain_and_vignette(w: int, h: int) -> tuple[np.ndarray, np.ndarray]:
    """Precompute tactile cold-press paper grain (-6..+6) and cinema dark vignette mask."""
    rng = np.random.default_rng(1234)
    grain = rng.normal(0.0, 3.6, (h, w, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / w - 0.5) * 2.0
    ny = (yy / h - 0.5) * 2.0
    r2 = nx * nx + ny * ny
    vig = np.clip(1.0 - 0.22 * r2, 0.64, 1.0)[..., None]
    # Subtly darken bottom 18% subtitle-safe negative space
    bot_mask = np.clip((yy / h - 0.80) / 0.20, 0.0, 1.0)
    vig *= (1.0 - 0.22 * bot_mask)[..., None]
    return grain, vig


def _draw_short_captions(rgb_frame: np.ndarray, words: list[str], active_idx: int, font: ImageFont.ImageFont) -> np.ndarray:
    """Burn dynamic high-contrast editorial captions onto 9:16 Hook Short frames without horizontal clipping."""
    im = Image.fromarray(rgb_frame, mode="RGB")
    draw = ImageDraw.Draw(im)
    w, h = im.size
    max_text_w = w - 160  # Reserve >= 80px horizontal safe area on each side

    # Partition beat words into width-bounded phrase windows (up to 4 words each)
    windows: list[tuple[int, list[str]]] = []
    win_start = 0
    cur: list[str] = []
    for idx, wd in enumerate(words):
        cand = cur + [wd]
        cand_line = " ".join(cand).upper()
        cand_w = draw.textlength(cand_line, font=font)
        if cur and (len(cand) > 4 or cand_w > max_text_w):
            windows.append((win_start, cur))
            win_start = idx
            cur = [wd]
        else:
            cur = cand
    if cur:
        windows.append((win_start, cur))

    selected_start, chunk = 0, []
    for ws, ch in windows:
        if ws <= active_idx < ws + len(ch):
            selected_start, chunk = ws, ch
            break
    if not chunk:
        return rgb_frame

    text_line = " ".join(chunk).upper()
    tw = draw.textlength(text_line, font=font)
    # Defensive font downscale if a single ultra-long token exceeds safe width
    active_font = font
    if tw > max_text_w and hasattr(font, "path"):
        cur_size = getattr(font, "size", 48)
        while tw > max_text_w and cur_size > 28:
            cur_size -= 2
            active_font = ImageFont.truetype(font.path, size=cur_size)
            tw = draw.textlength(text_line, font=active_font)

    x = max(80, int(round((w - tw) / 2.0)))
    y = int(h * 0.785)
    # Dark capsule pill with symmetrical padding
    draw.rounded_rectangle((x - 28, y - 16, x + int(math.ceil(tw)) + 28, y + 68), radius=18, fill=(14, 20, 32))
    space_w = draw.textlength(" ", font=active_font)
    cx = float(x)
    for i, wd in enumerate(chunk):
        is_active = (selected_start + i) == active_idx
        color = (245, 158, 11) if is_active else (248, 250, 252)
        up = wd.upper()
        draw.text((cx, y), up, fill=color, font=active_font)
        cx += draw.textlength(up, font=active_font) + space_w
    return np.asarray(im, dtype=np.uint8)


def render_video(
    timed_script: dict[str, Any],
    color_script: dict[str, Any],
    audio_wav: Path,
    out_mp4: Path,
    plates_dir: Path,
    w: int = 1920,
    h: int = 1080,
    fps: int = 24,
    is_short: bool = False,
) -> Path:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    frames_lut = {f["frame_index"]: f for f in color_script["frames"]}

    # Precompute cold-press paper grain & vignette Cairo surfaces once
    grain, vig = _build_paper_grain_and_vignette(w, h)
    vig_bgra = np.zeros((h, w, 4), dtype=np.uint8)
    vig_bgra[:, :, 3] = np.clip(
        np.round((1.0 - vig[:, :, 0] + np.clip(-grain[:, :, 0], 0.0, 255.0) / 255.0) * 255.0),
        0,
        255,
    ).astype(np.uint8)
    vig_surf = cairo.ImageSurface.create_for_data(vig_bgra, cairo.FORMAT_ARGB32, w, h)

    pos_g = np.clip(np.round(grain[:, :, 0]), 0, 255).astype(np.uint8)
    grain_bgra = np.empty((h, w, 4), dtype=np.uint8)
    grain_bgra[:, :, :3] = pos_g[:, :, None]
    grain_bgra[:, :, 3] = 255
    grain_surf = cairo.ImageSurface.create_for_data(grain_bgra, cairo.FORMAT_ARGB32, w, h)

    fg_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    fg_ctx = cairo.Context(fg_surf)
    dst_buf = np.empty((h, w, 4), dtype=np.uint8)
    dst_surf = cairo.ImageSurface.create_for_data(dst_buf, cairo.FORMAT_RGB24, w, h)
    dst_ctx = cairo.Context(dst_surf)
    dst_mv = memoryview(dst_buf)
    short_bgrx = np.empty((h, w, 4), dtype=np.uint8) if is_short else None
    short_mv = memoryview(short_bgrx) if short_bgrx is not None else None

    short_font = _load_font(48, bold=True) if is_short else None

    # Build lookup structures for beats & overscanned BGRX plates
    plate_cache: dict[str, tuple[np.ndarray, cairo.ImageSurface, int, int]] = {}
    scenes = timed_script["scenes"]

    total_dur = float(timed_script["total_duration_sec"])
    total_frames = int(math.ceil(total_dur * fps))

    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr0",
        "-s",
        f"{w}x{h}",
        "-r",
        str(fps),
        "-i",
        "pipe:0",
        "-i",
        str(audio_wav),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-crf",
        "22",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    scene_idx = 0
    last_pose_key = None
    last_cache_key: str | None = None
    prev_plate_surf: cairo.ImageSurface | None = None
    prev_dx, prev_dy = 0, 0
    xfade_total = 8
    xfade_left = 0

    try:
        for f_idx in range(total_frames):
            t_sec = f_idx / float(fps)
            while scene_idx + 1 < len(scenes) and t_sec >= float(scenes[scene_idx]["end_sec"]):
                scene_idx += 1
            sc = scenes[scene_idx]
            sc_start = float(sc["start_sec"])
            sc_dur = max(0.5, float(sc.get("duration_sec", 5.0)))
            sc_u = min(1.0, max(0.0, (t_sec - sc_start) / sc_dur))
            mode = sc.get("visual_mode", "character_performance")

            # Color script grade for this scene
            cs_id = int(sc.get("color_script_frame", 1))
            cs = frames_lut.get(cs_id, frames_lut[1])
            accent_hex = cs["accent_hex"]
            is_char_mode = mode == "character_performance"
            tint_rgb = _hex_to_rgb_vec(cs["dominant_hex"]) * (0.035 if is_char_mode else 0.12)
            brightness = 1.0 if is_char_mode else 0.78

            # Active beat & RMS amplitude resolved first so multi-pose per-beat 3D plates can switch cleanly
            rms_val = 0.0
            active_beat = None
            active_beat_idx = 0
            for b_i, b in enumerate(sc["beats"]):
                bs = float(b["start_sec"])
                be = float(b["end_sec"])
                if bs <= t_sec <= be:
                    active_beat = b
                    active_beat_idx = b_i
                    rms_arr = b.get("rms_24fps", [])
                    rel_f = int((t_sec - bs) * fps)
                    if 0 <= rel_f < len(rms_arr):
                        rms_val = float(rms_arr[rel_f])
                    break

            # Per-beat plate override if specified, otherwise scene-level visual_payload.plate_file
            plate_name = (active_beat.get("plate_file") if active_beat else None) or sc.get("visual_payload", {}).get("plate_file", "")
            cache_key = f"{plate_name}_{cs_id}_{mode}"
            if cache_key not in plate_cache:
                plate_path = (plates_dir / plate_name) if plate_name else None
                plate_rgb = _prepare_overscan_plate(
                    plate_path, w, h, cs["dominant_hex"], cs["secondary_hex"], brightness=brightness
                )
                oh, ow = plate_rgb.shape[:2]
                plate_bgrx = np.empty((oh, ow, 4), dtype=np.uint8)
                plate_bgrx[:, :, :3] = np.clip(np.round((plate_rgb + tint_rgb)[:, :, ::-1]), 0, 255).astype(np.uint8)
                plate_bgrx[:, :, 3] = 255
                p_surf = cairo.ImageSurface.create_for_data(plate_bgrx, cairo.FORMAT_RGB24, ow, oh)
                plate_cache[cache_key] = (plate_bgrx, p_surf, ow, oh)

            _, plate_surf, ow, oh = plate_cache[cache_key]
            if last_cache_key is not None and cache_key != last_cache_key:
                prev_plate_surf = plate_cache[last_cache_key][1]
                xfade_left = xfade_total
            last_cache_key = cache_key

            max_dx = ow - w
            max_dy = oh - h
            pan_dir = 1 if ((scene_idx + active_beat_idx) % 2 == 0) else -1
            dx = int((0.5 + pan_dir * (sc_u - 0.5) * 0.85) * max_dx)
            dy = int((0.5 + 0.35 * math.sin((sc_u + active_beat_idx * 0.2) * math.pi)) * max_dy)
            dx = max(0, min(max_dx, dx))
            dy = max(0, min(max_dy, dy))

            # Stepped 12-FPS ("on twos") diagram/overlay rendering onto reusable fg_ctx
            pose_step = f_idx // 2
            pose_key = (scene_idx, pose_step)
            if pose_key != last_pose_key:
                fg_ctx.save()
                fg_ctx.set_operator(cairo.OPERATOR_CLEAR)
                fg_ctx.paint()
                fg_ctx.restore()
                fn = MODE_RENDERERS.get(mode, MODE_RENDERERS["character_performance"])
                fn(fg_ctx, w, h, sc, pose_step, t_sec - sc_start, rms_val, accent_hex)
                last_pose_key = pose_key

            # Hardware-friendly Cairo C composite with optional 8-frame cinema cross-dissolve across pose/scene cuts
            dst_ctx.set_operator(cairo.OPERATOR_SOURCE)
            if xfade_left > 0 and prev_plate_surf is not None:
                alpha_new = 1.0 - (xfade_left / float(xfade_total + 1))
                dst_ctx.set_source_surface(prev_plate_surf, -prev_dx, -prev_dy)
                dst_ctx.paint()
                dst_ctx.set_operator(cairo.OPERATOR_OVER)
                dst_ctx.set_source_surface(plate_surf, -dx, -dy)
                dst_ctx.paint_with_alpha(alpha_new)
                xfade_left -= 1
            else:
                dst_ctx.set_source_surface(plate_surf, -dx, -dy)
                dst_ctx.paint()
            prev_dx, prev_dy = dx, dy

            dst_ctx.set_operator(cairo.OPERATOR_OVER)
            dst_ctx.set_source_surface(fg_surf, 0, 0)
            dst_ctx.paint()

            dst_ctx.set_source_surface(vig_surf, 0, 0)
            if is_char_mode:
                dst_ctx.paint_with_alpha(0.75)
            else:
                dst_ctx.paint()

            dst_ctx.set_operator(cairo.OPERATOR_ADD)
            dst_ctx.set_source_surface(grain_surf, 0, 0)
            dst_ctx.paint()
            dst_surf.flush()

            # Burn dynamic captions onto 9:16 Hook Short
            if is_short and active_beat and short_font is not None and short_bgrx is not None and short_mv is not None:
                words = active_beat["narration"].split()
                if words:
                    frac = (t_sec - float(active_beat["start_sec"])) / max(0.1, float(active_beat["end_sec"]) - float(active_beat["start_sec"]))
                    w_idx = min(len(words) - 1, max(0, int(frac * len(words))))
                    cap_rgb = _draw_short_captions(dst_buf[:, :, 2::-1].copy(), words, w_idx, short_font)
                    short_bgrx[:, :, :3] = cap_rgb[:, :, ::-1]
                    short_bgrx[:, :, 3] = 255
                    proc.stdin.write(short_mv)
                    continue

            proc.stdin.write(dst_mv)

        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg video encoding exited with status {ret}")
    finally:
        if proc.stdin and not proc.stdin.closed:
            proc.stdin.close()

    return out_mp4


def burn_styled_subtitles(master_mp4: Path, srt_path: Path, out_mp4: Path) -> Path:
    """Create optional subtitled 16:9 preview MP4 with clean living-room typography."""
    style = (
        "FontName=DejaVu Sans,FontSize=20,PrimaryColour=&H00F8FAFC,"
        "OutlineColour=&H00231F20,BackColour=&H960E1726,BorderStyle=4,Outline=1,Shadow=0,MarginV=34"
    )
    esc_srt = str(srt_path).replace(":", "\\:")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(master_mp4),
            "-vf",
            f"subtitles={esc_srt}:force_style='{style}'",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-crf",
            "22",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render Tactile 2.5D Master MP4, Subtitled Preview, and 9:16 Hook Short")
    parser.add_argument("episode_dir", type=Path, help="Episode directory")
    parser.add_argument("--bible", type=Path, default=Path("studio_bible"), help="Studio Bible path")
    parser.add_argument("--skip-preview-burn", action="store_true")
    parser.add_argument("--stage", choices=["all", "master", "preview", "short"], default="all")
    args = parser.parse_args(argv)

    ep = args.episode_dir
    timed_main = json.loads((ep / "av_script_timed.json").read_text(encoding="utf-8"))
    cs = json.loads((ep / "color_script_18frames.json").read_text(encoding="utf-8"))
    plates_dir = ep / "assets" / "plates"

    master_mp4 = ep / "output" / "ep01_master_16x9.mp4"
    if args.stage in ("all", "master"):
        render_video(timed_main, cs, ep / "output" / "master_audio_14lufs.wav", master_mp4, plates_dir, w=1920, h=1080, fps=24, is_short=False)

    en_srt = ep / "subtitles" / "en.srt"
    if args.stage in ("all", "preview") and not args.skip_preview_burn and en_srt.is_file():
        burn_styled_subtitles(master_mp4, en_srt, ep / "output" / "ep01_subtitled_preview_16x9.mp4")

    short_path = ep / "short_script_timed.json"
    if args.stage in ("all", "short") and short_path.is_file():
        timed_short = json.loads(short_path.read_text(encoding="utf-8"))
        render_video(
            timed_short,
            cs,
            ep / "output" / "short_audio_14lufs.wav",
            ep / "output" / "ep01_hook_short_9x16.mp4",
            plates_dir,
            w=1080,
            h=1920,
            fps=24,
            is_short=True,
        )

    print(json.dumps({"status": "RENDERED", "stage": args.stage, "master": str(master_mp4)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
