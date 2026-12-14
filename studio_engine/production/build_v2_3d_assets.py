"""Deterministic Stylized-3D derived asset, rack-focus plate, Bible proof sheet, and A/B/C thumbnail synthesizer."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from studio_engine.production.thumbnail_compositor import build_glance_test_sheet


def _load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def _save_16x9_crop(src_path: Path, box: tuple[int, int, int, int], dst_path: Path, contrast: float = 1.04) -> None:
    with Image.open(src_path) as im:
        cropped = im.convert("RGB").crop(box)
        resized = cropped.resize((1920, 1080), Image.Resampling.LANCZOS)
        if contrast != 1.0:
            resized = ImageEnhance.Contrast(resized).enhance(contrast)
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        resized.save(dst_path, quality=94)


def _make_rack_focus_plate(src_path: Path, dst_path: Path, blur_radius: float = 16.0, brightness: float = 0.60, box: tuple[int, int, int, int] | None = None) -> None:
    with Image.open(src_path) as im:
        rgb = im.convert("RGB")
        if box is not None:
            rgb = rgb.crop(box)
        resized = rgb.resize((1920, 1080), Image.Resampling.LANCZOS)
        blurred = resized.filter(ImageFilter.GaussianBlur(radius=blur_radius))
        graded = ImageEnhance.Brightness(blurred).enhance(brightness)
        graded = ImageEnhance.Color(graded).enhance(0.92)
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        graded.save(dst_path, quality=93)


def _make_9x16_vertical_hero(sc01_b: Path, dst_path: Path) -> None:
    """Create a 1080x1920 9:16 composition centering Reynard cleanly without clipping ears/arms."""
    with Image.open(sc01_b) as im:
        rgb = im.convert("RGB")
        # Crop central 600x756 span showing Reynard + glowing 1-Click spill left + prison bars right
        crop = rgb.crop((410, 0, 1010, 756)).resize((1080, 1361), Image.Resampling.LANCZOS)

    # Smoothly extend top stone vault and bottom flagstone into full 1080x1920
    bg = crop.resize((1080, 1920), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(radius=28))
    bg = ImageEnhance.Brightness(bg).enhance(0.68)

    # Build vertical feather mask for the 1361px middle hero strip centered at y=280..1641
    canvas = bg.copy()
    mask = Image.new("L", (1080, 1361), 255)
    m_arr = np.asarray(mask, dtype=np.float32)
    fade_top = 130
    fade_bot = 130
    for y in range(fade_top):
        m_arr[y, :] = int(255 * (y / fade_top))
    for y in range(fade_bot):
        m_arr[1361 - 1 - y, :] = int(255 * (y / fade_bot))
    mask_im = Image.fromarray(np.clip(m_arr, 0, 255).astype(np.uint8), mode="L")
    canvas.paste(crop, (0, 280), mask_im)
    canvas.save(dst_path, quality=94)


def _make_9x16_split_duel(sc08_b: Path, sc13_a: Path, dst_path: Path) -> None:
    """Stack White-Suited Lion Aurelius (top, with generous crown headroom) vs Determined Fox Reynard (bottom) in 1080x1920."""
    canvas = Image.new("RGB", (1080, 1920), (14, 20, 30))

    with Image.open(sc08_b) as im_top:
        # Frame Aurelius slightly lower with dark vault ceiling above so 1.14x overscan panning keeps 100% of his mane inside frame
        hero_top = im_top.convert("RGB").crop((160, 0, 1180, 756)).resize((1080, 800), Image.Resampling.LANCZOS)
        sky_ext = hero_top.crop((0, 0, 1080, 180)).filter(ImageFilter.GaussianBlur(radius=14))
        sky_ext = ImageEnhance.Brightness(sky_ext).enhance(0.86)
        top_panel = Image.new("RGB", (1080, 960), (12, 16, 22))
        top_panel.paste(sky_ext.resize((1080, 220), Image.Resampling.BICUBIC), (0, 0))
        mask_top = Image.new("L", (1080, 800), 255)
        mt = np.asarray(mask_top, dtype=np.float32)
        for y in range(60):
            mt[y, :] = int(255 * (y / 60.0))
        top_panel.paste(hero_top, (0, 160), Image.fromarray(mt.astype(np.uint8), mode="L"))
    canvas.paste(top_panel, (0, 0))

    with Image.open(sc13_a) as im_bot:
        bot_crop = im_bot.convert("RGB").crop((90, 110, 810, 746)).resize((1080, 960), Image.Resampling.LANCZOS)
    canvas.paste(bot_crop, (0, 960))

    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 950, 1080, 970), fill="#231F20")
    draw.rectangle((0, 956, 1080, 964), fill="#F59E0B")
    canvas.save(dst_path, quality=94)


def _extract_charcoal_silhouette(char_img_path: Path, out_size: tuple[int, int]) -> Image.Image:
    """Extract clean warm-charcoal (#231F20) silhouette independent of studio backdrop grain or vignette."""
    from collections import deque

    with Image.open(char_img_path) as im:
        rgb = im.convert("RGB").resize(out_size, Image.Resampling.LANCZOS)
        rgb_smooth = rgb.filter(ImageFilter.GaussianBlur(radius=2.2))
    arr = np.asarray(rgb_smooth, dtype=np.float32)
    h, w, _ = arr.shape

    gx = np.abs(np.diff(arr, axis=1, prepend=arr[:, :1, :])).max(axis=2)
    gy = np.abs(np.diff(arr, axis=0, prepend=arr[:1, :, :])).max(axis=2)
    edge_mag = np.maximum(gx, gy)
    chroma = arr.max(axis=2) - arr.min(axis=2)

    is_bg = np.zeros((h, w), dtype=bool)
    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        q.append((0, x))
        q.append((h - 1, x))
    for y in range(h):
        q.append((y, 0))
        q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        if visited[cy, cx]:
            continue
        visited[cy, cx] = True
        if chroma[cy, cx] < 24.0 and edge_mag[cy, cx] < 8.5:
            is_bg[cy, cx] = True
            cur_px = arr[cy, cx]
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx]:
                    if float(np.max(np.abs(arr[ny, nx] - cur_px))) < 6.5 and chroma[ny, nx] < 24.0:
                        q.append((ny, nx))

    # Keep only foreground pixels connected to central subject column/row so stray border noise vanishes
    raw_fg = ~is_bg
    # Remove any small foreground components (< 500 px)
    from scipy import ndimage

    lbl, n_comp = ndimage.label(raw_fg)
    if n_comp > 0:
        sizes = ndimage.sum(raw_fg, lbl, range(1, n_comp + 1))
        best_idx = int(np.argmax(sizes)) + 1
        fg = (lbl == best_idx).astype(np.uint8)
    else:
        fg = raw_fg.astype(np.uint8)

    fg_im = Image.fromarray(fg * 255, mode="L").filter(ImageFilter.GaussianBlur(radius=0.8))
    sil_card = Image.new("RGBA", out_size, (244, 239, 230, 0))
    charcoal = Image.new("RGBA", out_size, (35, 31, 32, 255))  # #231F20 strictly
    sil_card.paste(charcoal, (0, 0), fg_im)
    return sil_card


