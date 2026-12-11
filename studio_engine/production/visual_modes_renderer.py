"""Pedagogical 6-Mode Vector Scene Renderer animated on twos (12 FPS) in PyCairo."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import cairo
import numpy as np

from studio_engine.production.rig_2d_on_twos import CHARCOAL_CONTOUR_HEX, draw_character_pose, hex_to_rgba


def _draw_rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w / 2.0, h / 2.0)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def _wrap_text(ctx: cairo.Context, text: str, max_w: float) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if ctx.text_extents(test).width <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _draw_card_text(ctx: cairo.Context, text: str, x: float, y: float, max_w: float, size: float, bold: bool = False, color=(0.95, 0.96, 0.98, 1.0), line_h: float = 1.28) -> float:
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ctx.set_source_rgba(*color)
    lines = _wrap_text(ctx, text, max_w)
    cy = y
    for line in lines:
        ctx.move_to(x, cy)
        ctx.show_text(line)
        cy += size * line_h
    return cy


def _render_character_performance(ctx: cairo.Context, w: int, h: int, scene: dict[str, Any], pose_step: int, scene_t: float, rms: float, accent_hex: str) -> None:
    payload = scene.get("visual_payload", {})
    cast_ids = payload.get("characters", ["mira"])
    emotions = payload.get("emotions", {})
    vertical = h > w

    # Subtle architectural stage plinth & volumetric light ray
    ctx.save()
    ctx.move_to(w * 0.15, 0)
    ctx.line_to(w * 0.55, 0)
    ctx.line_to(w * 0.85, h)
    ctx.line_to(w * 0.05, h)
    ctx.close_path()
    ctx.set_source_rgba(*hex_to_rgba(accent_hex, 0.08))
    ctx.fill()
    ctx.restore()

    ground_y = h * (0.76 if not vertical else 0.72)
    if len(cast_ids) == 1:
        draw_character_pose(
            ctx,
            cast_ids[0],
            w * 0.50,
            ground_y,
            scale=(1.35 if not vertical else 1.25),
            pose_step=pose_step,
            emotion=emotions.get(cast_ids[0], "neutral"),
            rms_amp=rms,
            angle="three_quarter_right",
        )
    else:
        spacing = w * (0.23 if not vertical else 0.25)
        for idx, cid in enumerate(cast_ids[:2]):
            cx = w * 0.50 + (-spacing if idx == 0 else spacing)
            draw_character_pose(
                ctx,
                cid,
                cx,
                ground_y,
                scale=(1.22 if not vertical else 1.05),
                pose_step=pose_step + idx * 7,
                emotion=emotions.get(cid, "neutral"),
                rms_amp=rms if idx == 0 else rms * 0.25,
                angle="three_quarter_right" if idx == 0 else "front",
            )

    # Diegetic callout banner top-left (never colliding with bottom subtitle zone)
    callout = payload.get("callout_label")
    if callout:
        bx, by = w * 0.05, h * 0.08
        _draw_rounded_rect(ctx, bx, by, min(w * 0.48, 720), 62, 10)
        ctx.set_source_rgba(0.06, 0.09, 0.14, 0.82)
        ctx.fill_preserve()
        ctx.set_source_rgba(*hex_to_rgba(accent_hex, 0.9))
        ctx.set_line_width(3.0)
        ctx.stroke()
        _draw_card_text(ctx, str(callout).upper(), bx + 20, by + 40, 660, 24, bold=True, color=hex_to_rgba(accent_hex, 1.0))


def _render_isometric_diagram(ctx: cairo.Context, w: int, h: int, scene: dict[str, Any], pose_step: int, scene_t: float, rms: float, accent_hex: str) -> None:
    """Mode 2: Pedagogical animated system mechanism (nodes, moving flow pulses, causal feedback loop)."""
    payload = scene.get("visual_payload", {})
    title = payload.get("diagram_title", "SYSTEM MECHANISM")
    nodes = payload.get("nodes", [
        {"label": "DEFAULT FRICTION", "metric": "38% DROP"},
        {"label": "SUNKEN EFFORT", "metric": "4.2 STEPS"},
        {"label": "CAPTIVE MARGIN", "metric": "+$1.9B/YR"},
    ])
    vertical = h > w

    # Floating translucent drafting board
    bx, by = w * 0.08, h * 0.10
    bw, bh = w * 0.84, h * 0.68
    _draw_rounded_rect(ctx, bx, by, bw, bh, 18)
    ctx.set_source_rgba(0.06, 0.09, 0.15, 0.86)
    ctx.fill_preserve()
    ctx.set_source_rgba(*hex_to_rgba(CHARCOAL_CONTOUR_HEX, 1.0))
    ctx.set_line_width(5.0)
    ctx.stroke()

    # Isometric grid lines
    ctx.save()
    ctx.clip() if False else None
    ctx.set_source_rgba(0.58, 0.64, 0.72, 0.10)
    ctx.set_line_width(1.2)
    for gx in range(int(bx), int(bx + bw), 48):
        ctx.move_to(gx, by)
        ctx.line_to(gx - 80, by + bh)
        ctx.stroke()
    ctx.restore()

    _draw_card_text(ctx, title.upper(), bx + 36, by + 56, bw - 72, 30 if not vertical else 26, bold=True, color=hex_to_rgba(accent_hex, 1.0))

    n_count = max(1, min(len(nodes), 4))
    centers = []
    for i in range(n_count):
        if not vertical:
            nx = bx + bw * (0.18 + i * (0.64 / max(1, n_count - 1)))
            ny = by + bh * (0.52 + (0.07 if i % 2 else -0.07))
        else:
            nx = bx + bw * 0.50
            ny = by + bh * (0.28 + i * 0.24)
        centers.append((nx, ny))

    # Animated causal pipes & flowing data pulses (12 FPS stepped)
    t_twos = pose_step / 12.0
    for i in range(len(centers) - 1):
        x0, y0 = centers[i]
        x1, y1 = centers[i + 1]
        ctx.move_to(x0, y0)
        ctx.line_to(x1, y1)
        ctx.set_source_rgba(*hex_to_rgba(accent_hex, 0.65))
        ctx.set_line_width(6.0)
        ctx.stroke()
        # Flowing packet
        u = (t_twos * 0.85 + i * 0.33) % 1.0
        px = x0 + (x1 - x0) * u
        py = y0 + (y1 - y0) * u
        ctx.arc(px, py, 10.0, 0, 2 * math.pi)
        ctx.set_source_rgba(0.99, 0.96, 0.86, 1.0)
        ctx.fill()

    # Feedback arc back to node 0
    if len(centers) >= 2 and not vertical:
        x0, y0 = centers[-1]
        x1, y1 = centers[0]
        ctx.move_to(x0, y0 + 60)
        ctx.curve_to(x0 - 80, by + bh - 35, x1 + 80, by + bh - 35, x1, y1 + 60)
        ctx.set_dash([10.0, 8.0])
        ctx.set_source_rgba(0.95, 0.45, 0.22, 0.72)
        ctx.set_line_width(3.5)
        ctx.stroke()
        ctx.set_dash([])

    # Isometric diamond/card blocks
    card_w, card_h = (255, 130) if not vertical else (460, 105)
    for i, node in enumerate(nodes[:n_count]):
        cx, cy = centers[i]
        pulse = 1.0 + 0.025 * math.sin(t_twos * 3.0 + i * 1.3)
        cw, ch = card_w * pulse, card_h * pulse
        _draw_rounded_rect(ctx, cx - cw / 2, cy - ch / 2, cw, ch, 14)
        ctx.set_source_rgba(0.11, 0.16, 0.24, 0.96)
        ctx.fill_preserve()
        ctx.set_source_rgba(*hex_to_rgba(accent_hex if i == n_count - 1 else "#94A3B8", 1.0))
        ctx.set_line_width(4.0)
        ctx.stroke()
        _draw_card_text(ctx, node.get("label", ""), cx - cw / 2 + 20, cy - 16, cw - 40, 22, bold=True)
        _draw_card_text(ctx, node.get("metric", ""), cx - cw / 2 + 20, cy + 28, cw - 40, 26, bold=True, color=hex_to_rgba(accent_hex, 1.0))

    # Mini character host at bottom right corner reacting to diagram
    if not vertical:
        draw_character_pose(ctx, payload.get("host_char", "aldous"), bx + bw - 70, by + bh + 18, scale=0.62, pose_step=pose_step, emotion="surprised", rms_amp=rms)


def _render_animated_map(ctx: cairo.Context, w: int, h: int, scene: dict[str, Any], pose_step: int, scene_t: float, rms: float, accent_hex: str) -> None:
    """Mode 3: Animated Map & Spatial Trajectory network."""
    payload = scene.get("visual_payload", {})
    title = payload.get("map_title", "GLOBAL TRAJECTORY & COST SPREAD")
    points = payload.get("points", [
        {"name": "NY / US", "x": 0.24, "y": 0.42, "value": "$1,420/yr"},
        {"name": "LONDON / UK", "x": 0.46, "y": 0.34, "value": "$980/yr"},
        {"name": "BERLIN / EU", "x": 0.56, "y": 0.38, "value": "$890/yr"},
        {"name": "TOKYO / JP", "x": 0.78, "y": 0.46, "value": "$1,110/yr"},
    ])
    t_twos = pose_step / 12.0

    bx, by, bw, bh = w * 0.07, h * 0.10, w * 0.86, h * 0.70
    _draw_rounded_rect(ctx, bx, by, bw, bh, 18)
    ctx.set_source_rgba(0.05, 0.08, 0.13, 0.84)
    ctx.fill_preserve()
    ctx.set_source_rgba(*hex_to_rgba(CHARCOAL_CONTOUR_HEX, 1.0))
    ctx.set_line_width(5.0)
    ctx.stroke()

    # Latitude/Longitude cartographic lines
    ctx.set_source_rgba(0.22, 0.74, 0.97, 0.14)
    ctx.set_line_width(1.2)
    for gy in range(1, 6):
        y_line = by + bh * (gy / 6.0)
        ctx.move_to(bx + 20, y_line)
        ctx.line_to(bx + bw - 20, y_line)
        ctx.stroke()
    for gx in range(1, 9):
        x_line = bx + bw * (gx / 9.0)
        ctx.move_to(x_line, by + 20)
        ctx.line_to(x_line, by + bh - 20)
        ctx.stroke()

    _draw_card_text(ctx, title.upper(), bx + 36, by + 54, bw - 72, 28, bold=True, color=hex_to_rgba(accent_hex, 1.0))

    coords = [(bx + p["x"] * bw, by + p["y"] * bh) for p in points]
    # Animated curved trajectories
    for i in range(len(coords) - 1):
        x0, y0 = coords[i]
        x1, y1 = coords[i + 1]
        cx_mid, cy_mid = (x0 + x1) * 0.5, min(y0, y1) - 70
        ctx.move_to(x0, y0)
        ctx.curve_to(cx_mid, cy_mid, cx_mid, cy_mid, x1, y1)
        ctx.set_source_rgba(*hex_to_rgba(accent_hex, 0.75))
        ctx.set_line_width(4.5)
        ctx.stroke()
        u = (t_twos * 0.75 + i * 0.25) % 1.0
        # Quadratic/cubic midpoint approximation
        px = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx_mid + u ** 2 * x1
        py = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy_mid + u ** 2 * y1
        ctx.arc(px, py, 8.0, 0, 2 * math.pi)
        ctx.set_source_rgba(1.0, 0.98, 0.90, 1.0)
        ctx.fill()

    for idx, p in enumerate(points):
        px, py = coords[idx]
        ring_r = 14.0 + ((t_twos * 18.0 + idx * 7.0) % 24.0)
        alpha = max(0.0, 1.0 - (ring_r - 14.0) / 24.0)
        ctx.arc(px, py, ring_r, 0, 2 * math.pi)
        ctx.set_source_rgba(*hex_to_rgba(accent_hex, alpha * 0.75))
        ctx.set_line_width(2.5)
        ctx.stroke()

        ctx.arc(px, py, 10.0, 0, 2 * math.pi)
        ctx.set_source_rgba(*hex_to_rgba(accent_hex, 1.0))
        ctx.fill_preserve()
        ctx.set_source_rgba(*hex_to_rgba(CHARCOAL_CONTOUR_HEX, 1.0))
        ctx.set_line_width(2.5)
        ctx.stroke()

        _draw_rounded_rect(ctx, px - 72, py + 18, 152, 54, 8)
        ctx.set_source_rgba(0.09, 0.13, 0.20, 0.92)
        ctx.fill()
        _draw_card_text(ctx, p["name"], px - 60, py + 39, 130, 16, bold=True)
        _draw_card_text(ctx, p["value"], px - 60, py + 61, 130, 18, bold=True, color=hex_to_rgba(accent_hex, 1.0))


def _render_evidence_board(ctx: cairo.Context, w: int, h: int, scene: dict[str, Any], pose_step: int, scene_t: float, rms: float, accent_hex: str) -> None:
    """Mode 4: Tactile Evidence Board with pinned Claim-Graph documents & red-ink thread."""
    payload = scene.get("visual_payload", {})
    cards = payload.get("cards", [
        {"claim_id": "CLM-01", "headline": "FTC Dark Patterns Staff Report", "stat": "4-7x Cancel Friction", "source": "FTC 2022"},
        {"claim_id": "CLM-02", "headline": "NBER Subscription Inertia Study", "stat": "+14% Silent Renewals", "source": "Einav et al."},
        {"claim_id": "CLM-03", "headline": "EU Digital Services Act Audit", "stat": "97% EU Sites Flagged", "source": "EC 2023"},
    ])
    vertical = h > w
    t_twos = pose_step / 12.0

    bx, by, bw, bh = w * 0.06, h * 0.09, w * 0.88, h * 0.72
    _draw_rounded_rect(ctx, bx, by, bw, bh, 16)
    ctx.set_source_rgba(0.14, 0.11, 0.10, 0.88)
    ctx.fill_preserve()
    ctx.set_source_rgba(*hex_to_rgba(CHARCOAL_CONTOUR_HEX, 1.0))
    ctx.set_line_width(6.0)
    ctx.stroke()

    _draw_card_text(ctx, "PRIMARY EVIDENCE DOSSIER (VERIFIED CLAIM-GRAPH)", bx + 34, by + 50, bw - 68, 25, bold=True, color=hex_to_rgba(accent_hex, 1.0))

    n_cards = min(3, len(cards))
    positions = []
    for i in range(n_cards):
        if not vertical:
            cx = bx + bw * (0.06 + i * 0.31)
            cy = by + bh * (0.20 + (0.08 if i == 1 else 0.0))
            cw, ch = bw * 0.27, bh * 0.64
        else:
            cx = bx + bw * 0.08
            cy = by + bh * (0.14 + i * 0.27)
            cw, ch = bw * 0.84, bh * 0.23
        positions.append((cx, cy, cw, ch))

    # Red-ink string connecting evidence pins
    for i in range(n_cards - 1):
        x0, y0, cw0, _ = positions[i]
        x1, y1, cw1, _ = positions[i + 1]
        ctx.move_to(x0 + cw0 * 0.5, y0 + 22)
        ctx.curve_to(x0 + cw0 * 0.75, y0 + 70, x1 + cw1 * 0.25, y1 + 70, x1 + cw1 * 0.5, y1 + 22)
        ctx.set_source_rgba(0.86, 0.15, 0.15, 0.88)
        ctx.set_line_width(4.0)
        ctx.stroke()

    for i, card in enumerate(cards[:n_cards]):
        cx, cy, cw, ch = positions[i]
        tilt = (-0.025 if i % 2 == 0 else 0.025) + 0.008 * math.sin(t_twos * 2.0 + i)
        ctx.save()
        ctx.translate(cx + cw / 2, cy + ch / 2)
        ctx.rotate(tilt)
        _draw_rounded_rect(ctx, -cw / 2, -ch / 2, cw, ch, 8)
        ctx.set_source_rgba(0.95, 0.92, 0.85, 0.98)  # Warm archival paper card
        ctx.fill_preserve()
        ctx.set_source_rgba(*hex_to_rgba(CHARCOAL_CONTOUR_HEX, 1.0))
        ctx.set_line_width(3.5)
        ctx.stroke()

        # Brass/Red Pushpin
        ctx.arc(0, -ch / 2 + 22, 9.0, 0, 2 * math.pi)
        ctx.set_source_rgba(0.86, 0.15, 0.15, 1.0)
        ctx.fill_preserve()
        ctx.set_source_rgba(*hex_to_rgba(CHARCOAL_CONTOUR_HEX, 1.0))
        ctx.set_line_width(2.0)
        ctx.stroke()

        pad = 22
        _draw_card_text(ctx, card.get("claim_id", "CLM"), -cw / 2 + pad, -ch / 2 + 52, cw - 2 * pad, 16, bold=True, color=(0.75, 0.16, 0.12, 1.0))
        _draw_card_text(ctx, card.get("headline", ""), -cw / 2 + pad, -ch / 2 + 86, cw - 2 * pad, 20, bold=True, color=hex_to_rgba(CHARCOAL_CONTOUR_HEX, 1.0))
        _draw_card_text(ctx, card.get("stat", ""), -cw / 2 + pad, 10, cw - 2 * pad, 26, bold=True, color=(0.08, 0.35, 0.45, 1.0))
        _draw_card_text(ctx, f"Source: {card.get('source', '')}", -cw / 2 + pad, ch / 2 - 28, cw - 2 * pad, 15, bold=False, color=(0.30, 0.33, 0.38, 1.0))
        ctx.restore()


def _render_kinetic_data(ctx: cairo.Context, w: int, h: int, scene: dict[str, Any], pose_step: int, scene_t: float, rms: float, accent_hex: str) -> None:
    """Mode 5: Kinetic Typography & Animated Data Bars."""
    payload = scene.get("visual_payload", {})
    headline = payload.get("headline", "HIDDEN COST MULTIPLIER")
    bars = payload.get("bars", [
        {"label": "Sticker Price", "value": 19, "display": "$19"},
        {"label": "Hidden Fees", "value": 34, "display": "$34"},
        {"label": "Silent Renewal", "value": 86, "display": "$86"},
    ])
    t_twos = pose_step / 12.0
    grow = min(1.0, max(0.08, (t_twos / 2.2)))

    bx, by, bw, bh = w * 0.08, h * 0.11, w * 0.84, h * 0.68
    _draw_rounded_rect(ctx, bx, by, bw, bh, 18)
    ctx.set_source_rgba(0.06, 0.08, 0.13, 0.84)
    ctx.fill_preserve()
    ctx.set_source_rgba(*hex_to_rgba(CHARCOAL_CONTOUR_HEX, 1.0))
    ctx.set_line_width(4.5)
    ctx.stroke()

    _draw_card_text(ctx, headline.upper(), bx + 42, by + 64, bw - 84, 34 if w > h else 28, bold=True, color=hex_to_rgba(accent_hex, 1.0))

    max_val = max(float(b.get("value", 1)) for b in bars) or 1.0
    n_b = len(bars)
    chart_x = bx + 56
    chart_y = by + 120
    chart_w = bw - 112
    row_h = min(115.0, (bh - 160) / max(1, n_b))

    for i, b in enumerate(bars):
        ry = chart_y + i * row_h
        frac = (float(b.get("value", 1)) / max_val) * grow
        _draw_card_text(ctx, b.get("label", ""), chart_x, ry + 26, chart_w * 0.45, 24, bold=True)
        bar_bg_y = ry + 42
        bar_h = 34
        _draw_rounded_rect(ctx, chart_x, bar_bg_y, chart_w * 0.78, bar_h, 8)
        ctx.set_source_rgba(0.18, 0.24, 0.34, 0.65)
        ctx.fill()

        _draw_rounded_rect(ctx, chart_x, bar_bg_y, max(16.0, chart_w * 0.78 * frac), bar_h, 8)
        ctx.set_source_rgba(*hex_to_rgba(accent_hex if i == n_b - 1 else "#38BDF8", 0.95))
        ctx.fill_preserve()
        ctx.set_source_rgba(*hex_to_rgba(CHARCOAL_CONTOUR_HEX, 1.0))
        ctx.set_line_width(2.5)
        ctx.stroke()

        _draw_card_text(ctx, b.get("display", ""), chart_x + chart_w * 0.81, bar_bg_y + 26, chart_w * 0.18, 28, bold=True, color=hex_to_rgba(accent_hex, 1.0))


def _render_title_card(ctx: cairo.Context, w: int, h: int, scene: dict[str, Any], pose_step: int, scene_t: float, rms: float, accent_hex: str) -> None:
    """Mode 6: Atmospheric Editorial Title & Chapter Card."""
    payload = scene.get("visual_payload", {})
    chapter = payload.get("chapter_tag", scene.get("act", "CHAPTER").upper())
    headline = payload.get("card_title", scene.get("visual_direction", "")[:65])
    subtitle = payload.get("card_subtitle", "")
    t_twos = pose_step / 12.0
    wipe = min(1.0, t_twos / 0.9)

    # Editorial frame border
    m = 54
    _draw_rounded_rect(ctx, m, m, w - 2 * m, h - 2 * m, 12)
    ctx.set_source_rgba(*hex_to_rgba(accent_hex, 0.45))
    ctx.set_line_width(3.0)
    ctx.stroke()

    cy = h * 0.38
    _draw_card_text(ctx, chapter.upper(), w * 0.12, cy - 52, w * 0.76, 26, bold=True, color=hex_to_rgba(accent_hex, 1.0))

    # Animated accent rule line
    ctx.move_to(w * 0.12, cy - 26)
    ctx.line_to(w * 0.12 + (w * 0.35) * wipe, cy - 26)
    ctx.set_source_rgba(*hex_to_rgba(accent_hex, 0.95))
    ctx.set_line_width(5.0)
    ctx.stroke()

    _draw_card_text(ctx, headline, w * 0.12, cy + 28, w * 0.76, 50 if w > h else 38, bold=True)
    if subtitle:
        _draw_card_text(ctx, subtitle, w * 0.12, cy + 150, w * 0.74, 24, bold=False, color=(0.82, 0.86, 0.92, 0.92))


MODE_RENDERERS = {
    "character_performance": _render_character_performance,
    "isometric_3d_diagram": _render_isometric_diagram,
    "animated_map_trajectory": _render_animated_map,
    "evidence_board_dossier": _render_evidence_board,
    "kinetic_typography_data": _render_kinetic_data,
    "atmospheric_title_card": _render_title_card,
}


def render_mode_overlay_bgra(
    w: int,
    h: int,
    scene: dict[str, Any],
    pose_step: int,
    scene_t: float,
    rms: float,
    accent_hex: str,
) -> np.ndarray:
    """Render PyCairo transparent RGBA overlay for the given scene & stepped 12-FPS pose."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    mode = scene.get("visual_mode", "character_performance")
    fn = MODE_RENDERERS.get(mode, _render_character_performance)
    fn(ctx, w, h, scene, pose_step, scene_t, rms, accent_hex)
    buf = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((h, w, 4)).copy()
    return buf  # BGRA premultiplied
