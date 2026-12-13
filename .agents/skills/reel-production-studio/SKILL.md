---
name: reel-production-studio
description: Complete 9:16 animated educational reel studio skill — adapts dynamically to any visual theme/format (Mental Math, Narrative Scenario, Interactive UI, Geometric Proof, Draw-to-Life, Comparison) with 4-Gate workflow, Gemini 3.8 Flash TTS voices, 33 SFX clips, live word-by-word yellow-box subtitles, Theme 3 titles, and zero-OOM MP4 rendering.
---

# 🎬 Reel Production Studio (9:16 Animated Reels)

This skill connects the **4-Gate reel workflow**, **9:16 visual generating rules**, **Gemini 3.8 Flash TTS voice synthesis**, **33 studio SFX clips**, **live word-by-word yellow-box subtitles**, and a **zero-OOM Playwright→FFmpeg MP4 renderer** — and **adapts to any reel format or visual theme** requested at Gate 1.

---

## 1. Read These Visual & Production Rules Inside `docs/` First
- `docs/reel-production-workflow.md` — Mandatory 4-Gate workflow (Script → Hook → Full Reel → Render)
- `docs/KEEP_IN_MIND.md` — **Visual Generating Rules** (Sections 1–4): 9:16 safe zones (`y=220–440` top, `y=460–1340` hero, `y=1400–1680` subtitles), 60-30-10 color rule, zero-collision rule, perspective/anatomy standards, dynamic camera angles, and QC checklist
- `docs/subtitle-and-top-title-styles.md` — Live word-by-word yellow-box (`#FFD026`) subtitles + Theme 3 Editorial Rule top title

---

## 2. Formal Reel Formats & Adaptive Style Themes
At **Gate 1**, identify the **Reel Format** and **Visual Theme** from the user's request (or propose the best fit), then build a fresh 9:16 HTML/SVG canvas tailored to it while keeping the 60-30-10 color rule and safe zones locked:

| Format | Visual Approach |
| :--- | :--- |
| **Mental Math / Rapid Calculation Explainer** | Open persistent workspace (chalkboard, notebook, grid), progressive step-by-step derivations, calm/steady camera |
| **Character-Driven Narrative Explainer** | Multi-angle grounded scenery, expressive character acting, story-to-concept pacing |
| **Interactive UI / Product Walkthrough** *(or **Hybrid UI + Narrative**)* | Clean desktop/mobile UI mockups blended with character reaction beats (never 5 flat UI cards in a row) |
| **Visual Concept & Geometric Derivation** | Blueprint/diagram-led visual proofs, smooth cross-section continuity |
| **Draw-to-Life Sketchbook Explainer** | Hand-drawn progressive ink/crayon strokes, warm paper grain, stop-motion line-boil |
| **Side-by-Side Comparison / Myth-Buster** | Split/stacked contrast layout, muted outlined wrong option vs. filled hero correct card |

**Adaptive Style Themes:** Build any theme requested — *Graph-Paper Notebook*, *Midnight Spotlight*, *Kinetic Aurora Grid*, *Crayon Sketchbook*, *Chalkboard Classroom*, *Painterly Studio Room*, *Cozy Lab Blueprint*, *Glassmorphism Glow*, or any custom palette.

---

## 3. UI Polish Companion Skill (`.agents/skills/unslop/`)
When creating in-video UI screens, phone mockups, dashboards, charts, or stat cards, apply `.agents/skills/unslop/SKILL.md` so UI elements stay crisp and free of generic AI-slop (muddy purple gradients, neon glows, emoji clutter). *(Do NOT apply `unslop` to hand-drawn/painterly scenery or rigged characters.)*

## 4. Production Pipeline
1. **Starter Template (`templates/starter-reel/index.html`):** Copy this working 9:16 template (`Theme 3` header, live yellow-box word-by-word subtitles, `SFX_PLAN`, `window.setTime(t)`) to `reels/<slug>/index.html`.
2. **Voiceover (`tools/gen_voice_gemini.py` + `tools/gemini_keys.py`):** Synthesize natural 2–5 sentence paragraphs using `gemini-3.8-flash-tts` (`Aoede`, `Orus`, `Leda`, `Despina`, or `bn-in-podcaster-1`), mastered to `-14 LUFS`. *(See also the standalone voice repo: https://github.com/nobitaaa565/gemini-realistic-bangla-voice-kit for all 32 voice auditions.)*
3. **10ms Acoustic Subtitles & Sync (`tools/sync_captions.py`):** Run `python tools/sync_captions.py --spec reels/<slug>/sync_spec.json` to trim dead air, stitch `vo_full.mp3`, detect 10ms RMS speech islands, and export `exact_word_captions.json`.
4. **SFX (`media/library/sfx/`):** Use short, crisp normalized clips (`ui-click-soft.mp3`, `pop-reveal.mp3`, `whoosh-soft.mp3`, `chime-reward.mp3`) — never harsh oscillator beeps.
5. **MP4 Export (`tools/render_reel.py`):** **NEVER auto-render MP4!** Only run `render_reel.py --reel-dir reels/<slug>` when the user explicitly says `"render"`.
6. **Optional Knowledge Graph (`graphify`):** If the target project uses `graphify-out/`, run `graphify update .` after code changes.