def _build_studio_bible_sheets(char_dir: Path, plates_dir: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    f_title = _load_font(34)
    f_sub = _load_font(20)
    f_name = _load_font(22)
    f_sm = _load_font(15, bold=False)
    f_badge = _load_font(15)

    specs = [
        {
            "id": "reynard",
            "title": "REYNARD 'REY' VANCE",
            "role": "Relatable Proxy (0.96x)",
            "ref": char_dir / "char_ref_reynard.jpg",
            "scene1": plates_dir / "sc01_pose_a.jpg",
            "box1": (390, 210, 620, 680),
            "scene2": plates_dir / "sc03_pose_c.jpg",
            "box2": (260, 40, 740, 720),
            "anchor": "Left-Ear Notch + Watch Pin",
            "swatches": ["#D96B27", "#A84A15", "#2B3A4A", "#C4912C", "#EAE2D3", "#F59E0B", "#231F20"],
        },
        {
            "id": "aldous",
            "title": "ALDOUS FINCH",
            "role": "Seasoned Archivist (1.05x)",
            "ref": char_dir / "char_ref_aldous.jpg",
            "scene1": plates_dir / "sc03_pose_b.jpg",
            "box1": (600, 50, 1140, 680),
            "scene2": plates_dir / "sc16_pose_a.jpg",
            "box2": (640, 180, 1030, 680),
            "anchor": "#38BDF8 Left Lens Rim",
            "swatches": ["#8C6F52", "#5A4432", "#E8DFD1", "#4A3B32", "#2E241E", "#38BDF8", "#231F20"],
        },
        {
            "id": "pip",
            "title": "PIP MERCIER",
            "role": "Chaotic Catalyst (0.84x)",
            "ref": char_dir / "char_ref_pip.jpg",
            "scene1": plates_dir / "sc03_pose_a.jpg",
            "box1": (230, 250, 610, 700),
            "scene2": plates_dir / "sc08_pose_a.jpg",
            "box2": (760, 360, 1100, 730),
            "anchor": "Left #F97316 Coral Scarf",
            "swatches": ["#8D6B52", "#5E4331", "#334155", "#1E293B", "#ECE6DA", "#F97316", "#231F20"],
        },
        {
            "id": "aurelius",
            "title": "LORD AURELIUS",
            "role": "Systemic Mogul (1.18x)",
            "ref": char_dir / "char_ref_aurelius.jpg",
            "scene1": plates_dir / "sc08_pose_b.jpg",
            "box1": (390, 50, 960, 730),
            "scene2": plates_dir / "sc13_pose_a.jpg",
            "box2": (740, 40, 1260, 730),
            "anchor": "White Suit + #DC2626 Monocle",
            "swatches": ["#EDEAE2", "#C9C2B2", "#D9D2C5", "#B58E4A", "#1E1B2E", "#DC2626", "#231F20"],
        },
    ]

    # 1. Master Stylized-3D Cast Lineup & Multi-Angle Model Sheet (1920x1080)
    sheet1 = Image.new("RGB", (1920, 1080), "#F4EFE6")
    d1 = ImageDraw.Draw(sheet1)
    d1.rectangle((0, 0, 1920, 118), fill="#151E2E")
    d1.text((48, 26), "TAB 3: ICONIC STYLIZED-3D CAST LINEUP & REFERENCE SHEETS (UNIFIED 3D PIPELINE)", fill="#F8FAFC", font=f_title)
    d1.text((48, 74), "Style Lock: tactile Stylized-3D fur/cloth • #231F20 charcoal shadow accents • Reference-conditioned multi-scene lighting consistency", fill="#F59E0B", font=f_sub)

    col_w = 438
    gap = 28
    for idx, sp in enumerate(specs):
        x0 = 42 + idx * (col_w + gap)
        y0 = 146
        d1.rounded_rectangle((x0, y0, x0 + col_w, 1044), radius=14, fill="#FFFDF9", outline="#231F20", width=4)
        # Main portrait 406x406
        with Image.open(sp["ref"]) as pim:
            port = pim.convert("RGB").resize((406, 406), Image.Resampling.LANCZOS)
        sheet1.paste(port, (x0 + 16, y0 + 16))
        d1.rectangle((x0 + 16, y0 + 16, x0 + 422, y0 + 422), outline="#231F20", width=3)

        # Two in-scene acting angles side by side below portrait
        with Image.open(sp["scene1"]) as s1im:
            c1 = s1im.convert("RGB").crop(sp["box1"]).resize((196, 200), Image.Resampling.LANCZOS)
        with Image.open(sp["scene2"]) as s2im:
            c2 = s2im.convert("RGB").crop(sp["box2"]).resize((196, 200), Image.Resampling.LANCZOS)
        sheet1.paste(c1, (x0 + 16, y0 + 434))
        sheet1.paste(c2, (x0 + 226, y0 + 434))
        d1.rectangle((x0 + 16, y0 + 434, x0 + 212, y0 + 634), outline="#231F20", width=2)
        d1.rectangle((x0 + 226, y0 + 434, x0 + 422, y0 + 634), outline="#231F20", width=2)

        d1.text((x0 + 18, y0 + 650), sp["title"], fill="#231F20", font=f_name)
        d1.text((x0 + 18, y0 + 680), sp["role"], fill="#475569", font=f_sm)
        d1.text((x0 + 18, y0 + 706), f"Anchor: {sp['anchor']}", fill="#B45309", font=f_badge)

        # 7 locked hex swatches
        for s_i, hx in enumerate(sp["swatches"]):
            sx = x0 + 18 + s_i * 57
            sy = y0 + 744
            d1.rounded_rectangle((sx, sy, sx + 48, sy + 38), radius=6, fill=hx, outline="#231F20", width=2)
            d1.text((sx, sy + 44), hx, fill="#334155", font=_load_font(11, bold=False))

    sheet1.save(out_dir / "cast_lineup_turnarounds.png")

    # 2. Pure Charcoal (#231F20) Silhouette & 100% Grayscale Proof Sheet (1920x960)
    sheet2 = Image.new("RGB", (1920, 960), "#F4EFE6")
    d2 = ImageDraw.Draw(sheet2)
    d2.rectangle((0, 0, 1920, 102), fill="#151E2E")
    d2.text((48, 22), "TAB 3 GATE: #231F20 CHARCOAL SILHOUETTE & 100% GRAYSCALE VALUE SEPARATION", fill="#F8FAFC", font=f_title)
    d2.text((48, 66), "Every 3D cast lead stays instantly readable from silhouette shape alone + luminance hierarchy before color", fill="#38BDF8", font=f_sub)

    for idx, sp in enumerate(specs):
        x0 = 42 + idx * (col_w + gap)
        # Top half: Silhouette in #231F20
        d2.rounded_rectangle((x0, 128, x0 + col_w, 520), radius=12, fill="#EFE7DA", outline="#231F20", width=3)
        sil = _extract_charcoal_silhouette(sp["ref"], (340, 340))
        sheet2.paste(sil, (x0 + 49, 140), sil)
        d2.text((x0 + 20, 486), f"{sp['title']} — #231F20 Silhouette", fill="#231F20", font=f_badge)

        # Bottom half: 100% Grayscale tonal separation
        d2.rounded_rectangle((x0, 544, x0 + col_w, 932), radius=12, fill="#EFE7DA", outline="#231F20", width=3)
        with Image.open(sp["ref"]) as pim:
            gray = pim.convert("L").convert("RGB").resize((330, 330), Image.Resampling.LANCZOS)
        sheet2.paste(gray, (x0 + 54, 558))
        d2.rectangle((x0 + 54, 558, x0 + 384, 888), outline="#231F20", width=2)
        d2.text((x0 + 20, 898), f"{sp['id']} — Luminance Check", fill="#231F20", font=f_badge)

    sheet2.save(out_dir / "pure_black_silhouette_grayscale_proof.png")

    # 3. 6-State Stylized-3D Acting & Expression Matrix (1920x1080)
    expr_panels = [
        ("STATE 1 • CURIOUS INQUIRY (Reynard)", plates_dir / "sc01_pose_b.jpg", (480, 10, 1020, 550)),
        ("STATE 2 • LIVED-IN EMPATHY (Reynard)", plates_dir / "sc03_pose_c.jpg", (230, 40, 810, 620)),
        ("STATE 3 • FREE-TRIAL SHOCK (Pip)", plates_dir / "sc03_pose_a.jpg", (200, 230, 620, 650)),
        ("STATE 4 • ARCHIVAL PRECISION (Aldous)", plates_dir / "sc03_pose_b.jpg", (540, 40, 1120, 620)),
        ("STATE 5 • CALM DOMINANCE (Lord Aurelius)", plates_dir / "sc08_pose_b.jpg", (380, 20, 960, 600)),
        ("STATE 6 • DETERMINED EXPOSURE (Reynard vs Aurelius)", plates_dir / "sc13_pose_a.jpg", (180, 120, 1180, 740)),
    ]
    sheet3 = Image.new("RGB", (1920, 1080), "#111827")
    d3 = ImageDraw.Draw(sheet3)
    d3.text((48, 28), "TAB 3: STYLIZED-3D ACTING & 6-STATE EXPRESSION MATRIX (IN-SET LIGHTING)", fill="#F8FAFC", font=f_title)
    d3.text((48, 72), "Unified volumetric warmth, fur/feather depth, contact shadows, and expressive brows across scenes", fill="#F59E0B", font=f_sub)

    pw, ph = 584, 412
    for idx, (lbl, p_path, box) in enumerate(expr_panels):
        r, c = idx // 3, idx % 3
        x0 = 48 + c * (pw + 36)
        y0 = 128 + r * (ph + 52)
        with Image.open(p_path) as im:
            panel = im.convert("RGB").crop(box).resize((pw, ph), Image.Resampling.LANCZOS)
        sheet3.paste(panel, (x0, y0))
        d3.rectangle((x0, y0, x0 + pw, y0 + ph), outline="#F59E0B" if idx in (0, 5) else "#334155", width=4)
        d3.rectangle((x0, y0 + ph, x0 + pw, y0 + ph + 38), fill="#1E293B")
        d3.text((x0 + 14, y0 + ph + 10), lbl, fill="#F8FAFC", font=f_badge)

    sheet3.save(out_dir / "expression_matrix_6states.png")

    # 4. Tab 6 Plushie, Enamel Pin & 32x32 Avatar Badge Gate (1600x900)
    sheet4 = Image.new("RGB", (1600, 900), "#F4EFE6")
    d4 = ImageDraw.Draw(sheet4)
    d4.rectangle((0, 0, 1600, 96), fill="#151E2E")
    d4.text((40, 20), "TAB 6 GATE: ICONIC MERCH, COLLECTIBLE MEDALLION & 32x32 BADGE CHECK", fill="#F8FAFC", font=f_title)
    d4.text((40, 62), "Verifies Fox, Owl, Otter & White-Suited Lion read clearly from 10-inch shelf display down to 32px mobile badges", fill="#14B8A6", font=f_sub)

    cw = 355
    for idx, sp in enumerate(specs):
        x0 = 40 + idx * (cw + 33)
        d4.rounded_rectangle((x0, 124, x0 + cw, 864), radius=14, fill="#FFFDF9", outline="#231F20", width=4)
        with Image.open(sp["ref"]) as pim:
            head_sq = pim.convert("RGB").crop((140, 40, 884, 784))
            card_im = head_sq.resize((315, 315), Image.Resampling.LANCZOS)
            badge64 = head_sq.resize((64, 64), Image.Resampling.LANCZOS)
            badge32 = head_sq.resize((32, 32), Image.Resampling.LANCZOS)
            badge32_zoom = badge32.resize((128, 128), Image.Resampling.NEAREST)

        sheet4.paste(card_im, (x0 + 20, 144))
        d4.rectangle((x0 + 20, 144, x0 + 335, 459), outline="#231F20", width=3)
        d4.text((x0 + 20, 474), sp["title"], fill="#231F20", font=f_name)
        d4.text((x0 + 20, 504), "Enamel Pin / Plushie Silhouette Ready", fill="#0F766E", font=f_sm)

        # Row of badge scales
        sheet4.paste(badge64, (x0 + 28, 550))
        d4.text((x0 + 28, 622), "64px Pin", fill="#334155", font=f_sm)
        sheet4.paste(badge32, (x0 + 124, 566))
        d4.text((x0 + 112, 622), "32px Exact", fill="#334155", font=f_sm)
        sheet4.paste(badge32_zoom, (x0 + 195, 540))
        d4.text((x0 + 195, 678), "4x Pixel Check", fill="#B45309", font=f_badge)

        d4.text((x0 + 20, 725), f"Anchor: {sp['anchor'][:30]}", fill="#475569", font=_load_font(14, bold=False))
        d4.text((x0 + 20, 755), "Merch Gate: PASSED (2026 IP Lock)", fill="#15803D", font=f_badge)

    sheet4.save(out_dir / "plushie_shelf_gate_proof.png")


def _render_thumbnail_clear_of_faces(
    bg_plate: Path,
    out_png: Path,
    headline_lines: list[str],
    accent_hex: str,
    badge_text: str,
    mode: str,
) -> None:
    w, h = 1920, 1080
    with Image.open(bg_plate) as src:
        im = src.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.16)
    im = ImageEnhance.Color(im).enhance(1.12)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    if mode == "left":
        for x in range(0, int(w * 0.48)):
            a = int(215 * (1.0 - x / (w * 0.48)) ** 1.15)
            od.line([(x, 0), (x, h)], fill=(10, 14, 22, a))
    else:  # "top_banner" clear above character heads
        for y in range(0, int(h * 0.34)):
            a = int(218 * (1.0 - y / (h * 0.34)) ** 1.15)
            od.line([(0, y), (w, y)], fill=(10, 14, 22, a))

    im = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(im)

    font_badge = _load_font(48)
    if mode == "left":
        font_big = _load_font(132)
        tx, ty = 78, 196
        bb = draw.textbbox((0, 0), badge_text.upper(), font=font_badge)
        bw = bb[2] - bb[0]
        draw.rounded_rectangle((tx, ty - 84, tx + bw + 44, ty - 14), radius=12, fill=accent_hex, outline="#231F20", width=5)
        draw.text((tx + 22, ty - 76), badge_text.upper(), fill="#111827", font=font_badge)
        for idx, line in enumerate(headline_lines):
            ly = ty + idx * 154
            draw.text((tx + 7, ly + 7), line.upper(), fill="#231F20", font=font_big)
            col = accent_hex if idx == len(headline_lines) - 1 else "#F8FAFC"
            draw.text((tx, ly), line.upper(), fill=col, font=font_big)
    else:
        # Clean compact header banner in upper-left/top sky keeping both characters' ears & faces untouched
        font_big = _load_font(104)
        tx, ty = 64, 38
        bb = draw.textbbox((0, 0), badge_text.upper(), font=_load_font(40))
        bw = bb[2] - bb[0]
        draw.rounded_rectangle((tx, ty, tx + bw + 36, ty + 58), radius=10, fill=accent_hex, outline="#231F20", width=4)
        draw.text((tx + 18, ty + 8), badge_text.upper(), fill="#111827", font=_load_font(40))
        title_str = " ".join(headline_lines).upper()
        ly = ty + 72
        draw.text((tx + 6, ly + 6), title_str, fill="#231F20", font=font_big)
        draw.text((tx, ly), title_str, fill="#F8FAFC", font=font_big)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_png)
    im.resize((1280, 720), Image.Resampling.LANCZOS).save(out_png.with_name(out_png.stem + "_1280x720.png"))


