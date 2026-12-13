# Studio Reel & Animation Production Playbook — Keep In Mind

Act as a **professional video editor, content creator, and 2D animation director** on every project in this workspace. This universal playbook captures every creative, anatomical, compositional, audio, and QC standard required to hit studio quality on the first pass.

---

## 0. MANDATORY 4-GATE STEP-BY-STEP WORKFLOW (NEVER SKIP GATES OR GENERATE A WHOLE VIDEO AT ONCE!)
**CRITICAL RULE FOR EVERY CHAT:** Never generate the entire video, all voiceovers, and all scenes in one shot! Always move **one gate at a time**, pausing for the user's explicit approval at each gate:

- **GATE 1 — Script, Original Numbers & Plan ONLY → STOP & WAIT:**
  - Analyze the topic/reference, write the engaging natural **Dhaka Bangla** script (strong curiosity hook, twist/trap escalation, ending viewer quiz + Like/Save/Follow **ChintaBox** CTA).
  - If inspired by any reference transcript, always use **100% original fresh numbers** and natural Bengali math grammar (e.g., **`৪০০ এর ৭%`**, NEVER `৭% এর ৪০০`).
  - **Do NOT generate audio or HTML at Gate 1** unless the user explicitly asks to jump straight to Step 1. Wait for user approval.
- **GATE 2 — Step 1: Fresh Board Design + Hook VO + Hook Preview ONLY → STOP & WAIT:**
  - Pick a **brand-new board design & opening scene** distinct from previous reels (see Board Registry in Section 11).
  - Generate **ONLY `vo_hook.mp3`** (`Aoede`, `gemini-3.8-flash-tts`), extract exact 10ms acoustic speech islands (`ffmpeg` + `numpy`), and build **ONLY the Hook preview** (`reels/<slug>/index.html`).
  - Capture Playwright QC screenshots of the Hook and visually inspect them with `read_file` to verify zero overlap before sharing.
  - **STOP and wait for user approval** ("go ahead" / "do the rest") before generating Scenes 2–N.
- **GATE 3 — Full Reel Build + 10ms Acoustic Subtitle Sync + Visual QC → STOP & WAIT:**
  - Generate remaining scene clips (`vo_s2..vo_sN`), trim excess dead-air gaps (`>0.24s`), stitch `vo_full.mp3`, and extract **true 10ms acoustic speech islands** (`speech_islands.json`).
  - Build `exact_word_captions.json` with **exact per-word `t0` timestamps** using spoken Bengali phonetic syllable weights (NEVER guess timestamps by hand or trust rough LLM estimates!).
  - Build the full `index.html`, capture & visually inspect Playwright QC screenshots across every scene (verifying zero overlap, zero JS errors), run `graphify update .`, and **STOP for user review**.
- **GATE 4 — Final MP4 Render (ONLY ON EXPLICIT `"render"` COMMAND):**
  - **NEVER auto-render `.mp4`** on edits or builds! Only when the user explicitly says `"render"`, run Playwright → FFmpeg (`1080×1920`, `30 fps`, `H.264` `yuv420p` + `AAC` `48 kHz` stereo, mixed VO + SFX with `alimiter`, ChintaBox metadata) and verify via `ffprobe`.
  - **Fast, Zero-OOM Render Standard (Prevents Slow/Stuck/Exit-137 Renders):**
    1. **500-Frame Fresh-Browser Chunks (`WORKERS = 2`):** Split frames into 500-frame chunks rendered by 2 parallel Chromium workers (fresh browser per chunk) so Skia filter memory never balloons into exit 137 OOM, then concat + mux audio.
    2. **MJPEG Pipe (`jpeg`, `quality=95`) + `-vf format=yuv420p`:** Pipe `page.screenshot(type="jpeg", quality=95)` into `-f image2pipe -vcodec mjpeg` (3–5× faster than PNG zlib compression of textured backgrounds, visually identical in `H.264`). Always use `proc.stdin.close(); proc.wait()` (never `proc.communicate()` after closing `stdin`).
    3. **SVG Filter Performance Rule:** Keep static textures (`paperGrain` `feTurbulence`) **outside** zooming `#cam-world` (or as a small cached `<pattern>`), set `display="none"` on inactive sections, and never update `crayonBoil` filters on hidden sections.

*(If starting a brand-new character/theme outside the standard ChintaBox Math/Geometry series, also confirm Character, 60-30-10 Palette, and Title/Subtitle style at Gate 1.)*

---

