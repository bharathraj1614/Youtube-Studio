# Tab 3: Visual DNA, Shape Language & Studio Model Sheets

All character visuals in **The Clockwork Archive & Decision Engine** are rendered programmatically in PyCairo via `studio_engine/production/rig_2d_on_twos.py` (`DEFAULT_CAST_PROFILES`) and composited into `24 FPS` multi-plane scenes with cold-press paper grain (`compositor_25d.py`).

---

## 1. Non-Negotiable Visual DNA Invariants

1. **Warm Charcoal-Espresso Contours (`#231F20`):** Every outer silhouette, facial line, and prop contour uses **`#231F20`** (`CHARCOAL_CONTOUR_HEX`). **Pure digital black (`#000000`) is strictly prohibited.**
2. **Animation "On Twos" (`12 FPS`) in `24 FPS` Parallax Space:** Characters hold every key pose for 2 cinema frames (`pose_step = frame_idx // 2`) while camera drift, atmospheric haze, and `1.14x` overscanned plates glide smoothly at `24 FPS`.
3. **Single-Plane Cel Shading:** Light originates strictly from the **upper-right**, casting a clean crisp shadow plane (`primary_shadow` at `0.72` opacity and `skin_shadow` at `0.60` opacity) along the left contour edge, paired with subtle halftone/paper texture accents.
4. **Disney/Pixar Shape Language Polarity:**
   - **Circle (`mira`):** Warmth, curiosity, human approachability (`head_shape: circle`, `coat_trapezoid`).
   - **Square (`aldous`):** Stubborn institutional stability and archival precision (`head_shape: rounded_square`, `square_vest`).
   - **Wide Circle + Inverted Triangle (`pip`):** Springy kinetic energy, impetuous speed, playful volatility (`head_shape: circle_wide`, `turtleneck_triangle`).
   - **Angular Diamond + Tall Monolith (`archon`):** Cold precision, vertical dominance, calculated danger (`head_shape: angular_diamond`, `monolith_cloak`).

---

## 2. Proportion, Line-Weight & Silhouette Blueprint

| Cast ID | Height Scale | Head Geometry | Torso Geometry | Base Head Radius (`head_r`) | Base Torso Height (`body_h`) | Primary Contour Stroke | Limb Stroke |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`mira`** | `0.96x` | `circle` | `coat_trapezoid` (`36->54`) | `46.1 px` (`48 * 0.96`) | `129.6 px` (`135 * 0.96`) | `4.03 px` (`4.2 * h_scale`) | `8.16 px` |
| **`aldous`** | `1.05x` | `rounded_square` | `square_vest` (`44x`) | `50.4 px` (`48 * 1.05`) | `141.8 px` (`135 * 1.05`) | `4.41 px` (`4.2 * h_scale`) | `8.93 px` |
| **`pip`** | `0.84x` | `circle_wide` (`1.08x0.94`) | `turtleneck_triangle` (`50->34`) | `40.3 px` (`48 * 0.84`) | `113.4 px` (`135 * 0.84`) | `3.53 px` (`4.2 * h_scale`) | `7.14 px` |
| **`archon`** | `1.15x` | `angular_diamond` | `monolith_cloak` (`46->72`) | `55.2 px` (`48 * 1.15`) | `155.3 px` (`135 * 1.15`) | `4.83 px` (`4.2 * h_scale`) | `9.78 px` |

- **Ground Cast Shadow:** Elliptical `#231F20` shadow at `0.22` alpha (`scale(1.0, 0.24)`), omitted in pure silhouette and plushie proofs.
- **Plushie Mode Override (`plushie_mode=True`):** Compresses height scale by `0.76x`, enlarges head radius (`58.0 * h_scale`), shortens torso (`95.0 * h_scale`), thickens limb strokes (`10.0 * h_scale`), and simplifies arms/props for shelf durability.

---

## 3. Asymmetric Early-Warning Anchor Details

Each character carries small, non-symmetric anchor traits designed to expose visual drift or model-flipping errors immediately:

1. **`mira` (`left_silver_hoop_and_amber_pin`):** Single circular earring on her **left ear** (`-head_r * 0.98`) + circular `#F59E0B` amber lapel pin on her **left lapel** (`-18 * h_scale`), plus swept asymmetric bob silhouette.
2. **`aldous` (`notched_left_brass_spectacle`):** **Left lens rim** rendered in bright `#38BDF8` sky highlight (`idx_e == 0`) contrasting against his `#231F20` right lens rim, paired with his right-hand `brass_chronometer`.
3. **`pip` (`left_crooked_coral_scarf`):** Long crooked `#F97316` coral scarf trailing **strictly off his left shoulder** (`-32` to `-78 * h_scale`), paired with an off-center double hair cowlick spike.
4. **`archon` (`right_glowing_ocular_dial`):** Glowing `#DC2626` crimson ocular reticle ring locked exclusively over his **right eye** (`eye_positions[-1]`), topped by a sharp symmetrical cowl peak.