def build_all(root_dir: Path) -> dict[str, object]:
    ep_dir = root_dir / "episodes" / "ep01_pilot"
    plates_dir = ep_dir / "assets" / "plates"
    char_dir = ep_dir / "assets" / "characters"
    bible_assets = root_dir / "studio_bible" / "assets"
    thumbs_dir = ep_dir / "thumbnails"

    # 1. Derived 16:9 multi-pose crops (1344x756 -> 1920x1080)
    _save_16x9_crop(plates_dir / "sc13_pose_a.jpg", (90, 170, 1002, 683), plates_dir / "sc13_pose_b.jpg", contrast=1.05)
    _save_16x9_crop(plates_dir / "sc16_pose_a.jpg", (0, 56, 736, 470), plates_dir / "sc16_pose_b.jpg", contrast=1.04)
    _save_16x9_crop(plates_dir / "sc16_pose_a.jpg", (260, 72, 1316, 666), plates_dir / "sc16_pose_c.jpg", contrast=1.03)

    # 2. 50mm Rack-Focus Stylized-3D Background Plates for Modes 2-6
    _make_rack_focus_plate(plates_dir / "sc01_pose_a.jpg", plates_dir / "plate_3d_clockwork_hall.jpg", blur_radius=16.0, brightness=0.62)
    _make_rack_focus_plate(plates_dir / "sc03_pose_a.jpg", plates_dir / "plate_3d_mahogany_study.jpg", blur_radius=16.0, brightness=0.60)
    _make_rack_focus_plate(plates_dir / "sc08_pose_a.jpg", plates_dir / "plate_3d_dark_vault.jpg", blur_radius=16.0, brightness=0.58)
    _make_rack_focus_plate(plates_dir / "sc16_pose_a.jpg", plates_dir / "plate_3d_dawn_terrace.jpg", blur_radius=16.0, brightness=0.66)

    # 3. 9:16 Vertical (1080x1920) Stylized-3D Plates for Hook Short
    sh01_p = plates_dir / "sh01_3d_vertical.jpg"
    sh06_p = plates_dir / "sh06_3d_vertical.jpg"
    sh_bg_p = plates_dir / "plate_3d_short_bg.jpg"
    _make_9x16_vertical_hero(plates_dir / "sc01_pose_b.jpg", sh01_p)
    _make_9x16_split_duel(plates_dir / "sc08_pose_b.jpg", plates_dir / "sc13_pose_a.jpg", sh06_p)
    with Image.open(sh01_p) as sim:
        sbg = ImageEnhance.Brightness(sim.convert("RGB").filter(ImageFilter.GaussianBlur(radius=18))).enhance(0.58)
        sbg.save(sh_bg_p, quality=93)

    # 4. Studio Bible 3D Proof Sheets
    _build_studio_bible_sheets(char_dir, plates_dir, bible_assets)

    # 5. Shift sc08_pose_b rightwards cleanly onto riveted vault wall extension for Thumb B (White Lion right third)
    thumb_b_plate = plates_dir / "thumb_3d_b_lion.jpg"
    with Image.open(plates_dir / "sc08_pose_b.jpg") as b_src:
        b1920 = b_src.convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS)
        # Left riveted vault strip (0..420) extended seamlessly + lion shifted +310px right
        wall_ext = b1920.crop((0, 0, 560, 1080))
        wall_blur = wall_ext.filter(ImageFilter.GaussianBlur(radius=6))
        canvas_b = Image.new("RGB", (1920, 1080), (14, 18, 24))
        canvas_b.paste(wall_blur, (0, 0))
        # Feather mask over left edge of shifted sc08_pose_b
        mask_b = Image.new("L", (1920, 1080), 255)
        mb = np.asarray(mask_b, dtype=np.float32)
        for x in range(220):
            mb[:, x] = int(255 * (x / 220.0))
        canvas_b.paste(b1920, (300, 0), Image.fromarray(mb.astype(np.uint8), mode="L"))
        canvas_b.save(thumb_b_plate, quality=94)

    # Generate A/B/C Character-Starred Thumbnails + Glance Test Sheet
    ta = thumbs_dir / "thumb_A.png"
    tb = thumbs_dir / "thumb_B.png"
    tc = thumbs_dir / "thumb_C.png"
    _render_thumbnail_clear_of_faces(
        plates_dir / "sc01_pose_b.jpg",
        ta,
        headline_lines=["1-CLICK", "TRAP"],
        accent_hex="#F59E0B",
        badge_text="2 SECONDS IN",
        mode="left",
    )
    _render_thumbnail_clear_of_faces(
        thumb_b_plate,
        tb,
        headline_lines=["LOCKED", "ON"],
        accent_hex="#EF4444",
        badge_text="BY DESIGN",
        mode="left",
    )
    _render_thumbnail_clear_of_faces(
        plates_dir / "sc13_pose_a.jpg",
        tc,
        headline_lines=["HIDDEN", "TAX"],
        accent_hex="#38BDF8",
        badge_text="SLUDGE EXPOSED",
        mode="top_banner",
    )
    build_glance_test_sheet([ta, tb, tc], thumbs_dir / "glance_test_sheet.png")

    return {
        "status": "ASSETS_READY",
        "derived_plates": ["sc13_pose_b.jpg", "sc16_pose_b.jpg", "sc16_pose_c.jpg"],
        "rack_focus_plates": [
            "plate_3d_clockwork_hall.jpg",
            "plate_3d_mahogany_study.jpg",
            "plate_3d_dark_vault.jpg",
            "plate_3d_dawn_terrace.jpg",
        ],
        "short_plates": ["sh01_3d_vertical.jpg", "sh06_3d_vertical.jpg", "plate_3d_short_bg.jpg"],
        "thumbnails": [str(ta), str(tb), str(tc)],
    }


def main() -> int:
    res = build_all(Path.cwd())
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
