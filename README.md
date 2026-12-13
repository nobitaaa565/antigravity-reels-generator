# 🎬 Antigravity Reels Generator (9:16 Animated Reels Studio)

A complete, **plug-and-play** AI studio kit for creating **9:16 animated educational reels** in HTML/SVG — combining a **4-Gate production workflow**, **Gemini 3.8 Flash TTS voices (`-14 LUFS`)**, **10ms acoustic word-timed subtitles**, **33 studio SFX clips**, **anti-slop UI polish**, and a **zero-OOM Playwright → FFmpeg MP4 renderer**.

Built for **Antigravity** and compatible AI coding agents — works out of the box from **Script → Hook → Full Reel → Final `1080×1920` MP4**.

---

## ✨ What's Inside

- 🤖 **Auto-Discovered AI Skills (`.agents/skills/`):**
  - `reel-production-studio` — 4-Gate workflow, visual composition rules, adaptive themes, 10ms subtitle sync, and MP4 export
  - `unslop` — anti-slop UI polish for in-video phone mockups, dashboards, and cards
- 📐 **Visual & Production Rules (`docs/`):**
  - `docs/reel-production-workflow.md` — 4-Gate step-by-step workflow (never wastes tokens generating a whole broken video at once)
  - `docs/KEEP_IN_MIND.md` — 9:16 safe-zone lanes, **60-30-10 color rule**, zero-collision rule, perspective & camera variety, and visual QC checklist
  - `docs/subtitle-and-top-title-styles.md` — **Live word-by-word yellow-box (`#FFD026`) subtitles** + **Theme 3 Editorial Rule** top title
- 🎨 **Adaptive Formats & Canvas Styles** *(your AI generates a fresh board per reel)*:
  - **Formats:** Mental Math / Rapid Calculation Explainer · Character-Driven Narrative Explainer · Interactive UI / Product Walkthrough (and Hybrid UI + Narrative) · Visual Concept & Geometric Derivation · Draw-to-Life Sketchbook Explainer · Side-by-Side Comparison / Myth-Buster
  - **Canvas Styles:** *Graph-Paper Notebook* · *Midnight Spotlight* · *Kinetic Aurora Grid* · *Crayon Sketchbook* · *Chalkboard Classroom* · *Painterly Studio Room* · *Glassmorphism Glow* (or any custom theme)