## 1. Own the Creative Direction (Anti-Slop Rule)
- **Absorb the core idea, then direct it yourself.** Never mechanically copy a rigid script (from Claude or anywhere else). Extract the story arc and teaching goal, then direct the staging, camera angles, examples, pacing, and polish like a real creative director.
- **Character-first art direction:** Anchor every environment, prop, lighting cue, and UI element to a consistent painterly or illustrated studio world.
- **Hook-first approval** when establishing a new visual style.
- **Modular previews with section tabs** for multi-part reels.
- **Never auto-render MP4 on every edit.** Update HTML preview + audio first; only encode the `.mp4` when explicitly requested.

---

## 2. 9:16 Safe-Zone Architecture & Zero-Collision Rule
Design every `1080×1920` frame using strict vertical lanes so UI and artwork **never** collide:
- **Top Headline / Flowchart Lane (`y = 220 – 440`):** Keep character heads, hair buns, and hero phones cleanly **below `y = 460`**.
- **Hero Stage (`y = 460 – 1340`):** Main character action, environments, cards, and diagrams.
- **Bottom Subtitle Lane (`y = 1400 – 1680`):** Keep portraits, notebooks, camera shutter buttons, and lower diagram boxes cleanly **above `y = 1360`**.

**Hard Collision Rules:**
- **Zero UI-on-Character overlap:** Never let timers, badges, flowchart chips, or CTA cards overlap a character's head, glasses, hair bun, or hero prop.
- **Zero Badge-on-Prop overlap:** Never place counter pills across apparatus tubes or labels over key visual details.
- **Balanced Flowchart Framing:** Mathematically center every 3-step flowchart and 2×2 grid around `x = 540` with equal left/right margins. When Step 1 appears first, ensure it doesn't awkwardly collide with window frames or phones.

---

## 3. Pro Animation Rig & Anatomy Standards
- **Zero Disconnected Limbs or Floating Hands:** Whenever a character holds a phone, cup, or prop, **forearms, wrists, and sleeve cuffs MUST visibly connect** from the shoulders to the hands. Never float disembodied fingers in front of empty hanging sleeves.
- **Zero Primitive Geometric Hands:** Never draw a hand/thumb as a bare circle + floating rectangle. Always illustrate a stylized palm, thumb contour, wrapped fingers, and wrist/cuff matching our studio character cast.
- **Zero Severed Floating Torsos:** Never end a character's waist/chest in a hard straight horizontal line floating in mid-air. Always anchor them naturally behind a desk, bus seat back, table edge, or tucked **underneath** a blanket (never floating on top of it).
- **Zero Stiff Robot-Stick Arms:** Overhead or POV arms must have natural shoulder taper, elbow bend, wrist contour, and believable grip.
- **Grounded Contact & Gravity:** Feet, paws, and props must stay planted on surfaces — never let legs float off the ground or clip into floor bars during tilt animations.
- **Clean Eyes & Real Prop Orientation:**
  - Never place blue glare rectangles over character eyes.
  - Phone screen faces the character — front-camera shots must show the **back of the phone**, not the screen facing the viewer.
  - Obey 180° room continuity (character faces the TV/desk/person logically) and distance-locked 4-phase walk cycles.

---

## 4. Scenery, Color (60-30-10 Rule) & Environmental Depth
- **Enforce the 60-30-10 (3-Color) Rule:** Lock every scene to 3 harmonious core colors (plus their tints/shades) so frames stay calm and scannable on mobile:
  - **60% Dominant (Backdrop & Atmosphere):** Sets the mood without competing with the subject.
  - **30% Secondary (Characters, Furniture & Cards):** Separates foreground subjects and UI containers from the backdrop.
  - **10% Accent (Focal Point & Motion Cues):** Reserved strictly for active callouts — headline keyword pill, active flowchart tile, and the 1 highlighted subtitle word.
- **No Empty Gradient Voids:** Every scene — including montage cuts, card reveals, and pull-to-refresh close-ups — must sit inside a grounded, atmospheric environment with depth, lighting, and context.
- **True Foreshortened Perspective on Flat Props:** Open notebooks, resting phones, plates, and papers on a desk must lie in **foreshortened desk perspective** — never paste a flat vertical 2D rectangle sticker across a character's chest or let hoodie strings run into a notebook.
- **Sell Every Location in 0.5 Seconds with Real Details:**
  - *Bus:* Overhead grab rail **with hanging straps**, window glass sheen, seat frame & aisle depth, layered moving skyline.
  - *Classroom:* Chalkboard with ledge/eraser & real notes, adjacent desks/window/fan, notebook & pen on desk.
  - *Dinner Table:* Warm pendant glow, plates/water glass/dishes in wooden table perspective.
  - *Study Room:* Visible curtain rod with draped fabric, cleanly framed ceiling fan (never cropped weirdly behind headlines), and subtle wood grain / bevel / desk mat so the lower 35% of the frame is never a blank brown rectangle.
  - *Lab / Diagrams:* Subtle wood/brass apparatus depth and grounded lab bench rather than stark flat wireframes.
