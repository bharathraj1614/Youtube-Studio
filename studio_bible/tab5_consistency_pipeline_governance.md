# Tab 5: Cross-Episode Consistency & Hybrid Pipeline Governance

To preserve character fidelity, visual continuity, and regulatory compliance across **100+ episodes**, **The Clockwork Archive & Decision Engine** enforces the **Four-Layer Identity Storage Protocol** backed by `studio_bible/asset_locks.json`.

---

## 1. The Four-Layer Identity Storage Protocol

1. **Layer 1 — Locked Text Spec & Zero-Drift Style Bible (6 Exact Tokens):**
   - Canonical tokens locked verbatim in `asset_locks.json`:
     1. `tactile-2.5d`
     2. `editorial-cinema`
     3. `charcoal-espresso-contour`
     4. `cold-press-paper`
     5. `on-twos-animation`
     6. `halftone-cel-shadow`
   - **Zero Synonym Drift:** Prompt engineers and directors must never swap `"charcoal-espresso-contour"` for `"black ink"` or `"halftone-cel-shadow"` for `"smooth gradient shading"`.

2. **Layer 2 — Separated Character Ground Truth Pack vs. Environment Style Boards + Anchor Keyframes:**
   - **Character Ground Truth Pack (`studio_bible/assets/`):** Vector turnarounds (`cast_lineup_turnarounds.png`), pure silhouette & grayscale proof (`pure_black_silhouette_grayscale_proof.png`), 6-state expression matrix (`expression_matrix_6states.png`), and plushie/badge gate (`plushie_shelf_gate_proof.png`).
   - **Environment Style Boards (`episodes/<ep_slug>/assets/plates/`):** Architectural background plates rendered strictly **without characters** and overscanned `1.14x` for smooth `24 FPS` parallax drift behind foreground vector rigs.

3. **Layer 3 — Hard Identity Lock via Human-Authored Programmatic Vector Rigs:**
   - Characters never hallucinate limb counts, proportions, or asymmetric pins across frames because `studio_engine/production/rig_2d_on_twos.py` deterministically draws every pose on twos (`12 FPS`, `pose_step = frame_idx // 2`) using `CHARCOAL_CONTOUR_HEX = "#231F20"` and `DEFAULT_CAST_PROFILES`.

4. **Layer 4 — Sequential Version Locks (`character vX -> location vX -> wardrobe vX -> voice vX`):**
   - Every episode declares its explicit four-stage dependency chain inside `asset_locks.json -> episode_locks`:
     - **`ep01_pilot`:** `character v1 -> location v1 -> wardrobe v1 -> voice v1`
     - **`ep02_dynamic_pricing` (Reserved Template):** `character v1 -> location v2 -> wardrobe v1 -> voice v1`
   - Changing any wardrobe prop or voice profile increments the downstream version token and triggers a mandatory `studio_bible_validator.py` + turnaround visual re-proof before rendering.

---

## 2. 7-Axis Character Stress-Test Matrix

All 4 cast members (`mira`, `aldous`, `pip`, `archon`) must pass every axis prior to locking `stress_test_7axis_passed: true`:

| Axis | Stress Condition Verified | `mira` | `aldous` | `pip` | `archon` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Perspective & Scale** | Holds proportions from `0.62x` diagram-corner host to `1.35x` hero close-up | PASS (`0.96x`) | PASS (`1.05x`) | PASS (`0.84x`) | PASS (`1.15x`) |
| **2. `160x90` Silhouette Compression** | Instant identification via `#231F20` outline alone at mobile thumbnail size | PASS (bob + trapezoid) | PASS (square vest + spectacles) | PASS (cowlick + trailing scarf) | PASS (tall diamond cowl + cloak) |
| **3. 6-State Emotion Extremes** | Distinct brows, eyes & jaw geometry across `happy`, `sad`, `angry`, `surprised`, `confused`, `neutral` | PASS | PASS | PASS | PASS |
| **4. Color Temperature Shifts (`2800K–6800K`)** | Skin/garment hue polarity stays clear across Act 1 cool blue & Act 2 warm/desaturated grades | PASS | PASS | PASS | PASS |
| **5. Two-Character Staging** | Zero limb/caption clipping at `±0.23w` 16:9 and `±0.25w` 9:16 spacing above bottom `18%` safe zone | PASS | PASS | PASS | PASS |
| **6. 5-Angle Asymmetric Anchor Survival** | Left hoop/pin (`mira`), left `#38BDF8` spectacle (`aldous`), left coral scarf (`pip`), right `#DC2626` dial (`archon`) remain consistent across turnarounds | PASS | PASS | PASS | PASS |
| **7. On-Twos Lip-Sync & Prop Grip** | `12 FPS` pose stepping + `24 FPS` RMS mouth visemes (`0..1`) + stable right-hand prop mount | PASS (`ledger_notebook`) | PASS (`brass_chronometer`) | PASS (`receipt_spool`) | PASS (`glass_contract`) |

