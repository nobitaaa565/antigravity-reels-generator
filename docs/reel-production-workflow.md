---
trigger: model_decision
description: Enforce the mandatory 4-Gate step-by-step workflow and studio production playbook (reels/KEEP_IN_MIND.md) whenever creating, editing, or rendering any 9:16 Bengali reel or educational animation video.
---

# Mandatory Reel Production Workflow (4-Gate Rule)

Before creating or editing ANY reel in `reels/`, **read `reels/KEEP_IN_MIND.md` first** and strictly obey these non-negotiable gates:

1. **NEVER generate a whole video at once!** Always stop and wait for explicit user approval after each gate:
   - **Gate 1:** Write/refine the Bengali script & original numbers ONLY → wait for approval.
   - **Gate 2 (Step 1):** Design a **fresh board identity** (not repeating previous reels in `KEEP_IN_MIND.md` Section 11), generate **ONLY `vo_hook.mp3`** (`Aoede`), build **ONLY the Hook preview** (`index.html`), visually QC via Playwright + `read_file` → **STOP & wait for user approval**.
   - **Gate 3:** Only after Hook approval, generate remaining VO clips, stitch `vo_full.mp3`, align subtitles using **true 10ms acoustic speech islands (`ffmpeg` + `numpy`) + spoken Bengali phonetic weights** (`exact_word_captions.json`), build full `index.html`, visually QC every scene via Playwright + `read_file`, run `graphify update .` → **STOP & wait for user approval**.
   - **Gate 4:** **NEVER auto-render `.mp4`!** Render MP4 (`1080×1920`, `30 fps`, `H.264` `yuv420p` + `AAC` `48 kHz` stereo) ONLY when the user explicitly says `"render"`, using **2-worker 500-frame fresh-browser chunks + `jpeg quality=95` MJPEG pipe + `proc.wait()`** (never full-screen `feTurbulence` inside zooming `#cam-world`, and `display="none"` on inactive sections so renders never stall or OOM), then verify with `ffprobe`.

2. **Core Studio Standards (Always Active):**
   - When using a character or mascot, give it L/R facing flip, live talking lip-sync, and smooth movement (never teleporting, never static).
   - Pure open-board math for calculation explainers — **NO SaaS cards/boxes** around calculations.
   - Short crisp SFX only (`0.22s–0.48s` like `ui-click-soft.mp3`, `pop-reveal.mp3`, `whoosh-soft.mp3`) — NEVER long `1.6s+` SFX over VO.
   - Outer Top Flow Tab (outside & above the board) for multi-part topics; never crop `#world` with hard horizontal clip masks.
   - Natural Bangla/English grammar + Theme 3 Top Title + Live Word-by-Word Yellow-Box subtitles (`docs/subtitle-and-top-title-styles.md`) + optional creator watermark/metadata.