- **Dynamic Camera Variety:** Vary angles like a real animated film (wide, tracking, overhead/upper angle showing full body + hands + room, close-up) rather than staying on one flat angle.
- **Theme-Matched Transitions:** Pull every abstract shape, iris, wipe, or flash transition color from the **video's own theme palette** (never unrelated off-theme colors).

---

## 5. Audio-First Timing, Sync & Core Theory Depth
- **Ignore hardcoded durations in pasted scripts.** Our voiceover speaks faster than generic script estimates, so locking to script timestamps creates dead silence at every scene end.
- **Audio-First Pipeline:**
  1. Generate natural storytelling voiceover first (not too fast, not too slow).
  2. Trim leading/trailing silence from every clip.
  3. Pack scenes tightly with natural storytelling breaths (`~0.35–0.45s`) — **zero dead air**.
  4. Lock captions, card highlights, and animations directly to real `<audio>` playback time.
- **Protect & Expand the Core Theory Section:** Never compress the video's main teaching framework to fit a short script slot. Record each card/concept as its own individually timed clip, explicitly name every term, and pair it with an immediately relatable before/after visual example.
- **VO ↔ Visual Continuity Lock:** Every location pill, scene prop, and caption must match the **exact spoken line** at that timestamp (never show a bed while the narrator says dinner table).

---

## 6. Subtitles, Flowcharts & Studio SFX
- **Responsive Flowcharts:** Auto-measure text width (`getComputedTextLength`), center mathematically at `x = 540`, animate connector arrows, and highlight the active step on cue.
- **2-Style Subtitle System** (reference: `docs/subtitle-and-top-title-styles.md` and `templates/starter-reel/index.html`):
  - *Style 1 (Top Headlines):* Center-aligned gold pill + dark bold keyword flowing inline with crisp pure-white bold text + soft drop shadow.
  - *Style 2A (Numbered step/quadrant scenes):* Pure white text with subtle thin dark outline (`3.5px`, `paint-order: stroke fill`), tucked ghost numeral fading `0.98 → 0.85 → 0.12 → 0` across `0% → 39% → 63% → 77%`, positioned cleanly below visual cards with the section's intro line aligned to the same zone.
  - *Style 2B (All other scenes):* Same pure white thin-outlined text + **1 highlighted gold keyword (`#FFD026`)** per caption.
  - *Universal Bottom Scrim:* Smooth, feathered dark vignette behind the subtitle zone on **every** scene (including numbered and light cream scenes).
- **Real Studio SFX Only:** Always pull loudness-normalized ElevenLabs clips from `media/library/sfx/clips/` (`catalog.json`) — never synthetic oscillator beeps. Sidechain-duck subtly under voiceover and maintain an editable `sfx-plan.json`.

---

## 7. Mandatory Storyboard & Visual QC Gate (Before Calling Done)
Before presenting any finished reel (or rendering an MP4), **capture a full multi-frame storyboard across every scene and mid-animation beat**, inspect every frame, and verify all 5 checks pass:
1. **Zero Collisions:** No text, timer, chip, badge, or CTA overlapping faces, phones, or props.
2. **Clean Anatomy:** No floating hands, circle+pill thumbs, severed torsos, stiff stick arms, or clipping legs.
3. **True Perspective & Complete Scenery:** No flat sticker props, empty dark voids, or bare placeholder backgrounds.
4. **Exact Audio ↔ Visual Sync:** Every location, prop, card highlight, and caption matches the spoken word with zero dead air.
5. **Typography & Contrast:** Dead-centered at `x = 540`, crisp legibility on both dark and light backdrops, and clean bottom scrims.

---

## 8. Optional Brand Watermark & Ownership Protection
- **Bottom-Center Brand Logo:** If the creator supplies a transparent brand logo, place it dead-center horizontally (`x = 540`, `y ≈ 1658`) — safely below the subtitle zone and well above the bottom edge.
- **Selective Diegetic Branding (Optional):** Weave a subtle brand mark into 1–2 natural hero props/documents (e.g., back of a smartphone or faint receipt watermark at `opacity="0.10–0.14"`).
- **MP4 Ownership Metadata:** Embed creator/copyright metadata into rendered MP4s via FFmpeg when requested.