---

## 3. Studio Rejection Log (Discarded Drafts & Guardrails)

| Draft ID | Target Asset | Rejected Design / Parameter | Failure Mode Caught | Permanent Studio Rule Enforced |
| :--- | :--- | :--- | :--- | :--- |
| **`REJ-001`** | Global Contour Linework (`v0.1`) | Pure digital black `#000000` outer strokes & cast shadows | Looked flat, harsh, and synthetic on `1080p` TV panels; lacked cold-press editorial warmth | Locked `CHARCOAL_CONTOUR_HEX = "#231F20"` across rigs, diagrams, thumbnails, and validator gate |
| **`REJ-002`** | `aldous` Eyewear Draft (`v0.2`) | Identical symmetric `#231F20` round glasses on both eyes | Failed Asymmetric Early-Warning Test; horizontal flips went unnoticed in early storyboards | Locked asymmetric `#38BDF8` notched left brass rim (`idx_e == 0`) vs right `#231F20` rim |
| **`REJ-003`** | Scene Background Plates (`v0.3`) | Raster AI plates containing baked-in background characters | Caused double-exposure artifacts behind `12 FPS` vector rigs and broke `0.72` luminance separation | Enforced Layer 2 strict separation: plates are character-free environments only |
| **`REJ-004`** | `pip` Silhouette Draft (`v0.4`) | Centered scarf + flat combed hair | Collapsed into generic short-coat silhouette against `mira` at `160x90` | Added double hair cowlick spikes + trailing left-shoulder `#F97316` coral scarf |
| **`REJ-005`** | `archon` Palette Draft (`v0.5`) | Saturated bright crimson cloak across full torso (`#DC2626`) | Overpowered 60/30/10 frame hierarchy and clashed with Mode 4 evidence pin strings | Restricted cloak to deep obsidian violet `#1E1B2E` (`#12101D` shadow), reserving `#DC2626` strictly for the `right_glowing_ocular_dial` |

---

## 4. Voice & Persona Compliance Sheet (`tts_engine.py` Alignment)

Compliant with **YouTube July 2026 Inauthentic Content Policy**, **May 27, 2026 AI Disclosure Framework**, **EU AI Act Article 50**, and **U.S. NO FAKES Act**:

| Speaker ID | Assigned Voice Profile (`tts_engine.py`) | Pacing Map & Calibration | Real-Person Likeness? | Authority Impersonation? | Consent & Licensing Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`narrator`** | `en-US-AndrewMultilingualNeural` | `standard` (`+2%`), `decelerated` (`-9%`) on twists, `short` (`+12%`) | No (synthetic stock neural profile) | **No** (editorial host, cites primary Claim-Graph sources) | Verified commercial neural TTS license; `impersonates_real_expert: false` |
| **`mira`** | `en-US-AriaNeural` | Expressive inquiry (`+2%` / `-9%`) | No | **No** (fictionalized `relatable_proxy`) | Consent/assignment logged in `asset_locks.json` (`consent_documented: true`) |
| **`aldous`** | `en-US-ChristopherNeural` | Measured archival cadence (`-9%` to `+2%`) | No | **No** (fictional archivist citing public papers) | Consent/assignment logged in `asset_locks.json` (`consent_documented: true`) |
| **`pip`** | `en-US-GuyNeural` | Crisp kinetic delivery (`+2%` to `+6%`) | No | **No** (fictional `chaotic_catalyst`) | Consent/assignment logged in `asset_locks.json` (`consent_documented: true`) |
| **`archon`** | `en-US-BrianNeural` | Cool deliberate cadence (`-9%` to `+2%`) | No | **No** (fictional `systemic_antagonist`) | Consent/assignment logged in `asset_locks.json` (`consent_documented: true`) |

---

## 5. Audio Mastering & Localization Governance

- **Audio Mixing Chain (`audio_mastering.py`):** Sculpted VO (`highpass=80Hz`, `-3.0 dB` cut at `280Hz`, `+2.5 dB` presence boost at `3.2kHz`, `2.8:1` compression) -> smooth `0.25s` vocal ducking over 4 ownable modular stems (`curiosity_pulse`, `investigative_tension`, `intimate_piano`, `climactic_bloom`) -> `-25 LUFS` room tone + stereo Foley + `0.40s` J-cuts + `1.0–2.0s` total pre-twist silence -> two-pass `loudnorm` to **`-14.0 LUFS` integrated (`<= -1.0 dBTP`)**.
- **Global Localization Lock:** Every episode exports `subtitles/en.srt`, `subtitles/en.vtt`, and 8 Tier-1 language tracks (`es`, `pt`, `de`, `fr`, `ja`, `ko`, `hi`, `ar`) audited by `package_qa_validator.py`.
