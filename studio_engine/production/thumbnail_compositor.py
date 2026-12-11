"""A/B/C Test & Compare Thumbnail Compositor + 18-Frame Color Script Strip & Glance-Test Sheet."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageEnhance, ImageFont


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if Path(p).is_file():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def render_color_script_strip(color_script_json: Path, out_png: Path) -> Path:
    """Render the 12-to-18 frame Pixar-style Color Script visual strip."""
    data = json.loads(color_script_json.read_text(encoding="utf-8"))
    frames = data["frames"]
    n = len(frames)
    tile_w, tile_h = 150, 140
    pad = 14
    cols = 6
    rows = (n + cols - 1) // cols
    w = cols * (tile_w + pad) + pad
    h = 90 + rows * (tile_h + 70) + pad

    im = Image.new("RGB", (w, h), (15, 20, 30))
    draw = ImageDraw.Draw(im)
    title_font = _load_font(26)
    small_font = _load_font(13)
    draw.text((pad, 24), f"TAB 4 PIXAR-STYLE COLOR SCRIPT — {data['episode_slug'].upper()}", fill=(248, 250, 252), font=title_font)

    for idx, fr in enumerate(frames):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * (tile_w + pad)
        y0 = 84 + r * (tile_h + 70)
        # 60/30/10 swatch composition inside each frame thumbnail
        draw.rectangle((x0, y0, x0 + tile_w, y0 + tile_h), fill=fr["dominant_hex"], outline="#231F20", width=3)
        draw.polygon([(x0, y0 + tile_h), (x0 + tile_w, y0 + int(tile_h * 0.45)), (x0 + tile_w, y0 + tile_h)], fill=fr["secondary_hex"])
        draw.ellipse((x0 + int(tile_w * 0.56), y0 + int(tile_h * 0.24), x0 + int(tile_w * 0.86), y0 + int(tile_h * 0.58)), fill=fr["accent_hex"])
        draw.text((x0 + 4, y0 + tile_h + 6), f"F{fr['frame_index']:02d}: {fr['beat_label'][:18]}", fill=(226, 232, 240), font=small_font)
        draw.text((x0 + 4, y0 + tile_h + 24), f"{fr['temperature_k']}K | {fr['accent_hex']}", fill=(148, 163, 184), font=small_font)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_png)
    return out_png


def composite_thumbnail(
    bg_plate: Path,
    out_png: Path,
    headline_words: str,
    accent_hex: str,
    alignment: str = "left",
    badge_text: str | None = None,
) -> Path:
    """Composite crisp <=3-element editorial cinema thumbnail at 1920x1080 (plus 1280x720 copy)."""
    w, h = 1920, 1080
    if bg_plate.is_file():
        with Image.open(bg_plate) as src:
            im = src.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    else:
        im = Image.new("RGB", (w, h), (14, 22, 36))

    im = ImageEnhance.Contrast(im).enhance(1.18)
    im = ImageEnhance.Color(im).enhance(1.12)

    # Dark vignette scrim on text side for <1s mobile Glance Test contrast
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    if alignment == "left":
        for x in range(0, int(w * 0.62)):
            a = int(205 * (1.0 - x / (w * 0.62)) ** 1.2)
            od.line([(x, 0), (x, h)], fill=(11, 14, 20, a))
    elif alignment == "top":
        for y in range(0, int(h * 0.52)):
            a = int(210 * (1.0 - y / (h * 0.52)) ** 1.1)
            od.line([(0, y), (w, y)], fill=(11, 14, 20, a))
    else:
        for x in range(int(w * 0.35), w):
            a = int(210 * ((x - w * 0.35) / (w * 0.65)) ** 1.2)
            od.line([(x, 0), (x, h)], fill=(11, 14, 20, a))

    im = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(im)

    font_big = _load_font(148)
    font_badge = _load_font(56)
    lines = headline_words.upper().split("\n")

    tx = 96 if alignment in ("left", "top") else int(w * 0.54)
    ty = 185 if alignment != "top" else 88

    if badge_text:
        bb = draw.textbbox((0, 0), badge_text.upper(), font=font_badge)
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        draw.rounded_rectangle((tx, ty - 90, tx + bw + 48, ty - 14), radius=12, fill=accent_hex, outline="#231F20", width=5)
        draw.text((tx + 24, ty - 82), badge_text.upper(), fill="#111827", font=font_badge)

    for idx, line in enumerate(lines[:3]):
        ly = ty + idx * 168
        # Warm charcoal thick drop shadow for living-room TV & mobile crispness
        draw.text((tx + 8, ly + 8), line, fill="#231F20", font=font_big)
        col = accent_hex if idx == len(lines[:3]) - 1 else "#F8FAFC"
        draw.text((tx, ly), line, fill=col, font=font_big)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_png)
    im.resize((1280, 720), Image.Resampling.LANCZOS).save(out_png.with_name(out_png.stem + "_1280x720.png"))
    return out_png


def build_glance_test_sheet(thumb_paths: list[Path], out_sheet: Path) -> Path:
    """Create side-by-side Dark-Mode TV & 160x90 Mobile Glance Test Verification Sheet."""
    w, h = 1920, 960
    sheet = Image.new("RGB", (w, h), (15, 15, 15))  # YouTube Dark Mode background #0F0F0F
    draw = ImageDraw.Draw(sheet)
    font_hdr = _load_font(30)
    font_lbl = _load_font(22)

    draw.text((48, 28), "TEST & COMPARE: DARK-MODE TV & 160x90 MOBILE GLANCE TEST", fill=(248, 250, 252), font=font_hdr)

    for idx, tp in enumerate(thumb_paths[:3]):
        with Image.open(tp) as tim:
            # Desktop/TV size preview (560x315)
            tv_prev = tim.resize((560, 315), Image.Resampling.LANCZOS)
            x0 = 48 + idx * 616
            sheet.paste(tv_prev, (x0, 100))
            draw.text((x0, 430), f"Variant {chr(65+idx)} — 1080p TV / Desktop", fill=(203, 213, 225), font=font_lbl)

            # Mobile Glance Test (exact 160x90 pixel simulation + 2x preview)
            mob_160 = tim.resize((160, 90), Image.Resampling.LANCZOS)
            sheet.paste(mob_160, (x0, 510))
            draw.text((x0, 616), "Exact 160x90 Mobile", fill=(148, 163, 184), font=_load_font(18))

            mob_2x = mob_160.resize((320, 180), Image.Resampling.NEAREST)
            sheet.paste(mob_2x, (x0 + 210, 510))
            draw.text((x0 + 210, 704), "2x Pixel Check (<1s Read)", fill=(245, 158, 11), font=_load_font(18))

    out_sheet.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_sheet)
    return out_sheet
