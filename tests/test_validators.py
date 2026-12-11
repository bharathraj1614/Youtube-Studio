"""Unit tests for deterministic quality-gate validators."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import pytest

from studio_engine.validators.claim_graph_validator import validate_claim_graph
from studio_engine.validators.scorecard_validator import validate_scorecard
from studio_engine.validators.script_retention_validator import validate_script_retention
from studio_engine.validators.studio_bible_validator import REQUIRED_REFERENCE_URLS, REQUIRED_TABS, validate_studio_bible


def _sample_scorecard() -> dict:
    return {
        "episode_slug": "ep01_invisible_tax",
        "content_lane": "Narrative Edutainment & Systemic Mysteries",
        "portfolio_bucket": "core_proven",
        "logline": "Why algorithmic micro-friction steals 400 hours of your year without you noticing.",
        "ccn_breakdown": {
            "core": "Expands our recurring World of Systemic Engines lore with Proxy and Archivist.",
            "casual": "Explains why modern checkout flows feel subtly rigged against buyers.",
            "new": "Self-contained mystery requiring zero prior channel context.",
        },
        "titles": [f"Sample High-CTR Legitbait Title Concept Number {i+1:02d}" for i in range(10)],
        "thumbnail_concepts": [
            {"variant_id": "A", "concept_name": "Scale Trap", "focal_elements": ["Scale", "Proxy", "Receipt"], "focal_elements_count": 3, "overlay_text": "RIGGED", "glance_test_pass": True},
            {"variant_id": "B", "concept_name": "Clock Drain", "focal_elements": ["Clock", "Wallet"], "focal_elements_count": 2, "overlay_text": "-400 HRS", "glance_test_pass": True},
            {"variant_id": "C", "concept_name": "Hidden Dial", "focal_elements": ["Dial", "Hand", "Eye"], "focal_elements_count": 3, "overlay_text": "WHY?", "glance_test_pass": True},
        ],
        "click_triggers_stacked": ["Curiosity", "Fear"],
        "week1_view_prediction": 250000,
        "criteria_scores": {
            "packaging_clarity": 18,
            "tam_ccn_breadth": 13,
            "click_trigger_legitbait": 14,
            "original_editorial_angle": 13,
            "visual_storytelling_necessity": 9,
            "epistemic_claim_graph": 9,
            "evergreen_mla_appeal": 9,
            "ip_merch_integration": 4,
        },
        "total_score": 89,
        "kill_flags": [],
        "greenlight_approved": True,
    }


def _sample_claim_graph() -> dict:
    return {
        "episode_slug": "ep01_invisible_tax",
        "policy_compliance_2026": {
            "youtube_inauthentic_content_check": True,
            "may_2026_ai_disclosure_status": "Exempt stylized 2.5D animation with human-authored scripts & rigs",
            "no_synthetic_authority_personas": True,
            "voice_persona_consent_verified": True,
            "editorial_pov_statement": "Original human investigation connecting behavioral economics experiments to dark UX engineering.",
        },
        "human_authorship_registry": {
            "usco_part2_compliant": True,
            "author_name": "Studio Showrunner Team",
            "layered_working_artifacts": ["rig_2d_on_twos.py", "av_script_two_column.md", "color_script_18frames.json"],
        },
        "terminology_locks": {"sludge": "Friction deliberately added to reduce user completion rates"},
        "claims": [
            {
                "claim_id": f"CLM-{i+1:02d}",
                "verified_fact": f"Verified institutional empirical finding #{i+1} with concrete measurement.",
                "source_title": f"Peer Reviewed Study {i+1}",
                "source_org_or_authors": "FTC / NBER",
                "year": 2024,
                "url_or_doi": f"https://doi.org/10.1000/test.{i+1}",
                "knowledge_drift_checked": True,
            }
            for i in range(10)
        ],
    }


def _sample_av_script() -> dict:
    modes = [
        "character_performance",
        "isometric_3d_diagram",
        "animated_map_trajectory",
        "evidence_board_dossier",
        "kinetic_typography_data",
        "atmospheric_title_card",
    ]
    # Build 12 scenes totaling ~520 seconds (~1300 words @ 150 WPM)
    scenes = []
    specs = [
        ("S01", "Hook", "STP0", "Hook", modes[0], False, 0.0, "standard", 152, "Thirty crisp words here confirm the thumbnail crisis immediately with bold visual stakes and undeniable urgency inside every single tactile frame we open right now.", ["CLM-01"]),
        ("S02", "Hook", "STP0", "Signpost", modes[5], False, 0.0, "standard", 150, "Across the next three chapters we uncover how friction taxes you fifty dollars every single week without your conscious permission.", ["CLM-02"]),
        ("S03", "Act1", "STP1", "Setup", modes[1], False, 0.0, "standard", 150, " ".join(["Word"] * 135) + " costing 18% yearly.", ["CLM-03"]),
        ("S04", "Act1", "STP1", "Tension", modes[3], False, 0.0, "standard", 150, " ".join(["Word"] * 135) + " documented by FTC.", ["CLM-04"]),
        ("S05", "Act1", "STP1", "MiniPayoff", modes[4], False, 0.0, "standard", 150, " ".join(["Word"] * 125) + " reveals the pattern.", ["CLM-05"]),
        ("S06", "Act2", "STP2", "Twist", modes[2], True, 1.5, "decelerated", 136, " ".join(["Stop"] * 115) + " everything flipped in 2023.", ["CLM-06"]),
        ("S07", "Act2", "STP2", "Tension", modes[0], False, 0.0, "standard", 150, " ".join(["Word"] * 145) + " drives hidden churn.", ["CLM-07"]),
        ("S08", "Act2", "STP2", "MiniPayoff", modes[1], False, 0.0, "standard", 150, " ".join(["Word"] * 135) + " builds the trap.", ["CLM-08"]),
        ("S09", "Act2", "STP3", "Twist", modes[3], True, 1.5, "decelerated", 136, " ".join(["Wait"] * 115) + " regulators found 40% slippage.", ["CLM-09"]),
        ("S10", "Act3", "STP3", "Tension", modes[4], False, 0.0, "standard", 150, " ".join(["Word"] * 135) + " exposes the margin.", ["CLM-10"]),
        ("S11", "Act3", "STP3", "GrandPayoff", modes[0], False, 0.0, "decelerated", 138, " ".join(["Here"] * 125) + " is how clarity wins.", ["CLM-01"]),
        ("S12", "Act3", "STP3", "Bridge", modes[5], False, 0.0, "standard", 148, "That exact mechanism powers the dynamic pricing engine we dissect right next inside Episode Two.", ["CLM-02"]),
    ]
    for sid, act, loop_id, phase, mode, is_tw, sil, pmode, wpm, text, cids in specs:
        # Split long text into 15-word sentences so avg sentence length stays crisp
        words = text.split()
        sents = [" ".join(words[i : i + 15]) + "." for i in range(0, len(words), 15)]
        scenes.append(
            {
                "scene_id": sid,
                "act": act,
                "stp_loop_id": loop_id,
                "stp_phase": phase,
                "visual_mode": mode,
                "is_twist_point": is_tw,
                "pre_twist_silence_sec": sil,
                "pacing_mode": pmode,
                "target_wpm": wpm,
                "music_stem": "curiosity_pulse",
                "foley_cues": ["paper_slide"],
                "color_script_frame": 1,
                "visual_direction": "2.5D plate with 12-FPS rig",
                "beats": [
                    {
                        "beat_id": f"{sid}_B01",
                        "speaker": "narrator",
                        "narration": " ".join(sents),
                        "ipre_tags": ["I", "P"],
                        "claim_ids": cids,
                        "pause_before_sec": 0.0,
                        "pause_after_sec": 0.0,
                    }
                ],
            }
        )
    return {
        "episode_slug": "ep01_invisible_tax",
        "title": "Sample High-CTR Legitbait Title",
        "hook_blueprint": "Hybrid-TTS-CCS",
        "thumbnail_confirmed_in_first_5s": True,
        "no_logo_bumper": True,
        "signpost_end_sec": 35.0,
        "grand_payoff_summary": "Friction compounds into lost consumer autonomy.",
        "end_screen_bridge": "Next: Dynamic Surge Pricing",
        "scenes": scenes,
    }


def test_scorecard_passes_and_rejects_low_score():
    sc = _sample_scorecard()
    assert validate_scorecard(sc) == []

    bad = deepcopy(sc)
    bad["criteria_scores"]["packaging_clarity"] = 5
    bad["total_score"] = 76
    errs = validate_scorecard(bad)
    assert any("80.0" in e for e in errs)

    bad2 = deepcopy(sc)
    bad2["thumbnail_concepts"][0]["focal_elements_count"] = 4
    assert any("Limit Your Lamborghinis" in e for e in validate_scorecard(bad2))


def test_claim_graph_passes_and_catches_uncited_numbers():
    cg = _sample_claim_graph()
    script = _sample_av_script()
    assert validate_claim_graph(cg, script) == []

    bad_script = deepcopy(script)
    bad_script["scenes"][2]["beats"][0]["claim_ids"] = []
    errs = validate_claim_graph(cg, bad_script)
    assert any("Quantitative claim" in e for e in errs)


def test_script_retention_passes_and_enforces_outro_and_90s_switch():
    script = _sample_av_script()
    errs, stats = validate_script_retention(script)
    assert errs == [], f"Unexpected errors: {errs} stats={stats}"
    assert 480 <= stats["total_duration_sec"] <= 615

    bad = deepcopy(script)
    bad["scenes"][-1]["beats"][0]["narration"] = "In conclusion, thanks for watching this video."
    errs_bad, _ = validate_script_retention(bad)
    assert any("outro" in e.lower() for e in errs_bad)

    bad_mode = deepcopy(script)
    for sc in bad_mode["scenes"][2:6]:
        sc["visual_mode"] = "character_performance"
    errs_mode, _ = validate_script_retention(bad_mode)
    assert any("90.0s" in e for e in errs_mode)


def test_studio_bible_rejects_pure_black_contour(tmp_path: Path):
    for tab in REQUIRED_TABS:
        extra = " ".join(f"https://www.youtube.com/watch?v={v}" for v in REQUIRED_REFERENCE_URLS) if "tab7" in tab else ""
        (tmp_path / tab).write_text(("Studio specification content. " * 20) + extra, encoding="utf-8")

    chars = []
    for cid, arch in [
        ("mira", "relatable_proxy"),
        ("aldous", "seasoned_guide"),
        ("pip", "chaotic_catalyst"),
        ("archon", "systemic_antagonist"),
    ]:
        chars.append(
            {
                "id": cid,
                "name": cid.title(),
                "archetype": arch,
                "one_sentence_core": "A short concise behavioral summary under fifteen words.",
                "driving_desire": "Find clarity",
                "fatal_flaw": "Overtrusts models",
                "pressure_response": "Sketches rapidly",
                "signature_quote": "Look at the margin.",
                "shape_language": "Circle head over angular coat",
                "asymmetric_anchors": ["Single left brass cufflink"],
                "locked_hex_palette": {
                    "contour": "#231F20",
                    "skin": "#F2C9A0",
                    "primary": "#1E293B",
                    "shadow": "#0F172A",
                    "accent": "#F59E0B",
                },
                "always_never_rules": ["Always #231F20 lines, never #000000"],
                "stress_test_7axis_passed": True,
                "plushie_shelf_gate_passed": True,
                "voice_compliance": {"consent_documented": True, "impersonates_real_expert": False},
            }
        )

    locks = {
        "series_title": "The Friction Engine",
        "style_bible_tokens": ["tactile", "2.5d", "editorial", "charcoal", "paper-grain"],
        "outer_contour_hex": "#231F20",
        "characters": chars,
        "relationship_matrix": {c["id"]: {o["id"]: "friction" for o in chars if o["id"] != c["id"]} for c in chars},
        "episode_locks": {"ep01": "character v1 -> location v1 -> wardrobe v1 -> voice v1"},
        "rejection_log": ["Rejected #000000 outline draft v0.1"],
    }
    (tmp_path / "asset_locks.json").write_text(json.dumps(locks), encoding="utf-8")
    assert validate_studio_bible(tmp_path) == []

    locks["outer_contour_hex"] = "#000000"
    (tmp_path / "asset_locks.json").write_text(json.dumps(locks), encoding="utf-8")
    errs = validate_studio_bible(tmp_path)
    assert any("#000000" in e for e in errs)
