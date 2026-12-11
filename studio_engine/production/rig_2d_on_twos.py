"""PyCairo Tactile 2D Bone-Rigged Character Renderer animated strictly 'on twos' (12 FPS).

Enforces Blueprint Tab 3 visual DNA:
- Warm charcoal-espresso outer contours (#231F20), NEVER #000000 pure digital black.
- Contrasting Disney/Pixar shape grammar (circle, square, triangle).
- Asymmetric Early-Warning Anchor details per cast member.
- 5-angle turnaround support, 6 emotional states, RMS-driven visemes, and Model/Silhouette/Plushie proofs.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

CHARCOAL_CONTOUR_HEX = "#231F20"

DEFAULT_CAST_PROFILES: dict[str, dict[str, Any]] = {
    "mira": {
        "name": "Mira Vance",
        "archetype": "Relatable Proxy",
        "height_scale": 0.96,
        "head_shape": "circle",
        "torso_shape": "coat_trapezoid",
        "skin": "#F0C8A4",
        "skin_shadow": "#D69E74",
        "hair": "#3B2820",
        "primary": "#264653",
        "primary_shadow": "#182D36",
        "accent": "#F59E0B",
        "contour": "#231F20",
        "anchor": "left_silver_hoop_and_amber_pin",
        "prop": "ledger_notebook",
    },
    "aldous": {
        "name": "Aldous Finch",
        "archetype": "Seasoned Archivist",
        "height_scale": 1.05,
        "head_shape": "rounded_square",
        "torso_shape": "square_vest",
        "skin": "#E6BE9A",
        "skin_shadow": "#C59772",
        "hair": "#94A3B8",
        "primary": "#4A3B32",
        "primary_shadow": "#2E241E",
        "accent": "#38BDF8",
        "contour": "#231F20",
        "anchor": "notched_left_brass_spectacle",
        "prop": "brass_chronometer",
    },
    "pip": {
        "name": "Pip Mercier",
        "archetype": "Chaotic Catalyst",
        "height_scale": 0.84,
        "head_shape": "circle_wide",
        "torso_shape": "turtleneck_triangle",
        "skin": "#F4D1B6",
        "skin_shadow": "#D8AA88",
        "hair": "#7C2D12",
        "primary": "#334155",
        "primary_shadow": "#1E293B",
        "accent": "#F97316",
        "contour": "#231F20",
        "anchor": "left_crooked_coral_scarf",
        "prop": "receipt_spool",
    },
    "archon": {
        "name": "The Archon",
        "archetype": "Systemic Antagonist",
        "height_scale": 1.15,
        "head_shape": "angular_diamond",
        "torso_shape": "monolith_cloak",
        "skin": "#CBD5E1",
        "skin_shadow": "#94A3B8",
        "hair": "#1E293B",
        "primary": "#1E1B2E",
        "primary_shadow": "#12101D",
        "accent": "#DC2626",
        "contour": "#231F20",
        "anchor": "right_glowing_ocular_dial",
        "prop": "glass_contract",
    },
}


def hex_to_rgba(hx: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hx.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    return (r, g, b, alpha)


def draw_character_pose(
    ctx: cairo.Context,
    char_id: str,
    cx: float,
    ground_y: float,
    scale: float = 1.0,
    pose_step: int = 0,
    emotion: str = "neutral",
    rms_amp: float = 0.0,
    angle: str = "three_quarter_right",
    silhouette_only: bool = False,
    grayscale: bool = False,
    plushie_mode: bool = False,
) -> None:
    """Draw a vector character rig onto a PyCairo context at (cx, ground_y).

    `pose_step` should be `frame_idx // 2` to enforce stepped 12 FPS animation on twos.
    """
    prof = DEFAULT_CAST_PROFILES.get(char_id, DEFAULT_CAST_PROFILES["mira"])
    h_scale = prof["height_scale"] * scale * (0.76 if plushie_mode else 1.0)

    def col(key: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
        if silhouette_only:
            return (0.137, 0.122, 0.125, alpha)  # #231F20 pure silhouette
        r, g, b, a = hex_to_rgba(prof[key], alpha)
        if grayscale:
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            return (lum, lum, lum, a)
        return (r, g, b, a)

    contour_rgba = col("contour", 1.0)

    # Stepped 12-FPS subtle idle breathing & micro-gesture arcs
    t_twos = pose_step / 12.0
    breath_y = math.sin(t_twos * 2.4) * 3.5 * h_scale if angle != "turnaround" else 0.0
    head_tilt = math.sin(t_twos * 1.7) * 0.045 if emotion in ("happy", "confused", "surprised") else math.sin(t_twos * 1.1) * 0.02
    if angle == "turnaround":
        head_tilt = 0.0
    blink_cycle = pose_step % 42
    is_blinking = blink_cycle in (39, 40) and angle != "turnaround"

    # Directional offset for 5-angle turnaround sheet
    face_dx = 0.0
    is_back = False
    if angle == "three_quarter_right":
        face_dx = 10.0 * h_scale
    elif angle == "profile_right":
        face_dx = 22.0 * h_scale
    elif angle == "three_quarter_back":
        face_dx = 10.0 * h_scale
        is_back = True
    elif angle == "back":
        face_dx = 0.0
        is_back = True

    ctx.save()
    ctx.translate(cx, ground_y)

    # Ground cast shadow (skip in pure silhouette / plushie)
    if not silhouette_only and not plushie_mode:
        ctx.save()
        ctx.translate(0, 4 * h_scale)
        ctx.scale(1.0, 0.24)
        ctx.arc(0, 0, 58 * h_scale, 0, 2 * math.pi)
        ctx.set_source_rgba(0.137, 0.122, 0.125, 0.22)
        ctx.fill()
        ctx.restore()

    body_h = (135.0 if not plushie_mode else 95.0) * h_scale
    head_r = (48.0 if not plushie_mode else 58.0) * h_scale
    hip_y = -62.0 * h_scale if not plushie_mode else -26.0 * h_scale
    shoulder_y = hip_y - body_h * 0.72 + breath_y
    neck_y = shoulder_y - 12.0 * h_scale
    head_y = neck_y - head_r * 0.92

    # --- Legs / Boots ---
    ctx.set_line_width(4.0 * h_scale)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    leg_spread = 18.0 * h_scale if angle != "profile_right" else 8.0 * h_scale
    for side in (-1, 1):
        if angle == "profile_right" and side == -1:
            continue
        lx = side * leg_spread
        ctx.move_to(lx * 0.7, hip_y)
        ctx.line_to(lx, -8 * h_scale)
        ctx.line_to(lx + (14 * h_scale if angle in ("three_quarter_right", "profile_right") else side * 10 * h_scale), -4 * h_scale)
        ctx.set_source_rgba(*contour_rgba)
        ctx.set_line_width(10.0 * h_scale if plushie_mode else 8.5 * h_scale)
        ctx.stroke()

    # --- Torso Shape Grammar ---
    ctx.save()
    if prof["torso_shape"] == "monolith_cloak":
        top_w = 46 * h_scale if angle != "profile_right" else 28 * h_scale
        bot_w = 72 * h_scale if angle != "profile_right" else 42 * h_scale
        ctx.move_to(-top_w, shoulder_y)
        ctx.line_to(top_w, shoulder_y)
        ctx.line_to(bot_w, hip_y + 38 * h_scale)
        ctx.line_to(-bot_w, hip_y + 38 * h_scale)
        ctx.close_path()
    elif prof["torso_shape"] == "square_vest":
        w = 44 * h_scale if angle != "profile_right" else 28 * h_scale
        ctx.rectangle(-w, shoulder_y, w * 2, (hip_y + 18 * h_scale) - shoulder_y)
    elif prof["torso_shape"] == "turtleneck_triangle":
        top_w = 50 * h_scale if angle != "profile_right" else 30 * h_scale
        bot_w = 34 * h_scale if angle != "profile_right" else 22 * h_scale
        ctx.move_to(-top_w, shoulder_y)
        ctx.line_to(top_w, shoulder_y)
        ctx.line_to(bot_w, hip_y + 16 * h_scale)
        ctx.line_to(-bot_w, hip_y + 16 * h_scale)
        ctx.close_path()
    else:  # coat_trapezoid (Mira)
        top_w = 36 * h_scale if angle != "profile_right" else 24 * h_scale
        bot_w = 54 * h_scale if angle != "profile_right" else 32 * h_scale
        ctx.move_to(-top_w, shoulder_y)
        ctx.line_to(top_w, shoulder_y)
        ctx.line_to(bot_w, hip_y + 24 * h_scale)
        ctx.line_to(-bot_w, hip_y + 24 * h_scale)
        ctx.close_path()

    ctx.set_source_rgba(*col("primary"))
    ctx.fill_preserve()

    # Crisp single cel-shadow plane on left edge (light from upper right)
    if not silhouette_only:
        ctx.save()
        ctx.clip_preserve()
        ctx.rectangle(-120 * h_scale, shoulder_y - 10 * h_scale, 108 * h_scale, body_h * 1.4)
        ctx.set_source_rgba(*col("primary_shadow", 0.72))
        ctx.fill()
        ctx.restore()

    ctx.set_source_rgba(*contour_rgba)
    ctx.set_line_width(4.2 * h_scale)
    ctx.stroke()
    ctx.restore()

    # --- Asymmetric Anchor Details on Torso ---
    if char_id == "mira" and not is_back:
        # Left lapel amber pin
        ctx.arc(-18 * h_scale + face_dx * 0.25, shoulder_y + 26 * h_scale, 7.5 * h_scale, 0, 2 * math.pi)
        ctx.set_source_rgba(*col("accent"))
        ctx.fill_preserve()
        ctx.set_source_rgba(*contour_rgba)
        ctx.set_line_width(2.5 * h_scale)
        ctx.stroke()

    if char_id == "pip":
        # Long crooked coral scarf strictly trailing off the LEFT shoulder (silhouette anchor!)
        ctx.save()
        sway = math.sin(t_twos * 2.8) * 6.0 * h_scale if angle != "turnaround" else 0.0
        ctx.move_to(-32 * h_scale, shoulder_y + 6 * h_scale)
        ctx.curve_to(
            -68 * h_scale,
            shoulder_y + 18 * h_scale,
            -78 * h_scale + sway,
            shoulder_y + 72 * h_scale,
            -54 * h_scale + sway,
            shoulder_y + 112 * h_scale,
        )
        ctx.line_to(-36 * h_scale + sway, shoulder_y + 104 * h_scale)
        ctx.curve_to(
            -54 * h_scale + sway,
            shoulder_y + 64 * h_scale,
            -46 * h_scale,
            shoulder_y + 30 * h_scale,
            -18 * h_scale,
            shoulder_y + 16 * h_scale,
        )
        ctx.close_path()
        ctx.set_source_rgba(*col("accent"))
        ctx.fill_preserve()
        ctx.set_source_rgba(*contour_rgba)
        ctx.set_line_width(3.4 * h_scale)
        ctx.stroke()
        ctx.restore()

    # --- Articulated Arms & Expressive Gestures ---
    gesture_lift = (math.sin(t_twos * 3.1) * 14.0 if rms_amp > 0.15 else math.sin(t_twos * 1.4) * 4.0) * h_scale
    if angle == "turnaround":
        gesture_lift = 0.0
    if not plushie_mode:
        # Left arm
        if angle != "profile_right":
            ctx.move_to(-36 * h_scale, shoulder_y + 10 * h_scale)
            ctx.line_to(-54 * h_scale, shoulder_y + 52 * h_scale)
            ctx.line_to(-40 * h_scale, shoulder_y + 82 * h_scale - gesture_lift * 0.4)
            ctx.set_source_rgba(*contour_rgba)
            ctx.set_line_width(8.5 * h_scale)
            ctx.stroke()
        # Right arm (holds prop or gestures actively)
        rx = 36 * h_scale if angle != "profile_right" else 8 * h_scale
        ctx.move_to(rx, shoulder_y + 10 * h_scale)
        ctx.line_to(rx + 22 * h_scale, shoulder_y + 48 * h_scale - gesture_lift * 0.5)
        ctx.line_to(rx + 38 * h_scale, shoulder_y + 34 * h_scale - gesture_lift)
        ctx.set_source_rgba(*contour_rgba)
        ctx.set_line_width(8.5 * h_scale)
        ctx.stroke()

        # Signature prop silhouette at hand tip
        px, py = rx + 40 * h_scale, shoulder_y + 30 * h_scale - gesture_lift
        if char_id == "mira":
            ctx.save()
            ctx.translate(px, py)
            ctx.rotate(-0.2)
            ctx.rectangle(-10 * h_scale, -14 * h_scale, 22 * h_scale, 28 * h_scale)
            ctx.set_source_rgba(*col("accent"))
            ctx.fill_preserve()
            ctx.set_source_rgba(*contour_rgba)
            ctx.set_line_width(2.5 * h_scale)
            ctx.stroke()
            ctx.restore()
        elif char_id == "aldous":
            ctx.arc(px + 4 * h_scale, py + 4 * h_scale, 11 * h_scale, 0, 2 * math.pi)
            ctx.set_source_rgba(*col("accent"))
            ctx.fill_preserve()
            ctx.set_source_rgba(*contour_rgba)
            ctx.set_line_width(2.5 * h_scale)
            ctx.stroke()

    # --- Head & Shape Language ---
    ctx.save()
    ctx.translate(0, head_y)
    ctx.rotate(head_tilt)

    if prof["head_shape"] == "rounded_square":
        hw, hh = head_r * 0.88, head_r * 0.96
        r_c = 14 * h_scale
        ctx.new_sub_path()
        ctx.arc(hw - r_c, -hh + r_c, r_c, -math.pi / 2, 0)
        ctx.arc(hw - r_c, hh - r_c, r_c, 0, math.pi / 2)
        ctx.arc(-hw + r_c, hh - r_c, r_c, math.pi / 2, math.pi)
        ctx.arc(-hw + r_c, -hh + r_c, r_c, math.pi, 3 * math.pi / 2)
        ctx.close_path()
    elif prof["head_shape"] == "angular_diamond":
        ctx.move_to(0, -head_r * 1.18)
        ctx.line_to(head_r * 0.82, -head_r * 0.15)
        ctx.line_to(head_r * 0.56, head_r * 0.96)
        ctx.line_to(0, head_r * 1.08)
        ctx.line_to(-head_r * 0.56, head_r * 0.96)
        ctx.line_to(-head_r * 0.82, -head_r * 0.15)
        ctx.close_path()
    elif prof["head_shape"] == "circle_wide":
        ctx.save()
        ctx.scale(1.08, 0.94)
        ctx.arc(0, 0, head_r, 0, 2 * math.pi)
        ctx.restore()
    else:
        ctx.arc(0, 0, head_r, 0, 2 * math.pi)

    ctx.set_source_rgba(*col("skin"))
    ctx.fill_preserve()

    # Crisp face cel-shadow
    if not silhouette_only:
        ctx.save()
        ctx.clip_preserve()
        ctx.rectangle(-head_r * 1.4, -head_r * 1.4, head_r * 0.95, head_r * 2.8)
        ctx.set_source_rgba(*col("skin_shadow", 0.6))
        ctx.fill()
        ctx.restore()

    ctx.set_source_rgba(*contour_rgba)
    ctx.set_line_width(4.2 * h_scale)
    ctx.stroke()

    # Hair / Silhouette Crown
    ctx.save()
    if char_id == "mira":
        # Swept asymmetric bob + left ear silver hoop
        ctx.move_to(-head_r * 1.02, -6 * h_scale)
        ctx.curve_to(-head_r * 1.06, -head_r * 1.24, head_r * 0.88, -head_r * 1.25, head_r * 1.02, -10 * h_scale)
        ctx.curve_to(head_r * 0.4, -head_r * 0.72, -head_r * 0.45, -head_r * 0.52, -head_r * 0.95, 22 * h_scale)
        ctx.close_path()
        ctx.set_source_rgba(*col("hair"))
        ctx.fill_preserve()
        ctx.set_source_rgba(*contour_rgba)
        ctx.set_line_width(3.2 * h_scale)
        ctx.stroke()
        # Left silver hoop anchor
        if angle != "profile_right":
            ctx.arc(-head_r * 0.98, 12 * h_scale, 8.5 * h_scale, 0, 2 * math.pi)
            ctx.set_source_rgba(*col("accent") if not silhouette_only else contour_rgba)
            ctx.set_line_width(3.0 * h_scale)
            ctx.stroke()
    elif char_id == "pip":
        # Bouncy cowlick spike (instant silhouette identifier!)
        ctx.move_to(-22 * h_scale, -head_r * 0.88)
        ctx.line_to(-6 * h_scale, -head_r * 1.45)
        ctx.line_to(16 * h_scale, -head_r * 0.95)
        ctx.line_to(26 * h_scale, -head_r * 1.26)
        ctx.line_to(34 * h_scale, -head_r * 0.78)
        ctx.close_path()
        ctx.set_source_rgba(*col("hair"))
        ctx.fill_preserve()
        ctx.set_source_rgba(*contour_rgba)
        ctx.set_line_width(3.2 * h_scale)
        ctx.stroke()
    elif char_id == "aldous":
        # Distinguished side-parted crest & brows
        ctx.arc(0, -head_r * 0.35, head_r * 0.92, math.pi * 1.05, math.pi * 1.95)
        ctx.close_path()
        ctx.set_source_rgba(*col("hair"))
        ctx.fill_preserve()
        ctx.set_source_rgba(*contour_rgba)
        ctx.set_line_width(3.0 * h_scale)
        ctx.stroke()
    else:  # archon
        # High pointed hood / swept angular crown
        ctx.move_to(-head_r * 0.88, -head_r * 0.25)
        ctx.line_to(0, -head_r * 1.38)
        ctx.line_to(head_r * 0.88, -head_r * 0.25)
        ctx.line_to(0, -head_r * 0.55)
        ctx.close_path()
        ctx.set_source_rgba(*col("hair"))
        ctx.fill_preserve()
        ctx.set_source_rgba(*contour_rgba)
        ctx.set_line_width(3.2 * h_scale)
        ctx.stroke()
    ctx.restore()

    # Back views hide face details
    if is_back and not silhouette_only:
        ctx.arc(0, 0, head_r * 0.95, 0, 2 * math.pi)
        ctx.set_source_rgba(*col("hair"))
        ctx.fill_preserve()
        ctx.set_source_rgba(*contour_rgba)
        ctx.set_line_width(3.5 * h_scale)
        ctx.stroke()
    elif not is_back and not silhouette_only:
        # Eyes, Brows & Micro-Expressions
        eye_y = -6 * h_scale
        eye_sep = 17 * h_scale if angle != "profile_right" else 4 * h_scale
        eye_positions = [face_dx + eye_sep] if angle == "profile_right" else [face_dx - eye_sep, face_dx + eye_sep]

        for idx_e, ex in enumerate(eye_positions):
            if is_blinking:
                ctx.move_to(ex - 7 * h_scale, eye_y)
                ctx.line_to(ex + 7 * h_scale, eye_y)
                ctx.set_source_rgba(*contour_rgba)
                ctx.set_line_width(3.0 * h_scale)
                ctx.stroke()
            else:
                er = (7.2 if emotion != "surprised" else 9.2) * h_scale
                ctx.arc(ex, eye_y, er, 0, 2 * math.pi)
                ctx.set_source_rgba(0.98, 0.97, 0.95, 1.0)
                ctx.fill_preserve()
                ctx.set_source_rgba(*contour_rgba)
                ctx.set_line_width(2.4 * h_scale)
                ctx.stroke()
                # Pupil
                ctx.arc(ex + (2.0 * h_scale if face_dx > 0 else 0), eye_y, er * 0.45, 0, 2 * math.pi)
                ctx.set_source_rgba(*contour_rgba)
                ctx.fill()

            # Brows per emotion
            brow_y = eye_y - 13 * h_scale
            tilt = 0.0
            if emotion == "angry":
                tilt = 4.5 * h_scale if idx_e == 0 else -4.5 * h_scale
            elif emotion in ("sad", "confused"):
                tilt = -4.0 * h_scale if idx_e == 0 else (4.0 * h_scale if emotion == "sad" else 0.0)
            elif emotion == "surprised":
                brow_y -= 4.0 * h_scale
            ctx.move_to(ex - 8 * h_scale, brow_y - tilt)
            ctx.line_to(ex + 8 * h_scale, brow_y + tilt)
            ctx.set_source_rgba(*contour_rgba)
            ctx.set_line_width(3.2 * h_scale)
            ctx.stroke()

        # Aldous Asymmetric Notched Spectacle & Archon Glowing Right Ocular Dial
        if char_id == "aldous":
            for idx_e, ex in enumerate(eye_positions):
                ctx.arc(ex, eye_y, 12.5 * h_scale, 0, 2 * math.pi)
                ctx.set_source_rgba(*col("accent") if idx_e == 0 else contour_rgba)
                ctx.set_line_width(2.6 * h_scale)
                ctx.stroke()
        elif char_id == "archon":
            ex = eye_positions[-1]
            ctx.arc(ex, eye_y, 13 * h_scale, 0, 2 * math.pi)
            ctx.set_source_rgba(*col("accent", 0.85))
            ctx.set_line_width(3.2 * h_scale)
            ctx.stroke()

        # Mouth Viseme (driven by RMS audio amplitude + emotion)
        mx = face_dx
        my = 20 * h_scale
        open_h = min(13.0, rms_amp * 14.0) * h_scale
        ctx.set_source_rgba(*contour_rgba)
        ctx.set_line_width(3.0 * h_scale)
        if open_h > 2.2 * h_scale or emotion == "surprised":
            oh = max(open_h, 7.0 * h_scale) if emotion == "surprised" else open_h
            ctx.save()
            ctx.translate(mx, my)
            ctx.scale(1.0, oh / (10.0 * h_scale))
            ctx.arc(0, 0, 9.5 * h_scale, 0, 2 * math.pi)
            ctx.restore()
            ctx.set_source_rgba(0.35, 0.12, 0.12, 1.0)
            ctx.fill_preserve()
            ctx.set_source_rgba(*contour_rgba)
            ctx.stroke()
        elif emotion == "happy":
            ctx.arc(mx, my - 3 * h_scale, 11 * h_scale, 0.15 * math.pi, 0.85 * math.pi)
            ctx.stroke()
        elif emotion in ("sad", "angry"):
            ctx.arc(mx, my + 7 * h_scale, 10 * h_scale, 1.15 * math.pi, 1.85 * math.pi)
            ctx.stroke()
        else:
            ctx.move_to(mx - 9 * h_scale, my)
            ctx.line_to(mx + 9 * h_scale, my)
            ctx.stroke()

    ctx.restore()  # end head
    ctx.restore()  # end character


def _render_cairo_to_pil(w: int, h: int, bg_hex: str, fn) -> Image.Image:
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    ctx.set_source_rgba(*hex_to_rgba(bg_hex, 1.0))
    ctx.paint()
    fn(ctx)
    buf = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((h, w, 4)).copy()
    # Cairo ARGB32 on little-endian is BGRA -> convert to RGB
    rgb = buf[:, :, [2, 1, 0]]
    return Image.fromarray(rgb, mode="RGB")


def export_studio_bible_sheets(assets_dir: Path) -> dict[str, str]:
    """Generate Tab 3 & Tab 6 Studio Bible visual proofs (Turnarounds, Silhouettes, Expressions, Plushie Gate)."""
    assets_dir.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default()
    cast = ["mira", "aldous", "pip", "archon"]
    angles = ["front", "three_quarter_right", "profile_right", "three_quarter_back", "back"]

    # 1. Cast Lineup & 5-Angle Turnaround Sheet
    w1, h1 = 1920, 1420
    def _draw_turnaround(ctx: cairo.Context) -> None:
        for r, cid in enumerate(cast):
            gy = 310 + r * 335
            ctx.move_to(80, gy)
            ctx.line_to(1840, gy)
            ctx.set_source_rgba(0.137, 0.122, 0.125, 0.18)
            ctx.set_line_width(1.5)
            ctx.stroke()
            for c, ang in enumerate(angles):
                draw_character_pose(ctx, cid, 240 + c * 360, gy, scale=0.86, angle=ang, pose_step=0)

    im1 = _render_cairo_to_pil(w1, h1, "#F4EFE6", _draw_turnaround)
    d1 = ImageDraw.Draw(im1)
    d1.text((40, 22), "TAB 3: 5-ANGLE TURNAROUND & PROPORTION LINEUP (WARM CHARCOAL #231F20 CONTOURS)", fill="#231F20", font=font)
    for c, ang in enumerate(angles):
        d1.text((195 + c * 360, 48), ang.upper(), fill="#475569", font=font)
    p1 = assets_dir / "cast_lineup_turnarounds.png"
    im1.save(p1)

    # 2. Pure Black Silhouette & Grayscale Proof
    w2, h2 = 1600, 760
    def _draw_sil(ctx: cairo.Context) -> None:
        for idx, cid in enumerate(cast):
            draw_character_pose(ctx, cid, 220 + idx * 380, 350, scale=0.9, silhouette_only=True)
            draw_character_pose(ctx, cid, 220 + idx * 380, 710, scale=0.9, grayscale=True)

    im2 = _render_cairo_to_pil(w2, h2, "#F8FAFC", _draw_sil)
    d2 = ImageDraw.Draw(im2)
    d2.text((40, 20), "TAB 3: PURE CHARCOAL SILHOUETTE TEST (TOP) & GRAYSCALE VALUE TEST (BOTTOM)", fill="#231F20", font=font)
    p2 = assets_dir / "pure_black_silhouette_grayscale_proof.png"
    im2.save(p2)

    # 3. 6-State Expression Matrix
    emotions = ["happy", "sad", "angry", "surprised", "confused", "neutral"]
    w3, h3 = 1800, 1120
    def _draw_expr(ctx: cairo.Context) -> None:
        for r, cid in enumerate(cast):
            for c, emo in enumerate(emotions):
                draw_character_pose(ctx, cid, 170 + c * 290, 265 + r * 265, scale=0.76, emotion=emo, rms_amp=0.35 if emo == "happy" else 0.0)

    im3 = _render_cairo_to_pil(w3, h3, "#F4EFE6", _draw_expr)
    d3 = ImageDraw.Draw(im3)
    d3.text((40, 18), "TAB 3: 6-STATE EXPRESSION & MICRO-EXPRESSION MATRIX", fill="#231F20", font=font)
    for c, emo in enumerate(emotions):
        d3.text((140 + c * 290, 42), emo.upper(), fill="#1E293B", font=font)
    p3 = assets_dir / "expression_matrix_6states.png"
    im3.save(p3)

    # 4. Tab 6 Plushie & Shelf Gate Proof (Plushie silhouette + 32x32 badge downscale)
    w4, h4 = 1600, 580
    def _draw_plush(ctx: cairo.Context) -> None:
        for idx, cid in enumerate(cast):
            draw_character_pose(ctx, cid, 220 + idx * 380, 390, scale=1.05, emotion="happy", plushie_mode=True)

    im4 = _render_cairo_to_pil(w4, h4, "#EFE9DF", _draw_plush)
    # Add 32x32 badge downscale preview beneath each plushie
    for idx, cid in enumerate(cast):
        crop = im4.crop((80 + idx * 380, 90, 360 + idx * 380, 370)).resize((32, 32), Image.Resampling.LANCZOS)
        im4.paste(crop.resize((64, 64), Image.Resampling.NEAREST), (188 + idx * 380, 440))
    d4 = ImageDraw.Draw(im4)
    d4.text((40, 20), "TAB 6: PLUSHIE & SHELF GATE (10-INCH PLUSHIE PROPORTIONS + 32x32 BADGE LEGIBILITY)", fill="#231F20", font=font)
    p4 = assets_dir / "plushie_shelf_gate_proof.png"
    im4.save(p4)

    return {
        "cast_lineup_turnarounds": str(p1),
        "pure_black_silhouette_grayscale_proof": str(p2),
        "expression_matrix_6states": str(p3),
        "plushie_shelf_gate_proof": str(p4),
    }
