# Tab 3: Visual DNA, Stylized-3D Cast Blending & Studio Model Sheets

Every episode in **The Clockwork Archive & Decision Engine** obeys the **Unified Stylized-3D World & Anti-Cutout Blending Law**: flat geometric 2D vector characters are strictly banned from appearing over 3D painted sets. Instead, iconic Stylized-3D characters are conditioned directly on `studio_bible/assets/char_ref_<id>.jpg` so fur, feathers, tailored fabric, cast shadows, and atmospheric perspective match the 3D environment light seamlessly (`compositor_25d.py` + `visual_modes_renderer.py`).

---

## 1. Non-Negotiable Visual DNA Invariants

1. **Unified 3D Materiality & Lighting Integration (Zero Cutout Slop):** Characters never sit like paper stickers over sets. Mode 1 renders reference-conditioned Stylized-3D multi-pose cinema shots (`sc01_pose_a/b/c`, `sc03_pose_a/b/c`, `sc08_pose_a/b`, `sc13_pose_a/b`, `sc16_pose_a/b/c`) at **full `1.0x` luminance**, enhanced only with `24 FPS` subtle parallax camera drift, `8-frame` cross-dissolves, and golden drifting volumetric dust motes.
2. **Warm Charcoal-Espresso Contours (`#231F20`) on Editorial UI & Diagrams:** Every card frame, isometric pipe border, map frame, and pure silhouette proof uses **`#231F20`**. **Pure digital black (`#000000`) is strictly prohibited.**
3. **50mm Rack-Focus World Continuity Across Modes 2–6:** When switching to Mode 2 diagrams (`isometric_3d_diagram`), Mode 3 maps (`animated_map_trajectory`), Mode 4 evidence boards (`evidence_board_dossier`), Mode 5 kinetic bars (`kinetic_typography_data`), or Mode 6 title cards (`atmospheric_title_card`), background plates use authentic `50mm` out-of-focus bokeh renders of the exact 3D hall, mahogany study, dark vault, and dawn terrace (`plate_3d_*.jpg`) paired with circular 3D Character Portrait Medallions (`_draw_3d_host_medallion`) in Mode 2.
4. **Pixar/Zootopia Shape Language Polarity:**
   - **Reynard (`reynard`, Fox `0.96x`):** Sharp triangular-muzzle cleverness tempered by warm golden fur, soft eyes, and tailored corduroy collar.
   - **Aldous (`aldous`, Owl `1.05x`):** Rounded-square feathered scholar mass in structured tweed projecting calm archival gravity.
   - **Pip (`pip`, Otter `0.84x`):** Compact buoyant silhouette wrapped asymmetrically in ribbed coral knit wool.
   - **Lord Aurelius (`aurelius`, White Lion `1.18x`):** Towering broad-shouldered cream three-piece tailoring and billowing sculpted white mane inspired by trending lion-boss aesthetics (*Sheru Bhai*).

---

## 2. Proportion, Wardrobe & Silhouette Blueprint

| Cast ID | Species / Role | Scale | Master Reference Sheet | Signature Silhouette Feature | Asymmetric Early-Warning Anchor |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`reynard`** | Red Fox (`relatable_proxy`) | `0.96x` | `char_ref_reynard.jpg` | Upright ears, tailored waistcoat, fluffy tail | **Left ear-tip notch** + left-lapel `#F59E0B` pocket watch pin |
| **`aldous`** | Great Horned Owl (`seasoned_guide`) | `1.05x` | `char_ref_aldous.jpg` | Plumed ear tufts, broad tweed vest | **Notched `#38BDF8` sky-blue left spectacle rim** + chronometer |
| **`pip`** | River Otter (`chaotic_catalyst`) | `0.84x` | `char_ref_pip.jpg` | Compact crouch, denim jacket, round cheeks | **Crooked `#F97316` coral wool scarf** off left shoulder + receipt roll |
| **`aurelius`** | White-Maned Lion (`systemic_antagonist`) | `1.18x` | `char_ref_aurelius.jpg` | Majestic ivory mane, double-breasted white suit | **`#DC2626` crimson-rimmed monocle + gold chain** over right eye |