---

## 9. Lessons Learned: Library Cast, Anti-Slop Web UI & Camera Choreography
Hard-won rules from production reviews that MUST be followed on every future reel:
- **Consistent Reusable Character Rigs:** Keep a character's `<defs>` and pose groups consistent across all scenes with unique ID prefixes. Never substitute rushed stick-figure approximations mid-reel.
- **Pose Real Arm Rigs for Props (Phone Holding, etc.):** Never paste extra disconnected forearms while a character's library arms still hang down. Hide unused props (`teaCupLayer`) and default flat dangling palms, rotate the real upper-arm and forearm rig groups (`#ar-uL/#ar-fL`, `#ar-uR/#ar-fR`) so cuffs connect directly to the prop edges, and wrap symmetrical curled fingers around the back edges.
- **Rich, Non-Slop Web & App UI + Character Storytelling Blends (Never 5 Flat UI Scenes in a Row):**
  - When promoting websites or apps, apply `.agents/skills/unslop/SKILL.md` AND bring real product craft — avoid both AI slop (neon gradients, emoji badges, rainbow bento slop) AND overly bare wireframes. Include tactile, domain-authentic details: live donut gauges, 7-day sparklines, real library character passport photos, authentic local payment gateways (bKash/Nagad/Rocket), QR code receipts with angled ink stamps, animated marks bars, and native WhatsApp/lockscreen cards.
  - **UI ↔ Character Blending Quota:** Never run an entire middle section of flat UI-only scenes. Always weave **at least 2–3 character-blended storytelling visuals** (minimum 2 in a 5-feature reel, 3+ in longer reels) where UI events physically interact with real library characters (e.g., a notification flying from a tablet to a guardian's phone while he raises a skeptical eyebrow at his child beside him, or an emergency holiday notice reaching home while the student cheers).
  - **Desktop for Website/Admin, Mobile for User Actions:** Show a **Desktop browser** when introducing the website itself or showing office/admin consoles (e.g., Admin Dashboard, Principal's Desk). Show a **vertical Smartphone UI** for everyday end-user actions (messages, WhatsApp, mobile payments like bKash/Nagad, result lookup, and PDF downloads) — more realistic and far better proportioned for 9:16 screens.
- **Bigger Mobile Subtitles:** Keep bottom Style 2B subtitles large and effortless to read on phones (**`52px` bold**, `8px` `#0E1018` `paint-order: stroke fill` outline, 1 gold keyword) over a feathered bottom scrim.
- **Motivated Camera Choreography + Overscan + Top Header Scrim (Use Restraint!):**
  - Never leave UI-heavy promo scenes lifeless, **but do NOT constantly zoom or drift on every beat**—repetitive zooming feels annoying and distracting. Keep instructional/math scenes **calm and steady**, reserving camera push-ins strictly for rare, motivated focal beats.
  - **Overscan every background wall, floor, and desk (`x="-400" width="1880"`)** so camera pans and tilts never expose black canvas edges.
  - **Always place a feathered top header scrim (`y = 0..430`)** behind the top headline so upward-gliding UI cards never clash with headline legibility.

---

## 10. Educational / Math & Chalkboard Reel Standards
- **Persistent Step-by-Step Board (Memory Retention Rule):** For multi-step calculations or formulas, **never cut screens or wipe the board between every step**. Build the entire derivation progressively on **one continuous persistent workspace** so students can see every prior step stay visible, trace the logic, and memorize the method.
- **Ultra-Subtle Chalkboard Textures:** Keep chalkboard eraser smudges and background dust **barely perceptible (`opacity ≤ 0.02`)** so they never look like distracting grey bands behind foreground text.
- **Filled Hero Card in Comparisons (VS / Right vs. Wrong):** When contrasting two options, keep the secondary/wrong option outlined and muted, and make the **correct / winning card a solid filled card** so attention locks onto it immediately.
- **Selective "Boom" Text Emphasis (Sparingly!):** Use a punchy **boom pop** (`scale 0.6 → 1.14 → 1.0` + brief accent ring/glow) on truly pivotal answers or key numbers (`৯.৩৩`, `৬.২৫`, key formula terms) so they stand out memorably—**use sparingly** (only on hero moments, never constantly) so the effect never loses impact.
- **Subtle Living Drift on Calm Shots:** Never leave a "static" board 100% frozen—apply a very gentle, organic slow zoom (`1.00 → 1.03`) so the frame always breathes and feels alive without distracting students.
- **Hero-Scale Focus → Smooth Dock (Persistent Yet Engaging):** Keeping all calculation steps on one persistent board does **NOT** mean starting everything tiny in a corner! Start each major sub-element (like the chalk staircase `৭² → ৮² → ৯²=৮১`) **big & center-stage** while the mascot explains it, then smoothly **zoom/glide ("dock") it into its permanent side/corner home** before writing the next step alongside it. Zero hard cuts, zero memorization loss, maximum visual engagement.
- **Opening Mascot Zoom & Talking Host (When Using a Mascot):** Open on a warm close-up zoom of the mascot/host before pulling back to the full board, and drive natural lip-sync (`talk-o` / `happy` / `neutral`) whenever the VO speaks.
- **Pure Open Chalkboard Math (NO SaaS Cards/Boxes!):** On chalkboard math reels, NEVER trap calculations inside rounded SaaS UI cards or boxed HUD widgets. Write equations directly on the open chalkboard like a real teacher (big chalk digits, hand-drawn chalk arrows, diagonal coral slashes across cancelled digits, chalk decimal hop arcs, and hand-drawn chalk ovals/underlines around final answers), with the mascot leading alongside. Use short, crisp cutting SFX (`chalk-slash-cut.mp3`, `0.22s`)—never long scribble sounds—when slashing numbers.

---

## 11. Proven ChintaBox Series Standards (Must Follow in Every New Chat)
- **Voiceover Standard:** Default Bengali narrator is **`Aoede`** (`gemini-3.8-flash-tts`, natural Dhaka Bangla, calm & descriptive teaching pace, `-14 LUFS`, dead-air gaps `>0.24s` trimmed cleanly to `~0.18s`).
- **Animated Host / Mascot Rig:** When using a host/mascot, give it foot-anchored L/R horizontal flip, compact scale (`~77–94px` tall), live talking lip-sync driven by speech windows, and **smooth walking/hopping between positions (NEVER teleporting, NEVER static)**.
- **True 10ms Acoustic Word-Timed Subtitles:** Never guess subtitle timestamps by hand or rely on rough LLM timestamp guesses. Always run `ffmpeg` + `numpy` 10ms RMS energy detection (`-34 dB`, `min_gap=0.18s`) on each VO clip to get exact acoustic speech islands, map spoken Bengali words with **phonetic syllable weighting** (expanding `%` → `পার্সেন্ট`, `×` → `গুণ`, `৪০০` → `চারশো`, `১২৪` → `একশো চব্বিশ`, etc.), and bake exact per-word `t0` into `exact_word_captions.json`.
- **Short, Crisp SFX Only (`0.22s–0.48s`):** NEVER play long `1.6s` `pencil-scribble` or `2.2s` `warm-shimmer` over voiceover! Use crisp short cues (`chalk-slash-cut.mp3` `0.22s`, `ui-click-soft.mp3`, `pop-reveal.mp3`, `ui-toggle-on.mp3`).
- **Outer Top Flow Tab (Outside the Board Area!):** For multi-part topics (`5+` steps/parts), place a live numbered progress Flow Tab (`১–৯` dots + active topic label) cleanly **OUTSIDE & ABOVE** the board frame in fixed top chrome—never inside the board.
- **No Hard Screen Clip Bars:** Never crop `#world` with a hard horizontal `clipPath` bar that blocks the top/bottom of the screen. Instead, fade the Top Title smoothly out during deep zooms and bring it back cleanly afterward.
- **Smooth Cross-Section Continuity & Balanced Camera:** Never hard-cut or abruptly erase previous geometry/math lines between sections—cross-fade outgoing layers over `0.55s–0.70s` and keep shared bridge elements alive. Give **every** explanation section balanced, restrained purposeful camera moves (`1.00 → 1.09–1.14` on key "aha!" moments)—never frozen dead, never dizzyingly bouncy.
- **Board Identity Registry (ALWAYS Pick a Fresh Board Look for Each New Video!):**
  - `babylonian-sqrt` → Dark Green Slate Chalkboard + Warm Oak Ledge
  - `percent-zero-trick` → Matte Charcoal-Black Chalkboard + Dark Aluminum Tray
  - `circle-9-parts` → Vertical Deep-Navy Blueprint Drafting Board + Brushed-Brass Frame & Set-Square
  - *Next reel (`mental-square-trick`, etc.):* Design a **new distinct board** (e.g., Warm Espresso-Wood / Cork-Trimmed Classroom Slate, Dark Forest-Teal Glassboard, or Matte Warm-Charcoal Architectural Grid Board with Copper Trim) and a fresh opening Hook shot!
