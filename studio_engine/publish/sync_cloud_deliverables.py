"""Publish 7-Tab Studio Bible to Google Docs and Pilot Episode deliverables to Google Drive."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def _run(cmd: list[str]) -> str:
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    return res.stdout.strip()


def _sanitize_md_for_gdocs(raw_md: str) -> str:
    """Follow gdocs skill markdown import rules: strip GitHub alert tags, ensure clean prose & tables."""
    lines = []
    for line in raw_md.splitlines():
        if re.match(r"^\s*>\s*\[!(?:NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$", line):
            continue
        if line.lstrip().startswith("> "):
            lines.append(line.lstrip()[2:])
        else:
            lines.append(line)
    return "\n".join(lines) + "\n"


def _extract_id(raw_text: str) -> str:
    txt = raw_text.strip()
    if txt.startswith("{"):
        obj = json.loads(txt)
        for k in ("id", "fileId", "ID", "folderId"):
            if obj.get(k):
                return str(obj[k])
    m = re.search(r"\(ID:\s*([A-Za-z0-9_-]+)\)", txt)
    if m:
        return m.group(1)
    raise ValueError(f"Could not extract Drive ID from output: {raw_text!r}")


def publish_studio_bible_doc(
    bible_dir: Path,
    ep_dir: Path | None = None,
    doc_title: str = "New Studio Notebook: Master Character & Series Production Bible",
    existing_doc_id: str | None = None,
    skip_import: bool = False,
) -> dict[str, Any]:
    if existing_doc_id:
        doc_id = existing_doc_id
    else:
        out_create = _run(["gdocs", "mutate", "create", "--title", doc_title])
        m = re.search(r"/document/d/([A-Za-z0-9_-]+)/", out_create)
        if not m:
            raise RuntimeError(f"Could not parse created doc ID from: {out_create}")
        doc_id = m.group(1)

    tabs_spec = [
        ("Tab 1: Series Core & Worldview", "tab1_series_core_worldview.md"),
        ("Tab 2: Cast Decision Engines", "tab2_character_decision_engines.md"),
        ("Tab 3: Visual DNA & Model Sheets", "tab3_visual_dna_model_sheets.md"),
        ("Tab 4: Pixar Color Script", "tab4_color_script_lighting_map.md"),
        ("Tab 5: Consistency Governance", "tab5_consistency_pipeline_governance.md"),
        ("Tab 6: Legal IP & Merch Gate", "tab6_legal_ip_vault_merch_readiness.md"),
        ("Tab 7: Reference Library", "tab7_curated_reference_library.md"),
    ]

    if not existing_doc_id:
        tabs_json = json.loads(_run(["gdocs", "readonly", "list-tabs", doc_id, "--json"]))
        first_tab_id = tabs_json[0]["tabId"]
        _run(["gdocs", "mutate", "rename-tab", doc_id, first_tab_id, tabs_spec[0][0]])
        for title, _ in tabs_spec[1:]:
            _run(["gdocs", "mutate", "create-tab", doc_id, "--title", title])

    all_tabs = json.loads(_run(["gdocs", "readonly", "list-tabs", doc_id, "--json"]))
    tab_map = {t["title"]: t["tabId"] for t in all_tabs}

    if not skip_import:
        with tempfile.TemporaryDirectory() as tmp:
            for title, fname in tabs_spec:
                tid = tab_map[title]
                sanitized = _sanitize_md_for_gdocs((bible_dir / fname).read_text(encoding="utf-8"))
                tmp_md = Path(tmp) / fname
                tmp_md.write_text(sanitized, encoding="utf-8")
                _run(["gdocs", "mutate", "import-md", str(tmp_md), "--update", doc_id, "--tab", tid, "--auto-fit-tables"])

    tab3_images = [
        ("cast_lineup_turnarounds.png", "Tab 3 Cast 5-Angle Turnarounds"),
        ("pure_black_silhouette_grayscale_proof.png", "Tab 3 Pure Charcoal Silhouette & Grayscale Proof"),
        ("expression_matrix_6states.png", "Tab 3 6-State Expression Matrix"),
    ]
    existing_imgs = json.loads(_run(["gdocs", "readonly", "list-images", doc_id, "--json"])) or []
    existing_by_tab: dict[str, int] = {}
    for im in existing_imgs:
        tid = im.get("tab_id") or im.get("tabId") or ""
        existing_by_tab[tid] = existing_by_tab.get(tid, 0) + 1

    tab3_id = tab_map["Tab 3: Visual DNA & Model Sheets"]
    if existing_by_tab.get(tab3_id, 0) == 0:
        for img_name, _ in tab3_images:
            img_p = bible_dir / "assets" / img_name
            if img_p.is_file():
                _run(["gdocs", "mutate", "insert-image-from-file", doc_id, str(img_p), "--tab", tab3_id])

    tab4_id = tab_map["Tab 4: Pixar Color Script"]
    if ep_dir is not None and existing_by_tab.get(tab4_id, 0) == 0:
        cs_img = ep_dir / "color_script_18frames.png"
        if cs_img.is_file():
            _run(["gdocs", "mutate", "insert-image-from-file", doc_id, str(cs_img), "--tab", tab4_id])

    tab6_id = tab_map["Tab 6: Legal IP & Merch Gate"]
    plush_p = bible_dir / "assets" / "plushie_shelf_gate_proof.png"
    if plush_p.is_file() and existing_by_tab.get(tab6_id, 0) == 0:
        _run(["gdocs", "mutate", "insert-image-from-file", doc_id, str(plush_p), "--tab", tab6_id])

    doc_url = _run(["gdocs", "readonly", "get-url", doc_id]).splitlines()[-1].strip()
    return {"doc_id": doc_id, "url": doc_url, "tabs": tab_map}


def upload_episode_drive_package(
    ep_dir: Path,
    folder_name: str,
    existing_folder_id: str | None = None,
) -> dict[str, Any]:
    if existing_folder_id:
        root_id = existing_folder_id
    else:
        root_out = _run(["gdrive", "mutate", "mkdir", folder_name])
        root_id = _extract_id(root_out)

    existing_children = json.loads(_run(["gdrive", "readonly", "ls", root_id, "--json"])) or []
    existing_map = {item["name"]: item["id"] for item in existing_children}

    subfolders = {}
    for sf in ("01_Videos_Masters", "02_Thumbnails_Test_And_Compare", "03_Subtitles_And_Localization", "04_Scripts_Dossier_And_Manifest"):
        if sf in existing_map:
            subfolders[sf] = existing_map[sf]
        else:
            sf_out = _run(["gdrive", "mutate", "mkdir", sf, "--parent", root_id])
            subfolders[sf] = _extract_id(sf_out)

    uploaded: list[dict[str, str]] = []

    def _up(path: Path, parent_id: str) -> None:
        if path.is_file():
            res = _run(["gdrive", "mutate", "upload", str(path), "--parent", parent_id, "--json"])
            uploaded.append({"name": path.name, "id": _extract_id(res)})

    # Videos
    for vname in ("ep01_master_16x9.mp4", "ep01_subtitled_preview_16x9.mp4", "ep01_hook_short_9x16.mp4"):
        _up(ep_dir / "output" / vname, subfolders["01_Videos_Masters"])

    # Thumbnails & Color Script
    for tname in ("thumb_A.png", "thumb_B.png", "thumb_C.png", "glance_test_sheet.png"):
        _up(ep_dir / "thumbnails" / tname, subfolders["02_Thumbnails_Test_And_Compare"])
    _up(ep_dir / "color_script_18frames.png", subfolders["02_Thumbnails_Test_And_Compare"])

    # Subtitles & Localization
    _up(ep_dir / "subtitles" / "en.srt", subfolders["03_Subtitles_And_Localization"])
    _up(ep_dir / "subtitles" / "en.vtt", subfolders["03_Subtitles_And_Localization"])
    loc_dir = ep_dir / "localization"
    if loc_dir.is_dir():
        for p in sorted(loc_dir.rglob("*")):
            if p.suffix in (".srt", ".vtt", ".json") and p.name != "tier1_translations.json":
                _up(p, subfolders["03_Subtitles_And_Localization"])

    # Scripts, Dossier & Manifest
    for doc_name in (
        "funnel_100_10_1.md",
        "greenlight_scorecard.json",
        "claim_graph_dossier.md",
        "claim_graph_dossier.json",
        "av_script_two_column.md",
        "youtube_upload_manifest.json",
        "post_upload_diagnostic_playbook.md",
        "qa_signoff_report.md",
    ):
        _up(ep_dir / doc_name, subfolders["04_Scripts_Dossier_And_Manifest"])

    folder_url = _run(["gdrive", "readonly", "url", root_id]).splitlines()[-1].strip()
    return {"folder_id": root_id, "folder_url": folder_url, "subfolders": subfolders, "uploaded_count": len(uploaded), "files": uploaded}


def update_episode_drive_in_place(
    ep_dir: Path,
    manifest_json: Path,
    bible_assets_dir: Path | None = None,
) -> dict[str, Any]:
    """Update modified v2 files in-place inside existing Google Drive folder preserving all shared File IDs/URLs."""
    prev = json.loads(manifest_json.read_text(encoding="utf-8"))
    ep_pkg = prev["episode_drive_package"]
    id_by_name = {f["name"]: f["id"] for f in ep_pkg.get("files", [])}
    subfolders = ep_pkg["subfolders"]

    local_candidates: list[tuple[Path, str]] = []
    for vname in ("ep01_master_16x9.mp4", "ep01_subtitled_preview_16x9.mp4", "ep01_hook_short_9x16.mp4"):
        local_candidates.append((ep_dir / "output" / vname, subfolders["01_Videos_Masters"]))
    for tname in ("thumb_A.png", "thumb_B.png", "thumb_C.png", "glance_test_sheet.png"):
        local_candidates.append((ep_dir / "thumbnails" / tname, subfolders["02_Thumbnails_Test_And_Compare"]))
    local_candidates.append((ep_dir / "color_script_18frames.png", subfolders["02_Thumbnails_Test_And_Compare"]))
    if bible_assets_dir is not None and (bible_assets_dir / "cast_lineup_turnarounds.png").is_file():
        local_candidates.append((bible_assets_dir / "cast_lineup_turnarounds.png", subfolders["02_Thumbnails_Test_And_Compare"]))

    local_candidates.append((ep_dir / "subtitles" / "en.srt", subfolders["03_Subtitles_And_Localization"]))
    local_candidates.append((ep_dir / "subtitles" / "en.vtt", subfolders["03_Subtitles_And_Localization"]))
    loc_dir = ep_dir / "localization"
    if loc_dir.is_dir():
        for p in sorted(loc_dir.rglob("*")):
            if p.suffix in (".srt", ".vtt", ".json") and p.name != "tier1_translations.json":
                local_candidates.append((p, subfolders["03_Subtitles_And_Localization"]))

    for doc_name in (
        "funnel_100_10_1.md",
        "greenlight_scorecard.json",
        "claim_graph_dossier.md",
        "claim_graph_dossier.json",
        "av_script_two_column.md",
        "youtube_upload_manifest.json",
        "post_upload_diagnostic_playbook.md",
        "qa_signoff_report.md",
    ):
        local_candidates.append((ep_dir / doc_name, subfolders["04_Scripts_Dossier_And_Manifest"]))

    updated_files: list[dict[str, str]] = []
    for local_p, parent_id in local_candidates:
        if not local_p.is_file():
            continue
        existing_id = id_by_name.get(local_p.name)
        if existing_id:
            _run(["gdrive", "mutate", "update", existing_id, str(local_p)])
            updated_files.append({"name": local_p.name, "id": existing_id, "mode": "updated_in_place"})
        else:
            res = _run(["gdrive", "mutate", "upload", str(local_p), "--parent", parent_id, "--json"])
            new_id = _extract_id(res)
            updated_files.append({"name": local_p.name, "id": new_id, "mode": "uploaded_new"})

    return {
        "folder_id": ep_pkg["folder_id"],
        "folder_url": ep_pkg["folder_url"],
        "subfolders": subfolders,
        "uploaded_count": len(updated_files),
        "files": [{"name": f["name"], "id": f["id"]} for f in updated_files],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Publish 7-Tab Studio Bible Doc & Episode Package to Drive")
    parser.add_argument("episode_dir", type=Path)
    parser.add_argument("--bible", type=Path, default=Path("studio_bible"))
    parser.add_argument("--folder-name", default="YouTube Studio - Pilot Episode 1 Complete Package")
    parser.add_argument("--existing-doc-id", default=None, help="Reuse existing Google Doc ID")
    parser.add_argument("--existing-folder-id", default=None, help="Reuse existing Google Drive Folder ID")
    parser.add_argument("--in-place-manifest", type=Path, default=None, help="Update Drive files in-place using IDs in cloud_publish_result.json")
    parser.add_argument("--skip-import", action="store_true", help="Skip re-importing markdown tabs")
    args = parser.parse_args(argv)

    bible_res = publish_studio_bible_doc(
        args.bible,
        ep_dir=args.episode_dir,
        existing_doc_id=args.existing_doc_id,
        skip_import=args.skip_import,
    )
    if args.in_place_manifest and args.in_place_manifest.is_file():
        drive_res = update_episode_drive_in_place(args.episode_dir, args.in_place_manifest, bible_assets_dir=args.bible / "assets")
    else:
        drive_res = upload_episode_drive_package(
            args.episode_dir,
            args.folder_name,
            existing_folder_id=args.existing_folder_id,
        )
    out = {"studio_bible_doc": bible_res, "episode_drive_package": drive_res}
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