---

## 3. Asymmetric Early-Warning Anchor Details

Every pose across multi-scene generation is audited for strict left/right anchor lock (`asset_locks.json`):

1. **`reynard`:** Small V-notch strictly on his **left ear tip** (`left_ear_tip_notch_and_lapel_watch_pin`) + circular antique watch lapel pin on his **left waistcoat chest** (`#F59E0B`).
2. **`aldous`:** Notched sky-blue (`#38BDF8`) trim strictly around his **left half-moon spectacle lens** paired with his antique brass chronometer.
3. **`pip`:** Chunky knitted coral (`#F97316`) scarf knot with **both ribbed wool ends trailing strictly over his left shoulder**.
4. **`aurelius`:** Single red-rimmed monocle (`#DC2626`) with delicate gold chain locked strictly over his **right eye**, contrasting cleanly against white fur and cream silk lapels.

---

## 4. Locked 7-Swatch Hex Palettes (`asset_locks.json` Exact Match)

| Character | `skin` | `skin_shadow` | `hair` | `primary` | `primary_shadow` | `accent` | `contour` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`reynard`** | `#D96B27` | `#A84A15` | `#EAE2D3` | `#2B3A4A` | `#182430` | `#F59E0B` | `#231F20` |
| **`aldous`** | `#8C6F52` | `#5A4432` | `#E8DFD1` | `#4A3B32` | `#2E241E` | `#38BDF8` | `#231F20` |
| **`pip`** | `#8D6B52` | `#5E4331` | `#ECE6DA` | `#334155` | `#1E293B` | `#F97316` | `#231F20` |
| **`aurelius`** | `#EDEAE2` | `#C9C2B2` | `#D9D2C5` | `#B58E4A` | `#1E1B2E` | `#DC2626` | `#231F20` |

---

## 5. Studio Proof Sheets & Multi-Pose Coverage (`studio_bible/assets/`)

Generated deterministically via `studio_engine/production/build_v2_3d_assets.py`:

1. **Master Cast Lineup & In-Scene Lighting Comparison (`studio_bible/assets/cast_lineup_turnarounds.png`):** Displays each Master Portrait next to two distinct in-set 3D acting angles verifying consistent ear notches, eyewear/monocle rims, fur density, and palette fidelity across warm tungsten, vault steel, and sunlit dawn light.
2. **Pure Charcoal Silhouette & Grayscale Value Test (`studio_bible/assets/pure_black_silhouette_grayscale_proof.png`):**
   - **Top Row:** Pure `#231F20` warm-charcoal silhouette masks extracted clean from gradient studio backdrops—verifying instant recognition of fox ears, horned-owl tufts, otter scarf sweep, and lion mane at `160x90` thumbnail compression.
   - **Bottom Row:** Luminance-weighted grayscale tonal check confirming crisp subject separation before color accents arrive.
3. **Stylized-3D Acting & 6-State Expression Matrix (`studio_bible/assets/expression_matrix_6states.png`):** Captures **Curiosity**, **Lived-In Empathy** (coffee mug honesty), **Startled Surprise** (tilted parquet floor), **Scholarly Precision** (open Harvard ledger), **Tailored Corporate Dominance**, and **Climax Exposure**.

---

## 6. Always / Never Rules

- **ALWAYS** render characters in unified 3D volumetric light and contact shadows conditioned on `char_ref_<id>.jpg`.
- **ALWAYS** frame upper-left callout pills (`0.04w, 0.045h`) and lower-18% subtitle safe bands completely clear of expressive faces and whiskers.
- **ALWAYS** use `#231F20` charcoal-espresso for all card frames, typography drop shadows, and infographic strokes; **NEVER `#000000`**.
- **NEVER** paste flat 2D stick/circle PyCairo cutouts onto 3D painted environments or mirror asymmetric ear-notches/monocles horizontally.
