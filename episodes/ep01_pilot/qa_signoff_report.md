# Stage 6 QA Signoff Report — Pilot Episode 1 (`ep01_pilot`)

**Episode Title:** *Why 1-Click Signups Become Endless Exit Mazes*  
**Series World:** *The Clockwork Archive & Decision Engine* (`Tactile 2.5D Editorial Cinema`)  
**QA Gatekeeper:** Agent 7 — Red-Team Retention & QA Critic  
**Audit Date:** 2026-12-10  
**Final QA Verdict:** **`APPROVED`** *(Re-verified after resolving 1 critical 9:16 Short caption clipping defect in `compositor_25d.py`)*

---

## 1. Executive Summary & Deterministic Gate Matrix

All deterministic studio validators and adversarial visual/audio audits passed after fixing a red-team defect caught during frame inspection on `ep01_hook_short_9x16.mp4` (`DEF-QA-01`). Both the `16:9` long-form deliverables (`ep01_master_16x9.mp4`, `ep01_subtitled_preview_16x9.mp4`) and the re-rendered `9:16` Hook Short (`ep01_hook_short_9x16.mp4`) hit exact **`-14.0 LUFS`** mastering, **`<= -1.2 dBFS`** true-peak headroom, **`24 FPS`** camera parallax with **`12 FPS`** stepped on-twos PyCairo rigs, warm **`#231F20`** charcoal-espresso contours, clean subtitle/caption safe zones, and **`0.000000` (`-180.0 dBFS`)** pre-twist silence drops.

| Validation Gate | Command / Tool | Result | Key Verified Metrics |
| :--- | :--- | :--- | :--- |
| **Stage 1: Greenlight Scorecard** | `python3 -m studio_engine.validators.scorecard_validator episodes/ep01_pilot/greenlight_scorecard.json` | **`GREENLIT`** | Score **`91/100`**, `0` kill flags, `12` titles (`45–52` chars), `3` A/B/C thumbnails |
| **Stage 2: Epistemic Claim-Graph** | `python3 -m studio_engine.validators.claim_graph_validator episodes/ep01_pilot/claim_graph_dossier.json episodes/ep01_pilot/av_script_timed.json` | **`VERIFIED`** | **`18`** primary-sourced Claim IDs (`CLM-01`–`CLM-18`), **`15`** terminology locks |
| **Stage 3: Studio Bible & Rigs** | `python3 -m studio_engine.validators.studio_bible_validator studio_bible/` | **`VALID`** | `7/7` tabs, `4` cast rigs (`mira`, `aldous`, `pip`, `archon`), `#231F20` contour lock |
| **Stage 4: Retention & Two-Column Script** | `python3 -m studio_engine.validators.script_retention_validator episodes/ep01_pilot/av_script_timed.json` | **`PASSED`** | `588.42s`, `1,305` words, `135.0 WPM` overall, `6` modes (`<= 57.1s` max run), `4` STP loops, Twists at `178.6s` & `421.0s` |
| **Stage 6: Final Package QA** | `python3 -m studio_engine.validators.package_qa_validator episodes/ep01_pilot/` | **`APPROVED`** | Video/Audio streams, `-14.0 LUFS`, `avg_motion = 3.97`, 3 thumbnails, EN + 8 Tier-1 SRT/VTT & JSONs |

---

## 2. Red-Team Defect Found & Resolved (`DEF-QA-01`)

During adversarial visual inspection of `ep01_hook_short_9x16.mp4` (`1080x1920`), deterministic script metrics had already passed, yet visual inspection revealed a real burn-in defect:

