# Billion-Dollar YouTube Animation Studio Framework

A hybrid multi-agent Antigravity skill framework, 7-Tab Studio Production Bible, deterministic quality-gate suite, and self-contained **Tactile 2.5D Editorial Cinema** production engine built from **Animated YouTube Studio Blueprint** (*The Billion-Dollar YouTube Animation Playbook*).

## Architecture

1. **Multi-Agent Skill & Studio Rules** (`.agents/skills/youtube-studio/` & `AGENTS.md`)
   - **7 Specialized Agent Roles**:
     1. `showrunner-packaging`: Runs the `100 → 10 → 1` Packaging-First Funnel, TAM & CCN filter, Legitbait title ladder, 3 thumbnail concepts (`<=3` focal elements), and 100-Point Greenlight Scorecard (`>=80/100`).
     2. `epistemic-policy-auditor`: Compiles primary-source Claim-Graphs, eliminates LLM knowledge drift, and enforces YouTube July 2026 Inauthentic Content, May 2026 AI Disclosure, EU AI Act Art. 50, NO FAKES Act, and U.S. Copyright Office Jan 2025 Part 2 compliance.
     3. `show-bible-architect`: Maintains the version-locked **7-Tab New Studio Notebook** (`studio_bible/`), 4 Cast Decision Engines, Disney/Pixar shape grammar, `#231F20` contours, 4-Layer Consistency locks, 7-Axis Stress Test, Legal IP Vault, and 10-Video Syllabus.
     4. `retention-scriptwriter`: Crafts Two-Column A/V Scripts (`140–155 WPM` explainer / `130–145 WPM` doc cadence, `0–30s` *in media res* hooks + `5s` signpost, nested `90–180s` STP loops, `3:00` & `6:00` twists, `IPRE` filter, `<=90s` 6-mode visual switching, zero-friction End-Screen bridge).
     5. `visual-color-director`: Designs 18-frame Pixar Color Scripts, 2.5D multi-plane sets, TED-Ed pedagogical motion across all 6 visual modes, and A/B/C Test & Compare thumbnails.
     6. `cinema-av-producer`: Generates neural VO (`edge-tts` / `piper-tts` / optional ElevenLabs/Gemini hooks), 4 ownable modular music stems, `-25 LUFS` room tone, stereo Foley, J/L-cuts, `1–2s` pre-twist silence, `-14.0 LUFS` mastering, 24 FPS camera parallax + 12 FPS ("on twos") character rigs, 16:9 & 9:16 MP4s, and English + 8 Tier-1 international language subtitles (`es`, `pt`, `de`, `fr`, `ja`, `ko`, `hi`, `ar`).
     7. `redteam-qa-critic`: Executes adversarial frame/audio/sync audits and post-upload 48h/14d YouTube Studio diagnostics.

2. **Deterministic Gate Validators (`studio_engine/validators/`)**
   - `scorecard_validator.py`: Enforces `>=80/100`, 0 kill flags, `>=10` titles, `>=3` thumbnail concepts.
   - `studio_bible_validator.py`: Enforces Tabs 1–7, 4 cast Decision Engines, `#000000` outer-contour ban, 7-Axis Stress Test, Plushie Gate, and 4-layer version locks.
   - `claim_graph_validator.py`: Verifies 100% claim-to-primary-source citation coverage and zero drift.
   - `script_retention_validator.py`: Audits runtime (`480–600s`), WPM (`130–160`), hook/signpost, STP loops, twists, IPRE tags, and `<=90s` 6-mode switching.
   - `package_qa_validator.py`: Audits MP4 streams (`ffprobe`), `-14.0 LUFS` (`ffmpeg ebur128`), non-static frame motion, thumbnails, and all 9 language `.srt`/`.vtt` tracks.

3. **Tactile 2.5D Editorial Cinema Production Engine (`studio_engine/production/`)**
   - Multi-plane 24 FPS camera parallax + 12 FPS stepped PyCairo character rigs + cold-press paper grain + Pixar Color Script LUT grading + two-pass `-14.0 LUFS` audio mastering.

## Quick Verification

```bash
pytest tests/ -v
```
