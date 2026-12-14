---
name: youtube-studio
description: >-
  Orchestrates a 7-agent Billion-Dollar YouTube Animation Studio pipeline to research,
  greenlight (100->10->1 funnel & >=80/100 scorecard), fact-check (Claim-Graph),
  maintain a 7-Tab Series & Character Bible, write high-retention Two-Column A/V scripts,
  render Tactile 2.5D Editorial Cinema videos (-14 LUFS, 12-FPS rigs in 24-FPS sets),
  generate A/B/C Test & Compare thumbnails, localize 8 Tier-1 languages, and run QA.
  Use when designing, greenlighting, scripting, rendering, localizing, or auditing animated YouTube episodes.
---

# YouTube Animation Studio Multi-Agent Orchestrator

This skill coordinates **7 specialized studio subagents** backed by deterministic Python validators (`studio_engine/validators/`) and the self-contained **Tactile 2.5D Editorial Cinema** production engine (`studio_engine/production/`).

## Studio Modes

Invoke the workflow suited to the user's request:
- `full-episode`: Runs Waves 1–6 end-to-end from `100 -> 10 -> 1` ideation through rendered MP4s, A/B/C thumbnails, 9-language subtitles, and QA sign-off.
- `bible-init`: Runs Agent 3 to initialize or update the 7-Tab `studio_bible/` and character proofs, gated by `studio_bible_validator.py`.
- `greenlight-only`: Runs Agent 1 + `scorecard_validator.py` to output `funnel_100_10_1.md` and `greenlight_scorecard.json`.
- `script-only`: Runs Agents 1–4 + `claim_graph_validator.py` and `script_retention_validator.py`.
- `render-package`: Runs Agents 5–7 to produce audio, 2.5D MP4s, A/B/C thumbnails, localization, and QA sign-off from an approved script.
- `post-upload-audit`: Applies Agent 7's 48-Hour & 14-Day YouTube Studio Retention & CTR Diagnostic Matrix.

## Multi-Agent Roster & Registration

Before running a pipeline, register each specialized subagent with `define_subagent` (`enable_write_tools: true`) and load its corresponding playbook from `./references/agents/`:

1. **`showrunner-packaging`** — Read `./references/agents/01_showrunner_packaging.md` and `./references/schemas/scorecard.schema.json`.
2. **`epistemic-policy-auditor`** — Read `./references/agents/02_epistemic_policy_auditor.md` and `./references/schemas/claim_graph.schema.json`.
3. **`show-bible-architect`** — Read `./references/agents/03_show_bible_architect.md` and `./references/schemas/asset_locks.schema.json`.
4. **`retention-scriptwriter`** — Read `./references/agents/04_retention_scriptwriter.md` and `./references/schemas/av_script.schema.json`.
5. **`visual-color-director`** — Read `./references/agents/05_visual_color_director.md` and `./references/schemas/color_script.schema.json`.
6. **`cinema-av-producer`** — Read `./references/agents/06_cinema_av_producer.md` and `./references/schemas/upload_manifest.schema.json`.
7. **`redteam-qa-critic`** — Read `./references/agents/07_redteam_qa_critic.md`.

Always pass `Model: "inherit"` and `Workspace: "inherit"` when calling `invoke_subagent`. Never run two subagents concurrently against the same target files.

## Mandatory Sequential Wave Execution & Deterministic Gates

### Wave 1 — Packaging-First Pre-Production (Showrunner)
1. Invoke `showrunner-packaging` to produce `episodes/<ep_slug>/funnel_100_10_1.md` and `episodes/<ep_slug>/greenlight_scorecard.json`.
2. **Gate 1 (Hard Stop)**:
   ```bash
   python3 -m studio_engine.validators.scorecard_validator episodes/<ep_slug>/greenlight_scorecard.json
   ```
   Must exit `0` (`total_score >= 80`, `0` kill flags, `>=10` titles, `>=3` thumbnail concepts).

### Wave 2 — Studio Bible & Epistemic Claim-Graph (Parallel on Disjoint Directories)
1. Invoke `show-bible-architect` targeting `studio_bible/` and `epistemic-policy-auditor` targeting `episodes/<ep_slug>/claim_graph_dossier.*`.
2. **Gate 2 (Hard Stop)**:
   ```bash
   python3 -m studio_engine.validators.studio_bible_validator studio_bible/
   ```

### Wave 3 — Retention A/V Scripting (Scriptwriter)
1. Invoke `retention-scriptwriter` to draft `episodes/<ep_slug>/av_script.json`, `episodes/<ep_slug>/av_script_two_column.md`, and `episodes/<ep_slug>/short_script.json`.
2. **Gate 3 (Hard Stop)**:
   ```bash
   python3 -m studio_engine.validators.claim_graph_validator episodes/<ep_slug>/claim_graph_dossier.json episodes/<ep_slug>/av_script.json
   python3 -m studio_engine.validators.script_retention_validator episodes/<ep_slug>/av_script.json
   ```
   If either validator fails, return exact diagnostics to `retention-scriptwriter` or `epistemic-policy-auditor` to fix before visual production begins.

### Wave 4 — Unified Stylized-3D Character Plates, Color Script & Thumbnails (Coordinator + Visual Director)
1. Lock 4 Master Stylized-3D Character References (`char_ref_*.jpg`) and generate reference-conditioned multi-pose scene plates (`ImagePaths=[char_ref_...]`) + matching Stylized-3D environment sets & thumbnail hero plates (`generate_image`, `AspectRatio: "16:9"`, plus `"9:16"` for Short) into `episodes/<ep_slug>/assets/plates/`.
2. Invoke `visual-color-director` to create `episodes/<ep_slug>/color_script_18frames.json`, render `color_script_18frames.png`, wire per-beat multi-pose `plate_file` & 6-mode visual payloads, and composite A/B/C Test & Compare thumbnails + `glance_test_sheet.png`.

### Wave 5 — Cinema Audio Mastering, 2.5D Rendering & Tier-1 Localization (Producer)
1. Invoke `cinema-av-producer` to execute:
   - `python3 -m studio_engine.production.tts_engine` (measures true beat timestamps & generates lip-sync RMS arrays).
   - Re-run `script_retention_validator` on `av_script_timed.json`.
   - `python3 -m studio_engine.production.audio_mastering` (`-14.0 LUFS` master + J/L-cuts + 1–2s pre-twist silences).
   - `python3 -m studio_engine.production.compositor_25d` (`ep01_master_16x9.mp4`, `ep01_subtitled_preview_16x9.mp4`, `ep01_hook_short_9x16.mp4`).
   - `python3 -m studio_engine.production.subtitle_generator` (English `.srt`/`.vtt` + 8 Tier-1 international languages `es, pt, de, fr, ja, ko, hi, ar`).

### Wave 6 — Red-Team Adversarial Audit & Cloud Publishing
1. Invoke `redteam-qa-critic` to run:
   ```bash
   python3 -m studio_engine.validators.package_qa_validator episodes/<ep_slug>/
   ```
   plus visual inspection of sampled rendered frames across all 6 visual modes, thumbnails, and character sheets.
2. Once `qa_signoff_report.md` marks `APPROVED`, optionally run `python3 -m studio_engine.publish.sync_cloud_deliverables` to update the live 7-Tab Google Doc and Google Drive release folder.