---

## 4. Locked 7-Swatch Hex Palettes (`DEFAULT_CAST_PROFILES` Exact Match)

| Character | `skin` | `skin_shadow` | `hair` | `primary` | `primary_shadow` | `accent` | `contour` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`mira`** | `#F0C8A4` | `#D69E74` | `#3B2820` | `#264653` | `#182D36` | `#F59E0B` | `#231F20` |
| **`aldous`** | `#E6BE9A` | `#C59772` | `#94A3B8` | `#4A3B32` | `#2E241E` | `#38BDF8` | `#231F20` |
| **`pip`** | `#F4D1B6` | `#D8AA88` | `#7C2D12` | `#334155` | `#1E293B` | `#F97316` | `#231F20` |
| **`archon`** | `#CBD5E1` | `#94A3B8` | `#1E293B` | `#1E1B2E` | `#12101D` | `#DC2626` | `#231F20` |

---

## 5. Studio Proof Sheets & Turnaround / Expression / Action Specs

Generated directly from `studio_engine.production.rig_2d_on_twos.export_studio_bible_sheets`:

1. **5-Angle Turnaround & Height Lineup (`studio_bible/assets/cast_lineup_turnarounds.png`):**
   - Renders all 4 characters across **5 locked angles**: `front`, `three_quarter_right`, `profile_right`, `three_quarter_back`, and `back` on `#F4EFE6` archival parchment.
   - Verifies clean `0.84 -> 0.96 -> 1.05 -> 1.15` staircase height progression and consistent asymmetric anchor alignment across rotations.
2. **Pure Charcoal Silhouette & Grayscale Value Test (`studio_bible/assets/pure_black_silhouette_grayscale_proof.png`):**
   - **Top Row:** Pure `#231F20` flat silhouette strip proving instant cast recognition purely from outer shape (Mira's bob + trapezoid coat, Aldous's square head + rectangular vest, Pip's cowlick + trailing left scarf + inverted triangle, Archon's tall horned cowl + sweeping monolith).
   - **Bottom Row:** Luminance-weighted grayscale strip (`0.299R + 0.587G + 0.114B`) proving clean tonal separation between face, garment, and accent highlights before color is added.
3. **6-State Expression & Micro-Expression Matrix (`studio_bible/assets/expression_matrix_6states.png`):**
   - Renders all 4 cast members across **6 canonical emotional states**: `happy` (upward mouth arc + RMS lip animation), `sad` (inverted brow slant + downturned arc), `angry` (sharp inward V-brows + downturned jaw), `surprised` (widened `9.2 * h_scale` eyes + elevated brows + open O-mouth), `confused` (asymmetric single-brow tilt), and `neutral` (flat analytical baseline).
   - Paired dynamically during playback with a stepped **blink cycle** (`pose_step % 42 in (39, 40)`) and **24-FPS RMS audio-driven mouth viseme height** (`open_h = min(13.0, rms_amp * 14.0)`).
4. **Canonical Action Poses (3–5 Poses per Character):**
   - **Pose A — Analytical Rest (`rms_amp = 0.0`, `pose_step % 4`):** Subtle `2.4 rad/s` chest breathing (`breath_y`) with prop held at waist-chest height.
   - **Pose B — Active Hypothesis Gesture (`rms_amp > 0.15`):** Right arm lifts (`gesture_lift = sin(t * 3.1) * 14.0`), projecting `ledger_notebook`, `brass_chronometer`, `receipt_spool`, or `glass_contract` forward as mouth visemes track speech amplitude.
   - **Pose C — Twist Recoil (`emotion = surprised`):** Expanded eye radius (`9.2`), raised brows (`-4.0 * h_scale`), head tilt (`0.045 rad`), reacting alongside the `isometric_3d_diagram` host corner plinth.
   - **Pose D — Confrontation Brace (`emotion = angry`, `three_quarter_right`):** Forward brow angle (`±4.5 * h_scale`), firm lower lip tension, locked asymmetric lapel/ocular accent facing opponent.

---

## 6. Always / Never Rules

- **ALWAYS** render outer contours, facial strokes, and prop outlines in warm charcoal-espresso **`#231F20`**.
- **ALWAYS** keep character/diagram animation stepped on twos (**`12 FPS`**) while camera pans glide at **`24 FPS`**.
- **ALWAYS** verify asymmetric anchor placement (Mira left hoop/pin, Aldous left spectacle highlight, Pip left scarf, Archon right glowing ocular dial) before exporting plates.
- **NEVER** use `#000000` pure digital black anywhere in linework, shadows, or pure silhouette tests.
- **NEVER** mirror character assets horizontally (`scale(-1, 1)`), which silently flips asymmetric anchors and breaks viewer spatial continuity.
- **NEVER** animate soft multi-stop airbrush gradients on characters—preserve crisp single-plane cel shadows.
