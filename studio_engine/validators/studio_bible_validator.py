"""Deterministic validator for the 7-Tab New Studio Notebook & Asset Locks."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_TABS = [
    "tab1_series_core_worldview.md",
    "tab2_character_decision_engines.md",
    "tab3_visual_dna_model_sheets.md",
    "tab4_color_script_lighting_map.md",
    "tab5_consistency_pipeline_governance.md",
    "tab6_legal_ip_vault_merch_readiness.md",
    "tab7_curated_reference_library.md",
]

REQUIRED_ARCHETYPES = {
    "relatable_proxy",
    "seasoned_guide",
    "chaotic_catalyst",
    "systemic_antagonist",
}

HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
LOCK_RE = re.compile(r"character\s+v\d+\s*->\s*location\s+v\d+\s*->\s*wardrobe\s+v\d+\s*->\s*voice\s+v\d+", re.I)

REQUIRED_REFERENCE_URLS = [
    "S2xHZPH5Sng",
    "uFk0mgljtns",
    "h6fcK_fRYaI",
    "MBRqu0YOH14",
    "HwAPLk_sQ3w",
    "I2O7blSSzpI",
    "V6d8Yy7Ji68",
    "kIID5FDi2JQ",
    "lEXBxijQREo",
    "fo2Rb9h788s",
]


def validate_studio_bible(bible_dir: Path) -> list[str]:
    """Validate Tabs 1-7 markdown files, asset_locks.json, and proof sheets."""
    errors: list[str] = []

    if not bible_dir.is_dir():
        return [f"Studio Bible directory not found: {bible_dir}"]

    for tab_file in REQUIRED_TABS:
        p = bible_dir / tab_file
        if not p.is_file():
            errors.append(f"Missing Studio Bible tab file: {tab_file}")
        elif len(p.read_text(encoding="utf-8").strip()) < 350:
            errors.append(f"Studio Bible tab file too short/incomplete (<350 chars): {tab_file}")

    tab7_path = bible_dir / "tab7_curated_reference_library.md"
    if tab7_path.is_file():
        tab7_text = tab7_path.read_text(encoding="utf-8")
        for vid in REQUIRED_REFERENCE_URLS:
            if vid not in tab7_text:
                errors.append(f"Tab 7 missing Blueprint reference video ID: {vid}")

    locks_path = bible_dir / "asset_locks.json"
    if not locks_path.is_file():
        errors.append("Missing studio_bible/asset_locks.json")
        return errors

    locks: dict[str, Any] = json.loads(locks_path.read_text(encoding="utf-8"))

    tokens = locks.get("style_bible_tokens", [])
    if not isinstance(tokens, list) or not (5 <= len(tokens) <= 7):
        errors.append(f"style_bible_tokens must contain 5-7 exact tokens; got {len(tokens)}")

    contour_hex = str(locks.get("outer_contour_hex", "")).upper()
    if not HEX_RE.match(contour_hex):
        errors.append(f"Invalid outer_contour_hex: {contour_hex}")
    elif contour_hex == "#000000":
        errors.append("PROHIBITED #000000 digital black outer contour; must use warm charcoal-espresso (#231F20)")

    chars = locks.get("characters", [])
    if len(chars) < 4:
        errors.append(f"Need at least 4 core cast members; found {len(chars)}")

    found_archetypes: set[str] = set()
    char_ids: list[str] = []
    for c in chars:
        cid = c.get("id", "<unknown>")
        char_ids.append(cid)
        arch = c.get("archetype")
        found_archetypes.add(arch)

        for req in (
            "one_sentence_core",
            "driving_desire",
            "fatal_flaw",
            "pressure_response",
            "signature_quote",
            "shape_language",
            "asymmetric_anchors",
            "locked_hex_palette",
            "always_never_rules",
            "voice_compliance",
        ):
            if not c.get(req):
                errors.append(f"Character '{cid}' missing required field '{req}'")

        core_words = len(str(c.get("one_sentence_core", "")).split())
        if core_words > 18:
            errors.append(f"Character '{cid}' one_sentence_core exceeds 15-word guideline ({core_words} words)")

        palette = c.get("locked_hex_palette", {})
        if not isinstance(palette, dict) or not (5 <= len(palette) <= 8):
            errors.append(f"Character '{cid}' locked_hex_palette must contain 5-8 exact hex swatches")
        else:
            for k, hx in palette.items():
                if not HEX_RE.match(str(hx)):
                    errors.append(f"Character '{cid}' palette '{k}' invalid hex: {hx}")
                if k == "contour" and str(hx).upper() == "#000000":
                    errors.append(f"Character '{cid}' contour cannot be #000000")

        anchors = c.get("asymmetric_anchors", [])
        if not isinstance(anchors, list) or len(anchors) < 1:
            errors.append(f"Character '{cid}' must define >=1 Asymmetric Early-Warning Anchor detail")

        if not c.get("stress_test_7axis_passed"):
            errors.append(f"Character '{cid}' has not passed the 7-Axis Stress-Test Matrix")
        if not c.get("plushie_shelf_gate_passed"):
            errors.append(f"Character '{cid}' has not passed the Plushie & Shelf Gate")

        vc = c.get("voice_compliance", {})
        if not vc.get("consent_documented") or vc.get("impersonates_real_expert"):
            errors.append(f"Character '{cid}' fails Voice & Persona Compliance Sheet")

    missing_arch = REQUIRED_ARCHETYPES - found_archetypes
    if missing_arch:
        errors.append(f"Missing required cast archetypes: {sorted(missing_arch)}")

    rel_matrix = locks.get("relationship_matrix", {})
    for cid in char_ids:
        if cid not in rel_matrix or len(rel_matrix[cid]) < len(char_ids) - 1:
            errors.append(f"Relationship Dynamics Matrix incomplete for character '{cid}'")

    ep_locks = locks.get("episode_locks", {})
    if not ep_locks:
        errors.append("Missing sequential episode_locks in asset_locks.json")
    else:
        for ep_key, lock_str in ep_locks.items():
            if not LOCK_RE.search(str(lock_str)):
                errors.append(
                    f"Episode lock '{ep_key}' must follow 'character vX -> location vX -> wardrobe vX -> voice vX'; got {lock_str!r}"
                )

    if not locks.get("rejection_log"):
        errors.append("Tab 5 Rejection Log must contain at least one documented discarded asset/design record")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate 7-Tab Studio Bible and Asset Locks")
    parser.add_argument("bible_dir", type=Path, help="Path to studio_bible directory")
    args = parser.parse_args(argv)

    errors = validate_studio_bible(args.bible_dir)
    if errors:
        print(json.dumps({"status": "FAILED", "errors": errors}, indent=2))
        return 1

    locks = json.loads((args.bible_dir / "asset_locks.json").read_text(encoding="utf-8"))
    print(
        json.dumps(
            {
                "status": "VALID",
                "series_title": locks["series_title"],
                "characters": [c["id"] for c in locks["characters"]],
                "outer_contour_hex": locks["outer_contour_hex"],
                "tabs_verified": len(REQUIRED_TABS),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
