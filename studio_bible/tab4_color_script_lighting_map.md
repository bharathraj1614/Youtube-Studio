# Tab 4: Pixar-Style Color Script & Emotional Lighting Map

Visual storytelling inside **The Clockwork Archive & Decision Engine** follows a strict **60 / 30 / 10 Color Discipline** (`60%` dominant atmospheric ground, `30%` secondary architectural planes, `10%` crisp narrative accent) mapped across an **18-Frame Pixar-Style Color Script** (`color_script.schema.json` + `thumbnail_compositor.py:render_color_script_strip`).

---

## 1. Tactile 2.5D Atmospheric & Composite Standards

Implemented directly in `studio_engine/production/compositor_25d.py` and `visual_modes_renderer.py`:

- **Overscanned Multi-Plane Depth (`1.14x`):** Background editorial plates are scaled to `114%` of target dimensions and dimmed to `0.72` brightness behind foreground `#231F20`-outlined vector rigs and diagrams—creating living-room TV clarity without competing visual noise.
- **Cold-Press Paper Grain & Vignette:** Every frame blends deterministic cold-press texture (`normal(0, 4.2)`) with a gentle cinema vignette (`0.58–1.0` radial falloff) plus a `16%` scene-keyed color-script ambient tint.
- **Subtitle-Safe Negative Space (`Bottom 18–22%`):** A dedicated bottom-edge vignette multiplier (`0.75x` falloff from `78%` to `100%` frame height) ensures crisp contrast behind `DejaVu Sans` living-room captions (`#F8FAFC` text with `#231F20` outline and `#0E1726` backing).

---

## 2. Master 18-Frame Emotional Color Script Template

| Frame Range | Narrative Phase & Timestamp | Emotional Intent | Dominant (`60%`) | Secondary (`30%`) | Accent (`10%`) | Color Temp (`K`) | Sat Scale |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **F01–F03** | **Act 0 Hook & Signpost** (`0:00–0:45`) | Clinical intrigue, *in media res* threshold shock, thumbnail proof | `#0E1726` | `#1D3557` | `#38BDF8` | `6200K–6800K` | `0.95–1.05` |
| **F04–F06** | **Act 1 Personal Stakes** (`0:45–2:55`) | Relatable warmth, human vulnerability, everyday trust | `#1E1B18` | `#4A3728` | `#F59E0B` | `3200K–3800K` | `1.00–1.10` |
| **F07–F09** | **Twist 1 & Act 2 Escalation** (`2:55–4:45`) | Disillusionment, mechanical trap reveal, isolated hazard pulse | `#141821` | `#232A36` | `#F97316` | `4600K–5200K` | `0.55–0.75` |
| **F10–F12** | **Deep Archive & Twist 2** (`4:45–6:15`) | Institutional friction, red-tape claustrophobia, crisis warning | `#12141B` | `#27272A` | `#DC2626` | `4400K–4900K` | `0.45–0.68` |
| **F13–F15** | **Systemic Confrontation** (`6:15–7:30`) | High-contrast indigo vs. molten gold chiaroscuro showdown | `#11132A` | `#2A2442` | `#FBBF24` | `3600K–5600K` | `1.10–1.25` |
| **F16–F18** | **Act 3 Grand Payoff & Bridge** (`7:30–8:45+`) | Expanded dawn clarity, mental x-ray empowerment, Ep 2 curiosity spark | `#162436` | `#334155` | `#14B8A6` / `#F59E0B` | `5200K–5800K` | `1.05–1.15` |

### Frame-by-Frame Emotional Progression Rules
1. **Frames `1–3` (Hook Polarity):** Cool blueprint indigo (`#0E1726` / `#1D3557`) makes amber/cyan interactive portals (`1-CLICK` vs `EXIT`) pop instantly at `160x90` mobile scale while establishing analytical authority.
2. **Frames `4–6` (Warmth Before Trap):** As Mira or ordinary citizens explain why they trusted the system, tungsten warmth (`3200K–3800K`, `#4A3728` mahogany & `#F59E0B` amber) grounds human empathy before the floor tilts.
3. **Frames `7–12` (Desaturation + Single Hazard Accent at `3:00` & `6:00` Twists):** Saturation drops (`0.45–0.75`) into austere charcoal-slate grounds (`#141821`, `#12141B`) so a single warning vector (`#F97316` coral or `#DC2626` crimson) commands 100% of viewer eye-tracking during Twist 1 and Twist 2. Paired directly with `1.0–2.0s` total pre-twist silence.
4. **Frames `13–15` (Chiaroscuro Climax):** Deep nocturnal indigo (`#11132A`) collides with molten gold data highlights (`#FBBF24`) as Archon's optimization thesis faces primary-source refutation.
5. **Frames `16–18` (Dawn Resolution & Bridge):** Luminance opens cleanly into crisp teal-slate & parchment contrast (`#14B8A6` clarity + `#F59E0B` action rule), delivering emotional relief without cheesy triumphalism, then shifting smoothly into Episode 2's curiosity prompt.

---

## 3. Lighting Rules Across All 6 Studio Visual Modes

| Visual Mode | Background Plate Treatment | Lighting & Accent Behavior | Typography / UI Contrast Rule |
| :--- | :--- | :--- | :--- |
| **`character_performance`** | `1.14x` parallax hall at `0.72` brightness | Upper-right volumetric shaft (`accent_hex` at `0.08` alpha) + single cel-shadow plane | Top-left diegetic callout pill (`#0F172A` fill + `accent_hex` stroke); zero overlap with bottom `18%` |
| **`isometric_3d_diagram`** | Dark translucent drafting overlay (`0.86` alpha) | Animated `12-FPS` glowing data packets + dashed feedback loop in `#F27338` | Crisp `#94A3B8` node outlines; final outcome node locked in active `accent_hex` |
| **`animated_map_trajectory`** | Cartographic slate (`0.84` alpha) + subtle cyan grid | Expanding concentric pulse rings (`14–38 px`) + illuminated parabolic trajectory arcs | Coordinate data tags pinned in `#172133` pills with high-contrast metric callouts |
| **`evidence_board_dossier`** | Deep cork/walnut board (`0.88` alpha) | Warm archival paper cards (`#F2EBE0`) pinned by crimson pushpins & red-ink causal string | Claim ID in crimson (`CLM-XX`), stat in deep teal (`#145973`), `#231F20` outline |
| **`kinetic_typography_data`** | Deep slate framing (`0.84` alpha) | Animated stepped bar growth (`t_twos / 2.2`) shifting from `#38BDF8` baseline to `accent_hex` crisis bar | Oversized tabular metric numerals right-aligned clear of bottom `18%` captions |
| **`atmospheric_title_card`** | Full atmospheric color-script plate | Animated horizontal rule wipe (`0.9s` stepped) in `accent_hex` framing chapter card | Stark high-contrast `#F8FAFC` headline centered safely in upper-middle third (`38%–62%`) |
