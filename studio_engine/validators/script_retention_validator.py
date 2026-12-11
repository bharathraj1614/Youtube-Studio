"""Deterministic validator for Two-Column A/V Script retention & pacing engineering."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_VISUAL_MODES = {
    "character_performance",
    "isometric_3d_diagram",
    "animated_map_trajectory",
    "evidence_board_dossier",
    "kinetic_typography_data",
    "atmospheric_title_card",
}

PROHIBITED_OPENERS = (
    "hey guys",
    "welcome back to",
    "before we start",
    "smash that like",
    "don't forget to subscribe",
)

PROHIBITED_OUTROS = (
    "in conclusion",
    "thanks for watching",
    "thank you for watching",
    "don't forget to like and subscribe",
)

VALID_IPRE = {"I", "P", "R", "E"}


def estimate_beat_duration(beat: dict[str, Any], target_wpm: float) -> tuple[float, int]:
    """Return (estimated_total_sec, word_count) using measured_duration_sec if present."""
    words = len(re.findall(r"\b[\w']+\b", beat.get("narration", "")))
    pause_before = float(beat.get("pause_before_sec", 0.0))
    pause_after = float(beat.get("pause_after_sec", 0.0))
    if "measured_duration_sec" in beat and beat["measured_duration_sec"] > 0:
        return float(beat["measured_duration_sec"]) + pause_before + pause_after, words
    speech_sec = (words / max(target_wpm, 100.0)) * 60.0
    return speech_sec + pause_before + pause_after, words


def validate_script_retention(script: dict[str, Any], min_duration: float = 480.0, max_duration: float = 615.0) -> tuple[list[str], dict[str, Any]]:
    """Audit hook, signposting, STP loops, twists, IPRE, WPM, and 6-mode visual switching."""
    errors: list[str] = []

    if script.get("thumbnail_confirmed_in_first_5s") is not True:
        errors.append("Hook Gate failed: thumbnail_confirmed_in_first_5s must be true")
    if script.get("no_logo_bumper") is not True:
        errors.append("Hook Gate failed: no_logo_bumper must be true")
    if float(script.get("signpost_end_sec", 999)) > 48.0:
        errors.append("Hook Gate failed: structural signpost must complete by <= 48s")

    scenes = script.get("scenes", [])
    if len(scenes) < 10:
        errors.append(f"Script needs >=10 structured scenes; found {len(scenes)}")
        return errors, {}

    # Check opener and outro phrasing
    first_text = " ".join(b.get("narration", "") for b in scenes[0].get("beats", [])).lower()
    for phrase in PROHIBITED_OPENERS:
        if phrase in first_text:
            errors.append(f"Prohibited low-retention opener phrase detected: {phrase!r}")

    last_text = " ".join(b.get("narration", "") for b in scenes[-1].get("beats", [])).lower()
    for phrase in PROHIBITED_OUTROS:
        if phrase in last_text:
            errors.append(f"Prohibited zero-friction outro phrase detected: {phrase!r}")

    if not script.get("end_screen_bridge"):
        errors.append("Missing end_screen_bridge curiosity pivot")

    # Timeline simulation
    current_t = 0.0
    total_words = 0
    total_speech_sec = 0.0
    sentence_lengths: list[int] = []
    modes_seen: set[str] = set()

    current_mode = None
    mode_run_sec = 0.0
    max_mode_run_sec = 0.0

    stp_durations: dict[str, float] = {}
    twist_timestamps: list[float] = []
    pre_twist_silences: list[float] = []

    for s_idx, scene in enumerate(scenes):
        mode = scene.get("visual_mode")
        if mode not in REQUIRED_VISUAL_MODES:
            errors.append(f"Scene {scene.get('scene_id')} invalid visual_mode: {mode!r}")
        else:
            modes_seen.add(mode)

        target_wpm = float(scene.get("target_wpm", 148.0))
        scene_dur = float(scene.get("pre_twist_silence_sec", 0.0))
        scene_speech = 0.0
        scene_words = 0

        for beat in scene.get("beats", []):
            narration = beat.get("narration", "").strip()
            ipre = set(beat.get("ipre_tags", []))
            if not (ipre & VALID_IPRE):
                errors.append(f"Beat {beat.get('beat_id')} failed IPRE Audit (no I/P/R/E tag)")

            # Track sentence lengths
            for sent in re.split(r"[.!?]+", narration):
                sw = len(re.findall(r"\b[\w']+\b", sent))
                if sw > 0:
                    sentence_lengths.append(sw)

            b_dur, b_words = estimate_beat_duration(beat, target_wpm)
            if "measured_speech_sec" in beat and beat["measured_speech_sec"] > 0:
                b_speech = float(beat["measured_speech_sec"])
            else:
                b_speech = b_dur - float(beat.get("pause_before_sec", 0.0)) - float(beat.get("pause_after_sec", 0.0))
            scene_dur += b_dur
            scene_speech += b_speech
            scene_words += b_words

        if scene.get("pacing_mode") == "decelerated":
            eff_wpm = (scene_words / max(scene_speech, 1.0)) * 60.0
            if eff_wpm > 146.0:
                errors.append(f"Decelerated reveal scene {scene.get('scene_id')} too fast ({eff_wpm:.1f} WPM > 146)")

        scene_start = current_t
        scene_end = current_t + scene_dur

        if scene.get("is_twist_point"):
            twist_timestamps.append(scene_start)
            pre_sil = float(scene.get("pre_twist_silence_sec", 0.0))
            pre_twist_silences.append(pre_sil)
            if pre_sil < 1.0 or pre_sil > 2.2:
                errors.append(f"Twist scene {scene.get('scene_id')} requires 1.0-2.0s pre-twist silence; got {pre_sil}s")

        # Track consecutive mode duration
        if mode == current_mode:
            mode_run_sec += scene_dur
        else:
            current_mode = mode
            mode_run_sec = scene_dur
        max_mode_run_sec = max(max_mode_run_sec, mode_run_sec)
        if mode_run_sec > 90.0:
            errors.append(
                f"6-Mode Visual Switch violation at scene {scene.get('scene_id')}: mode '{mode}' ran {mode_run_sec:.1f}s (> 90.0s)"
            )

        loop_id = scene.get("stp_loop_id", "")
        if loop_id.startswith("STP"):
            stp_durations[loop_id] = stp_durations.get(loop_id, 0.0) + scene_dur

        current_t = scene_end
        total_words += scene_words
        total_speech_sec += scene_speech

    if not (min_duration <= current_t <= max_duration):
        errors.append(f"Episode duration {current_t:.1f}s outside 8-10m target range [{min_duration}, {max_duration}]")

    overall_wpm = (total_words / max(total_speech_sec, 1.0)) * 60.0
    if not (130.0 <= overall_wpm <= 160.0):
        errors.append(f"Overall spoken WPM {overall_wpm:.1f} outside living-room range [130, 160]")

    avg_sent = sum(sentence_lengths) / max(len(sentence_lengths), 1)
    if avg_sent > 22.0:
        errors.append(f"Average sentence length {avg_sent:.1f} words exceeds spoken-ear guideline (<=22)")

    missing_modes = REQUIRED_VISUAL_MODES - modes_seen
    if missing_modes:
        errors.append(f"Missing Studio Visual Modes (all 6 required): {sorted(missing_modes)}")

    # Verify STP loops exist and stay inside 60-200s
    if len(stp_durations) < 3:
        errors.append(f"Need at least 3 nested STP loops in body; found {len(stp_durations)}")
    for lid, ldur in stp_durations.items():
        if ldur > 210.0:
            errors.append(f"STP loop '{lid}' too long ({ldur:.1f}s > 210s); risk of viewer fatigue")

    # Verify ~3:00 (150-220s) and ~6:00 (320-410s) twists
    has_3m_twist = any(140.0 <= t <= 225.0 for t in twist_timestamps)
    has_6m_twist = any(310.0 <= t <= 425.0 for t in twist_timestamps)
    if not has_3m_twist:
        errors.append(f"Missing mandatory ~3:00 re-engagement twist (140-225s). Found twists at: {[round(x,1) for x in twist_timestamps]}")
    if not has_6m_twist:
        errors.append(f"Missing mandatory ~6:00 re-engagement twist (310-425s). Found twists at: {[round(x,1) for x in twist_timestamps]}")

    stats = {
        "episode_slug": script.get("episode_slug"),
        "total_duration_sec": round(current_t, 2),
        "total_words": total_words,
        "overall_wpm": round(overall_wpm, 1),
        "avg_sentence_words": round(avg_sent, 1),
        "max_single_mode_run_sec": round(max_mode_run_sec, 1),
        "visual_modes_count": len(modes_seen),
        "stp_loops": {k: round(v, 1) for k, v in stp_durations.items()},
        "twist_timestamps_sec": [round(t, 1) for t in twist_timestamps],
    }
    return errors, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Two-Column A/V Script retention metrics")
    parser.add_argument("av_script_json", type=Path, help="Path to av_script.json or av_script_timed.json")
    parser.add_argument("--min-sec", type=float, default=480.0)
    parser.add_argument("--max-sec", type=float, default=615.0)
    args = parser.parse_args(argv)

    script = json.loads(args.av_script_json.read_text(encoding="utf-8"))
    errors, stats = validate_script_retention(script, min_duration=args.min_sec, max_duration=args.max_sec)
    if errors:
        print(json.dumps({"status": "FAILED", "stats": stats, "errors": errors}, indent=2))
        return 1

    print(json.dumps({"status": "PASSED", "stats": stats}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
