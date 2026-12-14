# Tab 4: Pixar-Style Color Script & Emotional Lighting Map

Visual storytelling inside **The Clockwork Archive & Decision Engine** follows a strict **60 / 30 / 10 Color Discipline** (`60%` dominant atmospheric ground, `30%` secondary architectural planes, `10%` crisp narrative accent) mapped across an **18-Frame Pixar-Style Color Script** (`color_script.schema.json` + `thumbnail_compositor.py:render_color_script_strip`).

---

## 1. Unified Stylized-3D Atmospheric & Composite Standards

Implemented directly in `studio_engine/production/compositor_25d.py` and `visual_modes_renderer.py`:

- **Mode 1 Full Natural Luminance (`1.0x`):** Reference-conditioned Stylized-3D character scenes render at full natural brightness with `0.035x` ambient grading, gentle `24 FPS` camera parallax glide (`1.14x` overscan), `8-frame` cross-dissolves across multi-pose switches, and drifting golden optical dust motes.
- **Modes 2–6 50mm Rack-Focus Continuity (`0.78x` + Depth-of-Field Bokeh):** Diagrams, maps, evidence boards, kinetic bars, and title cards render over `16px`-defocused 50mm bokeh versions (`plate_3d_*.jpg`) of the exact 3D hall, mahogany study, dark vault, and dawn terrace—preserving zero visual jar between scenes.
- **Cold-Press Paper Grain & Subtitle-Safe Vignette:** Every frame blends deterministic cold-press texture (`normal(0, 3.6)`) with a subtle cinema radial vignette (`0.75` alpha on Mode 1) gently protecting the bottom `18%` caption corridor.

---

## 2. Master 18-Frame Emotional Color Script Template

| Frame Range | Narrative Phase & Timestamp | Emotional Intent | Dominant (`60%`) | Secondary (`30%`) | Accent (`10%`) | Color Temp (`K`) | Sat Scale |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **F01–F03** | **Act 0 Hook & Signpost** (`0:00–0:45`) | Clinical intrigue, golden portal vs iron padlock | `#0E1726` | `#1D3557` | `#38BDF8` | `6200K–6800K` | `0.95–1.05` |
| **F04–F06** | **Act 1 Personal Stakes** (`0:45–2:55`) | Lived-in coffee warmth, mahogany human trust | `#1E1B18` | `#4A3728` | `#F59E0B` | `3200K–3800K` | `1.00–1.10` |
| **F07–F09** | **Twist 1 & Act 2 Escalation** (`2:55–4:45`) | Disillusionment, iron steel vault, Lord Aurelius friction | `#141821` | `#232A36` | `#F97316` | `4600K–5200K` | `0.55–0.75` |
| **F10–F12** | **Deep Archive & Twist 2** (`4:45–6:15`) | Institutional friction, cognitive bandwidth exhaustion | `#12141B` | `#27272A` | `#DC2626` | `4400K–4900K` | `0.45–0.68` |
| **F13–F15** | **Systemic Confrontation** (`6:15–7:30`) | Chiaroscuro indigo vs ivory suit & golden gear clash | `#11132A` | `#2A2442` | `#FBBF24` | `3600K–5600K` | `1.10–1.25` |
| **F16–F18** | **Act 3 Grand Payoff & Bridge** (`7:30–9:30+`) | Warm dawn sky clarity, quiet Fox invitation, Ep 2 bridge | `#162436` | `#334155` | `#14B8A6` / `#F59E0B` | `5200K–5800K` | `1.05–1.15` |

### Frame-by-Frame Emotional Progression Rules
1. **Frames `1–3` (Hook Polarity):** Blazing sunlit `1-CLICK` doorway against chained iron vault (`sc01_pose_a/b/c.jpg`) hooks eyes within `0.5s`.
2. **Frames `4–6` (Warmth Before Trap):** As Pip pulls the lever in Aldous's banker-lamp study (`sc03_pose_a/b.jpg`) and Reynard cradles a steaming coffee mug (`sc03_pose_c.jpg`), `3200K` mahogany warmth evokes *"I've been there"* empathy before the floor tilts.
3. **Frames `7–12` (Desaturation + Crimson Monocle Tension):** Cool steel vault blues frame **Lord Aurelius** (`sc08_pose_a/b.jpg`) with crimson lantern light and his `#DC2626` monocle. Pre-twist total silence drops (`1.5s`) lock viewer attention at ~3:00 (`SC06`) and ~6:00 (`SC12`).
4. **Frames `13–15` (Chiaroscuro Climax):** Reynard stands inside warm amber key light confronting ivory-suited Lord Aurelius across the brass gear table (`sc13_pose_a/b.jpg`).
5. **Frames `16–18` (Dawn Horizon & Gentle Invite):** Golden morning sun sweeps the observatory terrace behind the unbolted brass door (`sc16_pose_a/b/c.jpg`) for the Grand Payoff, gentle subscribe moment (`B42`), and Episode 2 seating-price cliffhanger (`SC17`).

---

## 3. Lighting Rules Across All 6 Studio Visual Modes

| Visual Mode | Background Plate Treatment | Lighting & Accent Behavior | Typography / UI Contrast Rule |
| :--- | :--- | :--- | :--- |
| **`character_performance`** | Multi-pose 3D stills at `1.0x` natural light (`0.035x` ambient tint) | Volumetric amber dust motes + `8-frame` cross-dissolve between beats | Minimal top-left glass pill (`0.04w, 0.045h`); zero face occlusion |
| **`isometric_3d_diagram`** | `50mm` rack-focus bokeh plate (`0.78x`) + `0.86` slate panel | Animated `12-FPS` data packets + bottom-right 3D Portrait Medallion (`_draw_3d_host_medallion`) | `#231F20` outline; circular brass/accent RMS speaking ring around 3D portrait |
| **`animated_map_trajectory`** | `50mm` rack-focus bokeh plate + `0.84` cartographic slate | Expanding concentric pulse rings (`14–38 px`) + parabolic telemetry arcs | Coordinate tags inside `#172133` pills with high-contrast metric values |
| **`evidence_board_dossier`** | `50mm` rack-focus bokeh plate + `0.88` walnut dossier frame | Warm paper evidence slips (`#F2EBE0`) linked by crimson thread & pushpins | Claim ID in crimson (`CLM-XX`), stat in deep teal (`#145973`), `#231F20` frame |
| **`kinetic_typography_data`** | `50mm` rack-focus bokeh plate + `0.84` deep slate panel | Animated bar reveal transitioning from `#38BDF8` baseline to `accent_hex` | Right-aligned bold metrics strictly clear of bottom `18%` caption area |
| **`atmospheric_title_card`** | `50mm` rack-focus bokeh plate (`plate_3d_*.jpg`) | Stepped `0.9s` accent rule wipe framing bold chapter typography | High-contrast `#F8FAFC` titles safely centered at `38%–62%` height |
