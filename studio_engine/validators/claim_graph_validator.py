"""Deterministic validator for Claim-Graph epistemic fidelity & 2026 compliance."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

CLAIM_ID_RE = re.compile(r"^CLM-\d{2,3}$")


def validate_claim_graph(dossier: dict[str, Any], av_script: dict[str, Any] | None = None) -> list[str]:
    """Validate Claim-Graph citations, policy compliance, and script claim coverage."""
    errors: list[str] = []

    policy = dossier.get("policy_compliance_2026", {})
    for flag in ("youtube_inauthentic_content_check", "no_synthetic_authority_personas", "voice_persona_consent_verified"):
        if policy.get(flag) is not True:
            errors.append(f"2026 Policy Gate failed: policy_compliance_2026.{flag} must be true")
    if len(str(policy.get("editorial_pov_statement", "")).strip()) < 20:
        errors.append("2026 Policy Gate failed: missing substantive human editorial_pov_statement")

    authorship = dossier.get("human_authorship_registry", {})
    if authorship.get("usco_part2_compliant") is not True:
        errors.append("Copyright Gate failed: usco_part2_compliant must be true")
    if len(authorship.get("layered_working_artifacts", [])) < 3:
        errors.append("Copyright Gate failed: must document >=3 layered human working artifacts")

    claims = dossier.get("claims", [])
    if len(claims) < 10:
        errors.append(f"Claim-Graph requires >=10 primary-sourced claims; found {len(claims)}")

    claim_map: dict[str, dict[str, Any]] = {}
    for c in claims:
        cid = str(c.get("claim_id", ""))
        if not CLAIM_ID_RE.match(cid):
            errors.append(f"Invalid claim_id format (expected CLM-01): {cid!r}")
        if cid in claim_map:
            errors.append(f"Duplicate claim_id: {cid}")
        claim_map[cid] = c

        if not c.get("source_title") or not c.get("source_org_or_authors") or not c.get("url_or_doi"):
            errors.append(f"Claim {cid} missing primary source citation metadata")
        if c.get("knowledge_drift_checked") is not True:
            errors.append(f"Claim {cid} has not passed knowledge_drift_checked audit")

    if not dossier.get("terminology_locks"):
        errors.append("Claim-Graph must declare terminology_locks to prevent cross-scene drift")

    if av_script is not None:
        referenced_claims: set[str] = set()
        for scene in av_script.get("scenes", []):
            for beat in scene.get("beats", []):
                cids = beat.get("claim_ids", [])
                for cid in cids:
                    if cid not in claim_map:
                        errors.append(
                            f"Scene {scene.get('scene_id')} beat {beat.get('beat_id')} references undefined claim_id {cid!r}"
                        )
                    else:
                        referenced_claims.add(cid)

        # Ensure factual numerical claims in narration have claim_ids attached
        num_re = re.compile(r"\b\d+(?:\.\d+)?%|\$\d+|\b(?:billion|million)\b", re.I)
        for scene in av_script.get("scenes", []):
            for beat in scene.get("beats", []):
                text = beat.get("narration", "")
                if num_re.search(text) and not beat.get("claim_ids"):
                    errors.append(
                        f"Quantitative claim in scene {scene.get('scene_id')} beat {beat.get('beat_id')} has no claim_ids citation: {text[:80]!r}"
                    )

        if len(referenced_claims) < 8:
            errors.append(f"Script references too few verified Claim-Graph nodes ({len(referenced_claims)} < 8)")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Claim-Graph Dossier & Script Citations")
    parser.add_argument("claim_graph_json", type=Path, help="Path to claim_graph_dossier.json")
    parser.add_argument("av_script_json", type=Path, nargs="?", default=None, help="Optional path to av_script.json")
    args = parser.parse_args(argv)

    dossier = json.loads(args.claim_graph_json.read_text(encoding="utf-8"))
    script = json.loads(args.av_script_json.read_text(encoding="utf-8")) if args.av_script_json else None
    errors = validate_claim_graph(dossier, script)
    if errors:
        print(json.dumps({"status": "FAILED", "errors": errors}, indent=2))
        return 1

    print(
        json.dumps(
            {
                "status": "VERIFIED",
                "episode_slug": dossier["episode_slug"],
                "claims_verified": len(dossier["claims"]),
                "terminology_locks": len(dossier["terminology_locks"]),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