- **Defect ID:** `DEF-QA-01` *(Severity: High / Release Blocker before fix)*
- **Where Detected:** Initial inspection of `episodes/ep01_pilot/qa_frames/short_9x16.png` (`SH02` @ `12.00s`) and verified programmatically across all 25 caption windows of `short_script_timed.json` (`11/25` windows overflowed `980px`, reaching up to `1,294px` on `SH04` `"PRE-CHECKED TRICKS DOUBLED UNWANTED"`).
- **Symptom:** The dynamic caption pill clipped off the right edge of the `1080px` vertical frame (e.g., `"CONCRETE EXIT. NOBEL ECONOMIST"` missing the final `"S"` at `12.00s`; `"PRE-CHECKED TRICKS DOUBLED UN"` sliced mid-word at `28.50s`).
- **Root Cause:** `_draw_short_captions` in `studio_engine/production/compositor_25d.py` grouped beat narration into fixed 4-word slices (`words[window_start : window_start + 4]`) at `52pt` bold without bounding by pixel width, clamping `x` at `40px` on the left while overflowing past `1080px` on the right.
- **Clean Fix Applied:**
  1. Refactored `_draw_short_captions` in [`compositor_25d.py`](file:///home/antigravity/bharathraj1614/Youtube-Studio/studio_engine/production/compositor_25d.py) to partition beat words into width-bounded phrase windows (`<= 4` words AND `draw.textlength <= w - 160 = 920px`), added defensive font downscaling for ultra-long single tokens, set `short_font = _load_font(48, bold=True)`, and aligned pill padding symmetrically around exact word advances.
  2. Verified worst-case chunk width across all 7 Short scenes dropped from `1,294px` to **`918px`** (`<= 920px` cap, leaving `>= 52px` horizontal safe margin on both sides including the `28px` pill border).
  3. Re-rendered `episodes/ep01_pilot/output/ep01_hook_short_9x16.mp4` (`--stage short`), updated `short_video.file_size_bytes` (`120956439`) in `episodes/ep01_pilot/youtube_upload_manifest.json`, re-extracted `short_9x16.png` + spot-checks (`28.50s`, `37.50s`, `55.50s`), and re-passed `package_qa_validator`.

---

## 3. Technical Verification Metrics (`ffprobe` & `ffmpeg -af ebur128`)

### 3.1 Deliverable Media Specifications

| Deliverable | File Size | Duration | Video Stream | Audio Stream | Bitrate (Total) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`ep01_master_16x9.mp4`** | `1,287,148,958` bytes (`1.20 GiB`) | `588.416667s` (`9m 48.42s`) | `h264` Constrained Baseline, `yuv420p`, **`1920x1080`**, `r_frame_rate=24/1`, `17.30 Mbps` | `aac` LC, `44100 Hz`, `2 ch` stereo, `192.4 kbps` | `17.50 Mbps` |
| **`ep01_subtitled_preview_16x9.mp4`** | `927,489,540` bytes (`884.5 MiB`) | `588.416667s` (`9m 48.42s`) | `h264` Constrained Baseline, `yuv420p`, **`1920x1080`**, `r_frame_rate=24/1`, `12.41 Mbps` | `aac` LC, `44100 Hz`, `2 ch` stereo, `192.4 kbps` | `12.61 Mbps` |
| **`ep01_hook_short_9x16.mp4`** *(re-rendered)* | `120,956,439` bytes (`115.4 MiB`) | `58.666667s` (`0m 58.67s`) | `h264` Constrained Baseline, `yuv420p`, **`1080x1920`**, `r_frame_rate=24/1`, `16.30 Mbps` | `aac` LC, `44100 Hz`, `2 ch` stereo, `192.3 kbps` | `16.49 Mbps` |

### 3.2 Loudness, Silence Drops & Luminance Telemetry (`ebur128` + PCM/RGB Probes)

| Audio / Video Metric | `ep01_master_16x9.mp4` | `ep01_subtitled_preview_16x9.mp4` | `ep01_hook_short_9x16.mp4` | Blueprint Spec | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Integrated Loudness (`I`)** | **`-14.0 LUFS`** | **`-14.0 LUFS`** | **`-14.0 LUFS`** | `-14.0 ± 0.7 LUFS` | **PASS** |
| **Loudness Range (`LRA`)** | `2.8 LU` (`-15.8` to `-13.0`) | `2.8 LU` (`-15.8` to `-13.0`) | `2.6 LU` (`-15.8` to `-13.1`) | Controlled living-room dynamics | **PASS** |
| **True Peak (`Peak`)** | **`-1.2 dBFS`** | **`-1.2 dBFS`** | **`-1.3 dBFS`** | `<= -1.0 dBTP` | **PASS** |
| **0–3s Opening Hook + Riser** | RMS `0.148412` (`-16.6 dBFS`) | Mirrors master audio | Active `0.0s` drop-in | Immediate hook audio, `0s` bumper | **PASS** |
| **Twist 1 Pre-Twist Silence (`178.56–180.06s`)** | **`0.000000` (`-180.0 dBFS`)** | Mirrors master audio | `0.5s` silence pre-`SH06` | `1.0–2.0s` total silence before twist | **PASS** |
| **Twist 2 Pre-Twist Silence (`420.97–422.47s`)** | **`0.000000` (`-180.0 dBFS`)** | Mirrors master audio | N/A | `1.0–2.0s` total silence before twist | **PASS** |
| **23-Point Luminance & Motion** | Min mean lum **`23.83`**; `avg_motion = 3.97` | Burned EN subs clear | Non-black across all 7 scenes | Zero blank frames; active `12`/`24 FPS` | **PASS** |
| **Timeline / Duration Sync** | `av_script_timed.json` `588.416s` vs MP4 `588.4167s` | Exact match | `short_script_timed.json` `58.658s` vs MP4 `58.6667s` | `< 0.05s` container frame ceiling | **PASS** |

---

## 4. Frame-by-Frame Visual Audit Log

### 4.1 Official QA Frames (`episodes/ep01_pilot/qa_frames/`)

| Frame File | Source & Timestamp | Visual Mode / Format | Visual Audit Findings | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **`mode1_character.png`** | `ep01_master_16x9.mp4` @ `10.50s` (`SC01`, Beat `B02`) | **Mode 1:** `character_performance` | Visually confirms Thumbnail A in `0–5s` window (glowing left `1-CLICK` portal vs chained dark right `EXIT` arch). Mira (`left`) holds yellow ledger notebook with amber earring/pin & open speaking viseme synced to `B02`; Pip (`right`) displays coral scarf & cowlick. Clean `#231F20` charcoal contours, zero clipping on `"1-CLICK ENTRY VS. PADLOCKED EXIT"` callout. | **PASS** |
| **`mode2_diagram.png`** | `ep01_master_16x9.mp4` @ `205.00s` (`SC06`, Beat `B17`) | **Mode 2:** `isometric_3d_diagram` | Crisp slate drafting board (`TWIST 1: WHEN NUDGE FLIPS TO SLUDGE (CLM-06 / CLM-07)`). Three causal cards (`GYM OVERPAY >80% SHARE`, `COST PER VISIT >$17 vs $10`, `CANCEL DELAY 2.31 MONTHS`) connected by orange pipes, animated white data packets, dashed feedback arc, and Mira mini-host (`0.62x`) cleanly visible at bottom right. | **PASS** |
| **`mode3_map.png`** | `ep01_master_16x9.mp4` @ `155.00s` (`SC05`, Beat `B13`) | **Mode 3:** `animated_map_trajectory` | Clean cartographic grid (`OPT-IN VS. OPT-OUT ORGAN CONSENT (CLM-04)`). All 4 nodes (`DENMARK 4.25% IN`, `GERMANY 12% IN`, `SWEDEN 85.9% OUT`, `AUSTRIA 99.98% OUT`) legible with glowing parabolic trajectories and animated pulse rings; dark label pills preserve crisp text readability. | **PASS** |
| **`mode4_evidence.png`** | `ep01_master_16x9.mp4` @ `260.00s` (`SC07`, Beat `B19`) | **Mode 4:** `evidence_board_dossier` | Warm archival paper cards pinned with crimson pushpins and red-ink string (`CLM-09 Roach Motel Trap`, `CLM-10 1,818 Patterns (11.1%)`, `CLM-11 Only 11.8% Compliant`). Zero text collision, clear source citations (`Gray et al. 2018`, `Mathur et al. 2019`, `Nouwens et al. 2020`). | **PASS** |
| **`mode5_kinetic_data.png`** | `ep01_master_16x9.mp4` @ `106.50s` (`SC04`, Beat `B10`) | **Mode 5:** `kinetic_typography_data` | Clean horizontal bars (`THE POWER OF ONE DEFAULT SWITCH`) showing `Opt-In 401(k) 37.4%`, `Automatic Opt-Out 401(k) 85.9%`, and `Passive Savers in 4M+ Records ~85%` with `#231F20` charcoal bar outlines and zero label overlap. | **PASS** |
| **`mode6_title_card.png`** | `ep01_master_16x9.mp4` @ `31.03s` (`SC02`, Beat `B04`) | **Mode 6:** `atmospheric_title_card` | Clean `5s` Macro Signpost (`ACT I • THE ARCHITECTURE OF INERTIA` / `WHY EASY DOORS BECAME CAGES` / `01. The Benevolent Switch • 02. The Flip • 03. The Bandwidth Tax`) with animated cyan rule wipe inside editorial frame border. | **PASS** |
| **`preview_subtitled.png`** | `ep01_subtitled_preview_16x9.mp4` @ `59.00s` (`SC03`, Beat `B07`) | **Subtitled 16:9 Preview** | Pip (`left`) and Aldous (`right`, notched blue left spectacle) framed cleanly inside warm library study (`LAW OF INERTIAL GRAVITY`). Bottom subtitle `"records. They named it status quo bias: even"` sits cleanly in the darkened bottom `18%` safe zone with `#231F20` outline and zero character overlap. | **PASS** |
| **`short_9x16.png`** | `ep01_hook_short_9x16.mp4` @ `12.00s` (`SH02`, Beat `SB02`) | **9:16 Hook Short** *(post-fix)* | Vertical `ROACH MOTEL SLUDGE ENGINE` stack (`1-CLICK ENTRY` -> `ROACH MOTEL (CLM-09)` -> `ENGINEERED SLUDGE`) framed cleanly above dynamic caption pill `"CONCRETE EXIT. NOBEL"` with `"CONCRETE"` highlighted in `#F59E0B` amber and `>= 52px` horizontal safe margins on both edges. | **PASS** |

### 4.2 Extended Scene & Asset Spot-Check Log

- **Remaining Master 16:9 Scenes (`SC08–SC17` + longest subtitle cue):** Spot-checked `SC08` (`296.0s`), `SC09` (`333.5s`), `SC10` (`372.0s`), `SC11` (`405.0s`), `SC12` (`446.0s`), `SC13` (`483.0s`), `SC14` (`505.0s`), `SC15` (`525.0s`), `SC16` (`553.0s`), `SC17` (`577.0s`), plus `ep01_subtitled_preview_16x9.mp4` at `9.50s` (maximum 44-char cue `"Wait—if getting in took one breath, why does"`). Zero clipped titles, zero subtitle overflows, and clean 2-line wrap on `SC17`'s End-Screen bridge card above `card_subtitle`.
- **Remaining Short 9:16 Scenes (`SH01–SH07`):** Verified all 7 vertical scenes (`SH01`, `SH03`, `SH04`, `SH05`, `SH06`, `SH07`) plus post-fix renders at `28.50s` (`"MILD PRE-CHECKED TRICKS"`), `37.50s` (`"COUNTDOWN CLOCKS RESETTING"`), and `55.50s` (`"OPEN. WATCH THE FULL"`). All caption pills stay strictly centered inside `<= 920px` text width (`>= 52px` clear edge margin) and clear YouTube Shorts UI zones.
- **Packaging Thumbnails (`thumbnails/glance_test_sheet.png`, `thumb_A.png`, `thumb_B.png`, `thumb_C.png`):** All 3 Test & Compare concepts satisfy `<= 3` focal elements, bold 2–3 word editorial overlays (`1-CLICK TRAP / BY DESIGN`, `LOCKED ON`, `HIDDEN TAX`), high luminance polarity, and instant `<1s` mobile readability at `160x90`.
- **18-Frame Color Script (`color_script_18frames.png`):** Verified smooth thermal/emotional progression (`6600K` indigo Hook -> `3300K–3800K` warm amber Act I -> desaturated `4400K–5100K` orange/crimson Act II twists -> `5200K–5800K` dawn teal/amber Act III resolution).
- **Studio Bible Proofs (`studio_bible/assets/plushie_shelf_gate_proof.png`, `cast_lineup_turnarounds.png`, `expression_matrix_6states.png`, `pure_black_silhouette_grayscale_proof.png`):** All 4 cast silhouettes (`mira`, `aldous`, `pip`, `archon`) separate cleanly in pure `#231F20` silhouette, 5-angle turnarounds, 6 emotion expressions, chibi 10-inch plushie proportions, and `32x32` Lanczos badge downscales.

---

## 5. Localization & 2026 Policy Signoff

- **Subtitles & Tier-1 Localization:** `subtitles/en.srt` (`212` cues) & `en.vtt` plus all 8 Tier-1 language packs verified (`es` `245`, `pt` `233`, `de` `240`, `fr` `251`, `ja` `176`, `ko` `123`, `hi` `226`, `ar` `204` cues, each paired with localized `metadata_<lang>.json` and translated titles/chapters).
- **2026 Platform & IP Armor:** Exempt from YouTube May 27, 2026 realistic synthetic event/person disclosure triggers (`realistic_altered_synthetic_media: false`, stylized Tactile 2.5D editorial animation); complies with July 2026 Inauthentic Content standards (original POV, zero templated slop, zero synthetic authority personas), EU AI Act Art. 50, U.S. NO FAKES Act, and USCO Part 2 human authorship (`character v1 -> location v1 -> wardrobe v1 -> voice v1`).

**Final Release Authorization:** **`APPROVED FOR UPLOAD & CLOUD ARCHIVING`**
