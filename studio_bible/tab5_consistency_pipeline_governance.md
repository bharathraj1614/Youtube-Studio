# Tab 5: Cross-Episode Consistency & Hybrid 3D Pipeline Governance

To guarantee character likeness, unified lighting, and regulatory compliance across **100+ episodes**, **The Clockwork Archive & Decision Engine** enforces the **Four-Layer Identity Storage Protocol** anchored in `studio_bible/asset_locks.json`.

---

## 1. The Four-Layer Identity Storage Protocol

1. **Layer 1 — Locked Style Bible Tokens (6 Exact Tokens, Zero Drift):**
   - Canonical tokens locked verbatim in `asset_locks.json`:
     1. `stylized-3d-tactile-cinema`
     2. `unified-3d-lighting`
     3. `iconic-anthropomorphic-cast`
     4. `charcoal-espresso-contour`
     5. `50mm-rack-focus-depth`
     6. `cold-press-paper-grade`
   - **Zero Style Break Rule:** Every cast scene MUST be generated conditioned on `studio_bible/assets/char_ref_<id>.jpg` so fur, tailored suits, perspective, and contact shadows lock cleanly inside the 3D scene. Pasting flat 2D vectors over painterly backgrounds is **strictly forbidden**.

2. **Layer 2 — Master Character Reference Vault & 50mm Rack-Focus World Plates:**
   - **Master Character Reference Sheets (`studio_bible/assets/`):** Studio portraits (`char_ref_reynard.jpg`, `char_ref_aldous.jpg`, `char_ref_pip.jpg`, `char_ref_aurelius.jpg`) paired with `cast_lineup_turnarounds.png`, `pure_black_silhouette_grayscale_proof.png`, `expression_matrix_6states.png`, and `plushie_shelf_gate_proof.png`.
   - **Mode 1 Multi-Pose 3D Stills & Mode 2–6 Rack-Focus Bokeh Sets (`episodes/<ep_slug>/assets/plates/`):** Beat-level multi-pose stills (`sc01_pose_a/b/c`, `sc03_pose_a/b/c`, `sc08_pose_a/b`, `sc13_pose_a/b`, `sc16_pose_a/b/c`) paired with defocused 50mm set bokeh (`plate_3d_*.jpg`) for diagrams, maps, evidence cards, and title cards.

3. **Layer 3 — Hard Identity & Asymmetric Anchor Audits (`studio_bible_validator.py` + `compositor_25d.py`):**
   - Visual modes use `_draw_3d_host_medallion` (circular brass-framed 3D portrait medallion in Mode 2 diagrams) rather than flat stick figures.
   - `8-frame` cross-dissolves + `24 FPS` continuous parallax pan (`1.14x` overscan) keep beat transitions smooth while preserving character costume/species lock.

4. **Layer 4 — Sequential Version Locks (`character vX -> location vX -> wardrobe vX -> voice vX`):**
   - Declared explicitly inside `asset_locks.json -> episode_locks`:
     - **`ep01_pilot`:** `character v2 -> location v2 -> wardrobe v2 -> voice v2`
     - **`ep02_dynamic_pricing`:** `character v2 -> location v3 -> wardrobe v2 -> voice v2`
   - Any cast redesign increments versions sequentially and triggers full `studio_bible_validator.py` + sheet visual audits.

---

## 2. 7-Axis Character Stress-Test Matrix

All 4 iconic Stylized-3D cast leads (`reynard`, `aldous`, `pip`, `aurelius`) pass every axis:

| Axis | Stress Condition Verified | `reynard` (Fox) | `aldous` (Owl) | `pip` (Otter) | `aurelius` (White Lion) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Scale & Hierarchy** | Clear height polarity from compact `0.84x` Otter to towering `1.18x` Lion | PASS (`0.96x`) | PASS (`1.05x`) | PASS (`0.84x`) | PASS (`1.18x`) |
| **2. `160x90` Silhouette Check** | Instant species + prop recognition at mobile thumbnail size (`thumb_A/B/C.png`) | PASS (fox ears + notebook) | PASS (tufted owl + spectacles) | PASS (round cheeks + scarf) | PASS (white lion mane + suit) |
| **3. 6-State Expression Range** | Reads vividly across Curiosity, Coffee Warmth, Shock, Precision, Smugness & Determination | PASS | PASS | PASS | PASS |
| **4. Color Temp Range (`3200K–6800K`)** | Warm fur tones hold cleanly across golden morning terrace, banker-lamp study, & cold steel vault | PASS | PASS | PASS | PASS |
| **5. Multi-Character Contact Lighting** | Realistic floor shadows, rim-light bounce & desk occlusion between speaking characters | PASS | PASS | PASS | PASS |
| **6. Asymmetric Early-Warning Anchors** | Left ear notch + watch pin (`reynard`), left `#38BDF8` lens (`aldous`), left coral scarf (`pip`), right `#DC2626` monocle (`aurelius`) | PASS | PASS | PASS | PASS |
| **7. Distinct Neural Voice Signature** | Clear conversational vocal distinction across `en-US` profiles without impersonation | PASS (`EricNeural`) | PASS (`ChristopherNeural`) | PASS (`GuyNeural`) | PASS (`BrianNeural`) |