- 🎙️ **Ultra-Realistic Voice Engine (`tools/gen_voice_gemini.py` + `tools/gemini_keys.py`):**
  - Powered by our standalone voice kit **[gemini-realistic-bangla-voice-kit](https://github.com/nobitaaa565/gemini-realistic-bangla-voice-kit)** (`gemini-3.8-flash-tts`, multi-account API failover, `-14 LUFS` mastering, auto child/deep DSP). *(Visit that repo to audition all 32 voices in `voices.html`!)*
- ⏱️ **10ms Acoustic Subtitle Syncer (`tools/sync_captions.py`):** Trims dead air, stitches `vo_full.mp3`, detects 10ms RMS speech islands via `ffmpeg + numpy`, and outputs `exact_word_captions.json`
- 🧩 **Starter 9:16 Template (`templates/starter-reel/index.html`):** Ready-to-run HTML/SVG reel with Theme 3 header, live yellow-box word-by-word subtitles, `SFX_PLAN`, and `window.setTime(t)`
- 🔊 **33 Normalized Studio SFX Clips (`media/library/sfx/`):** Crisp whooshes, clicks, pops, chimes, and stamps (`-20 LUFS`)
- 🎞️ **Zero-OOM MP4 Renderer (`tools/render_reel.py`):** 2-worker 500-frame chunked Chromium → MJPEG → FFmpeg `1080×1920 @ 30fps` exporter

---

## 📦 1. Prerequisites

- **Python 3.9+**
- **FFmpeg & FFprobe** on your `PATH`:

| OS | Install Command |
| :--- | :--- |
| 🍎 **macOS** | `brew install ffmpeg` |
| 🐧 **Linux (Ubuntu / Debian)** | `sudo apt update && sudo apt install -y ffmpeg` |
| 🪟 **Windows** | `winget install Gyan.FFmpeg` *(or `choco install ffmpeg`, then restart terminal)* |

- **Google AI Studio API Key(s)** from [Google AI Studio](https://aistudio.google.com/)

> [!TIP]
> **Use multiple API keys from different Google accounts!**  
> `gemini-3.8-flash-tts` has a free-tier rate limit (~3 requests/min per key). Adding `GEMINI_API_KEY` + `GEMINI_API_KEY_1..3` from different Google accounts in `.env` lets `tools/gemini_keys.py` rotate automatically so long reels never stop midway.

---

## ⚡ 2. Quick Setup (Plug-and-Play)

### Option A — 🤖 Setup Using an AI Coding Agent *(Recommended)*

1. Clone this repository into your project:

   ```bash
   git clone https://github.com/nobitaaa565/antigravity-reels-generator.git
   ```

   *(Or copy `.agents/`, `tools/`, `docs/`, `media/`, `templates/`, `SKILL.md`, `requirements.txt`, and `.env.example` into your project root.)*

2. **Paste this prompt into your AI agent** *(Antigravity, Cursor, Claude Code, Codex, etc.)*:

   > *"Set up the `reel-production-studio` skill in this project: install `requirements.txt` (`python-dotenv`, `playwright`, `numpy`), install Playwright Chromium (`playwright install chromium`), verify `ffmpeg` and `ffprobe` (install `ffmpeg` for my OS if missing), copy `.env.example` to `.env` if needed, and run `--doctor` on `tools/gen_voice_gemini.py`, `tools/sync_captions.py`, and `tools/render_reel.py`."*

---

### Option B — 🛠️ Manual Setup

```bash
git clone https://github.com/nobitaaa565/antigravity-reels-generator.git
cd antigravity-reels-generator

pip install -r requirements.txt
playwright install chromium
cp .env.example .env   # Add your GEMINI_API_KEY(s)

python tools/gen_voice_gemini.py --doctor
python tools/sync_captions.py --doctor
python tools/render_reel.py --doctor
```

---

## 🚀 3. How the 4-Gate Workflow Works

1. **📝 Gate 1 — Script & Format:** Choose a format & visual theme, write the hook, story arc, and quiz CTA. *(Stop & wait for approval.)*
2. **🎣 Gate 2 — Hook Only:** Build the fresh board + `vo_hook.mp3` + Hook preview (`index.html`), and visually inspect it. *(Stop & wait for approval.)*
3. **🎬 Gate 3 — Full Reel & 10ms Sync:** Generate remaining VOs, run `python tools/sync_captions.py --spec ...` for exact 10ms word timings, add `media/library/sfx/` cues, and visually QC every scene.
4. **🎞️ Gate 4 — Final MP4 Render (Only When You Say `"render"`):**

   ```bash
   python tools/render_reel.py --reel-dir reels/my-reel
   ```

---

## 🔗 Related & Optional Companion Tools

- 🎙️ **Standalone Voice Generator & 32-Voice Player:** [nobitaaa565/gemini-realistic-bangla-voice-kit](https://github.com/nobitaaa565/gemini-realistic-bangla-voice-kit) — use this to audition all 32 voices in `voices.html` or generate standalone voiceovers/child/deep voices.
- 🧠 **Codebase Graph (Optional):** `graphify` — if your project uses a `graphify` knowledge graph, run `graphify update .` after editing HTML/JS scenes.
- 🔊 **Procedural SFX & Sync Judge (Optional):** [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) — optional procedural SFX synthesis & audio-to-video sync scoring.

---

## 📄 Credits, Copyright & License

- **Original Studio Scripts, Starter Template & Playbooks (`tools/*.py`, `templates/`, `docs/`, `SKILL.md`):** Copyright © 2026 ChintaBox, released under the [MIT License](LICENSE).
- **Voice Generator (`tools/gen_voice_gemini.py`, `tools/gemini_keys.py`):** Adapted from [nobitaaa565/gemini-realistic-bangla-voice-kit](https://github.com/nobitaaa565/gemini-realistic-bangla-voice-kit) (MIT License), powered by the **Google Gemini API (`gemini-3.8-flash-tts`)** via [Google AI Studio](https://aistudio.google.com/). Users supply their own API key(s) under Google's Gemini API Terms of Service.
- **`unslop` UI Design Skill (`.agents/skills/unslop/`):** Bundled intact for anti-slop polish on in-video UI screens, phone mockups, and cards; all copyright & credit belong to its respective original author.
- **SFX Clips (`media/library/sfx/`):** Generated via ElevenLabs Sound Effects (`eleven_text_to_sound_v2`; see `media/library/sfx/catalog.json` for individual clip attribution & license notes).
- **Rendering & Audio Stack:** Built on **Playwright** (Apache 2.0), **NumPy** (BSD), **`python-dotenv`** (BSD), and **FFmpeg** (LGPL/GPL).
