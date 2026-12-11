"""Deterministic validator for the 100-Point Script Greenlight Scorecard."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

CRITERIA_MAX_WEIGHTS: dict[str, float] = {
    "packaging_clarity": 20.0,
    "tam_ccn_breadth": 15.0,
    "click_trigger_legitbait": 15.0,
    "original_editorial_angle": 15.0,
    "visual_storytelling_necessity": 10.0,
    "epistemic_claim_graph": 10.0,
    "evergreen_mla_appeal": 10.0,
    "ip_merch_integration": 5.0,
}

ALLOWED_TRIGGERS = {"Curiosity", "Desire", "Fear"}
ALLOWED_PORTFOLIO_BUCKETS = {"core_proven", "controlled_experiment"}


def validate_scorecard(data: dict[str, Any]) -> list[str]:
    """Return a list of validation errors; empty list means GREENLIT."""
    errors: list[str] = []

    required_fields = [
        "episode_slug",
        "content_lane",
        "portfolio_bucket",
        "logline",
        "ccn_breakdown",
        "titles",
        "thumbnail_concepts",
        "click_triggers_stacked",
        "week1_view_prediction",
        "criteria_scores",
        "total_score",
        "kill_flags",
        "greenlight_approved",
    ]
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")

    if errors:
        return errors

    if data["portfolio_bucket"] not in ALLOWED_PORTFOLIO_BUCKETS:
        errors.append(f"Invalid portfolio_bucket: {data['portfolio_bucket']}")

    ccn = data["ccn_breakdown"]
    for audience in ("core", "casual", "new"):
        if not isinstance(ccn.get(audience), str) or len(ccn[audience].strip()) < 10:
            errors.append(f"CCN breakdown missing substantive '{audience}' appeal explanation")

    titles = data["titles"]
    if not isinstance(titles, list) or len(titles) < 10:
        errors.append(f"Need at least 10 human-language titles; found {len(titles) if isinstance(titles, list) else 0}")
    else:
        for idx, t in enumerate(titles):
            if not isinstance(t, str) or len(t.strip()) < 15 or len(t.strip()) > 75:
                errors.append(f"Title #{idx+1} length out of 15-75 char range: {t!r}")

    thumbs = data["thumbnail_concepts"]
    if not isinstance(thumbs, list) or len(thumbs) < 3:
        errors.append("Need at least 3 distinct thumbnail concepts (A, B, C)")
    else:
        variants = set()
        for t in thumbs:
            variants.add(t.get("variant_id"))
            elems = t.get("focal_elements", [])
            count = t.get("focal_elements_count", len(elems))
            if count > 3 or len(elems) > 3:
                errors.append(f"Thumbnail {t.get('variant_id')} violates <=3 focal elements ('Limit Your Lamborghinis'): count={count}")
            if not t.get("glance_test_pass", False):
                errors.append(f"Thumbnail {t.get('variant_id')} failed <1s Glance Test")
        if not {"A", "B", "C"}.issubset(variants):
            errors.append("Thumbnail concepts must include variants A, B, and C")

    triggers = set(data["click_triggers_stacked"])
    valid_triggers = triggers & ALLOWED_TRIGGERS
    if len(valid_triggers) < 2:
        errors.append(f"Must stack >=2 primary click triggers from {sorted(ALLOWED_TRIGGERS)}; got {sorted(triggers)}")

    if not isinstance(data["week1_view_prediction"], int) or data["week1_view_prediction"] < 1000:
        errors.append("week1_view_prediction must be an integer >= 1000")

    scores = data["criteria_scores"]
    computed_total = 0.0
    for key, max_pts in CRITERIA_MAX_WEIGHTS.items():
        val = scores.get(key)
        if not isinstance(val, (int, float)):
            errors.append(f"Missing numeric criterion score: {key}")
            continue
        if val < 0 or val > max_pts:
            errors.append(f"Criterion '{key}' score {val} out of bounds [0, {max_pts}]")
        computed_total += float(val)

    declared_total = float(data["total_score"])
    if abs(computed_total - declared_total) > 0.01:
        errors.append(f"Declared total_score ({declared_total}) != sum of criteria ({computed_total})")

    if computed_total < 80.0:
        errors.append(f"Greenlight rejected: total score {computed_total:.1f}/100 < mandatory 80.0 threshold")

    kill_flags = data["kill_flags"]
    if not isinstance(kill_flags, list) or len(kill_flags) > 0:
        errors.append(f"Automatic kill flags triggered: {kill_flags}")

    if data["greenlight_approved"] is not True:
        errors.append("greenlight_approved must be true to pass Stage 1 gate")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate 100-Point Script Greenlight Scorecard")
    parser.add_argument("scorecard_json", type=Path, help="Path to greenlight_scorecard.json")
    args = parser.parse_args(argv)

    data = json.loads(args.scorecard_json.read_text(encoding="utf-8"))
    errors = validate_scorecard(data)
    if errors:
        print(json.dumps({"status": "FAILED", "score": data.get("total_score"), "errors": errors}, indent=2))
        return 1

    print(
        json.dumps(
            {
                "status": "GREENLIT",
                "episode_slug": data["episode_slug"],
                "total_score": data["total_score"],
                "titles_count": len(data["titles"]),
                "thumbnail_variants": [t["variant_id"] for t in data["thumbnail_concepts"]],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
