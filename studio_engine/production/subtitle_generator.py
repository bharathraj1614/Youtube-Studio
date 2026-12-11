"""Synchronized SRT/VTT subtitle generator and 8 Tier-1 International Language localization packager."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

TIER1_LANGUAGES = {
    "es": "Spanish",
    "pt": "Portuguese",
    "de": "German",
    "fr": "French",
    "ja": "Japanese",
    "ko": "Korean",
    "hi": "Hindi",
    "ar": "Arabic",
}


def _fmt_srt(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    h = ms_total // 3600000
    m = (ms_total % 3600000) // 60000
    s = (ms_total % 60000) // 1000
    ms = ms_total % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _fmt_vtt(sec: float) -> str:
    return _fmt_srt(sec).replace(",", ".")


def _chunk_text(text: str, max_chars: int = 44) -> list[str]:
    words = text.strip().split()
    if not words:
        return []
    # For CJK / no-space scripts split by char window if a single token is long
    if len(words) <= 2 and len(text.strip()) > max_chars:
        s = text.strip()
        return [s[i : i + 26] for i in range(0, len(s), 26)]

    chunks: list[str] = []
    cur = ""
    for w in words:
        cand = (cur + " " + w).strip()
        if len(cand) <= max_chars or not cur:
            cur = cand
        else:
            chunks.append(cur)
            cur = w
    if cur:
        chunks.append(cur)
    return chunks


def build_cues_from_timed_script(
    timed_script: dict[str, Any],
    beat_translations: dict[str, str] | None = None,
) -> list[dict[str, Any]]:
    cues: list[dict[str, Any]] = []
    idx = 1
    for scene in timed_script["scenes"]:
        for beat in scene["beats"]:
            bid = beat["beat_id"]
            text = (beat_translations.get(bid) if beat_translations else None) or beat["narration"]
            t0 = float(beat["start_sec"])
            t1 = float(beat["end_sec"])
            dur = max(0.2, t1 - t0)
            parts = _chunk_text(text)
            if not parts:
                continue
            total_chars = sum(len(p) for p in parts) or 1
            cur = t0
            for p in parts:
                frac = len(p) / total_chars
                p_dur = max(0.25, dur * frac)
                p_end = min(t1, cur + p_dur)
                if p_end <= cur:
                    p_end = cur + 0.2
                cues.append({"index": idx, "start": cur, "end": p_end, "text": p})
                idx += 1
                cur = p_end
    return cues


def write_srt_and_vtt(cues: list[dict[str, Any]], srt_path: Path, vtt_path: Path | None = None) -> None:
    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_lines = []
    for c in cues:
        srt_lines.append(f"{c['index']}\n{_fmt_srt(c['start'])} --> {_fmt_srt(c['end'])}\n{c['text']}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    if vtt_path is not None:
        vtt_path.parent.mkdir(parents=True, exist_ok=True)
        vtt_lines = ["WEBVTT\n"]
        for c in cues:
            vtt_lines.append(f"{_fmt_vtt(c['start'])} --> {_fmt_vtt(c['end'])}\n{c['text']}\n")
        vtt_path.write_text("\n".join(vtt_lines), encoding="utf-8")


def generate_all_subtitles(ep_dir: Path) -> dict[str, Any]:
    timed_script = json.loads((ep_dir / "av_script_timed.json").read_text(encoding="utf-8"))
    en_cues = build_cues_from_timed_script(timed_script)
    en_srt = ep_dir / "subtitles" / "en.srt"
    en_vtt = ep_dir / "subtitles" / "en.vtt"
    write_srt_and_vtt(en_cues, en_srt, en_vtt)

    loc_packs_path = ep_dir / "localization" / "tier1_translations.json"
    loc_packs = json.loads(loc_packs_path.read_text(encoding="utf-8")) if loc_packs_path.is_file() else {}

    out_summary: dict[str, Any] = {"en_cues": len(en_cues), "tier1_languages": {}}
    for lang, lang_name in TIER1_LANGUAGES.items():
        lang_dir = ep_dir / "localization" / lang
        lang_dir.mkdir(parents=True, exist_ok=True)
        pack = loc_packs.get(lang, {})
        beat_map = pack.get("beats", {})
        cues = build_cues_from_timed_script(timed_script, beat_translations=beat_map)
        srt_p = lang_dir / f"subtitles_{lang}.srt"
        vtt_p = lang_dir / f"subtitles_{lang}.vtt"
        write_srt_and_vtt(cues, srt_p, vtt_p)

        meta = {
            "language_code": lang,
            "language_name": lang_name,
            "localized_title": pack.get("title", timed_script["title"]),
            "localized_description": pack.get("description", ""),
            "localized_tags": pack.get("tags", []),
            "dub_tier": "Tier-1 Human-Directed MLA + Localized On-Screen Cards",
            "srt_file": str(srt_p),
            "vtt_file": str(vtt_p),
        }
        (lang_dir / f"metadata_{lang}.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
        out_summary["tier1_languages"][lang] = {"cues": len(cues), "title": meta["localized_title"]}

    return out_summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate English + 8 Tier-1 localized SRT/VTT subtitles")
    parser.add_argument("episode_dir", type=Path, help="Episode root directory")
    args = parser.parse_args(argv)
    res = generate_all_subtitles(args.episode_dir)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