---

## 3. Studio Rejection Log (v0.1 through v2.0 Quality Gates)

| Draft ID | Target Asset | Rejected Design / Parameter | Failure Mode Caught | Permanent Studio Rule Enforced |
| :--- | :--- | :--- | :--- | :--- |
| **`REJ-001`** | Global Contours (`v0.1`) | `#000000` pure black outlines | Harsh synthetic contrast on TV screens | Locked `#231F20` charcoal-espresso (`CHARCOAL_CONTOUR_HEX`) |
| **`REJ-002`** | `aldous` Glasses (`v0.2`) | Symmetric dark spectacles | Undetected horizontal frame flips | Locked `#38BDF8` left lens rim (`notched_left_brass_spectacle`) |
| **`REJ-003`** | Double Silhouettes (`v0.3`) | Unlinked raster characters over vector passes | Double-contour collision artifacts | Unified reference-conditioned 3D scene pass |
| **`REJ-004`** | `pip` Silhouette (`v0.4`) | Generic tan coat without neck scarf | Merged silhouette at small sizes | Added chunky ribbed `#F97316` left coral wool scarf |
| **`REJ-005`** | Antagonist Suit (`v0.5`) | Solid crimson cloak overpowering set light | Broke `60/30/10` balance | Locked cream-ivory double-breasted suit + `#DC2626` right monocle |
| **`REJ-006`** | **`v1.0` Flat 2D Vector Overlays (`SC03` Screenshot Feedback)** | **Flat geometric PyCairo shapes pasted over `plate_archivist_study.jpg`** | **Looked unblended, lifeless, and cheaply pasted over detailed 3D architecture; lacked relatable emotional gravity** | **Replaced completely with Stylized-3D Fox/Owl/Otter/White-Lion reference-conditioned scene stills at `1.0x` natural light, 50mm rack-focus mode backgrounds, circular 3D host medallions, and zero `draw_character_pose` overlays** |

---

## 4. Voice & Persona Compliance Sheet (`tts_engine.py` Alignment)

Compliant with **YouTube July 2026 Inauthentic Content Policy**, **May 27, 2026 AI Disclosure Framework**, **EU AI Act Article 50**, and **U.S. NO FAKES Act**:

| Speaker ID | Assigned Voice Profile (`tts_engine.py`) | Pacing Map & Calibration | Real-Person Likeness? | Authority Impersonation? | Consent & Licensing Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`narrator`** | `en-US-AndrewMultilingualNeural` | `standard` (`+2%`), `decelerated` (`-9%`), `short` (`+12%`) | No (stock neural profile) | **No** (editorial guide citing Claim-Graph IDs) | Documented & `impersonates_real_expert: false` |
| **`reynard`** | `en-US-EricNeural` | Warm, conversational relatability (`+2%` / `-9%`) | No | **No** (fictional Red Fox investigator) | Logged in `asset_locks.json` (`consent_documented: true`) |
| **`aldous`** | `en-US-ChristopherNeural` | Measured archival precision (`-9%` to `+2%`) | No | **No** (fictional Owl archivist) | Logged in `asset_locks.json` (`consent_documented: true`) |
| **`pip`** | `en-US-GuyNeural` | Crisp energetic delivery (`+2%` to `+6%`) | No | **No** (fictional River Otter catalyst) | Logged in `asset_locks.json` (`consent_documented: true`) |
| **`aurelius`** | `en-US-BrianNeural` | Smooth charismatic authority (`-9%` to `+2%`) | No | **No** (fictional Ivory White Lion mogul) | Logged in `asset_locks.json` (`consent_documented: true`) |
