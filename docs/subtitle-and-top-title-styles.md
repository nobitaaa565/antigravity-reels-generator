---
trigger: model_decision
description: Apply the finalized Live Word-by-Word Yellow-Box Subtitle style and Editorial Rule (Theme 3) Top Title style whenever building or updating 9:16 Bengali reels and educational videos.
---

# Subtitle & Top Title Styles (9:16 Reels)

Use this paired visual system so the **top section title** and **bottom live subtitles** have strong hierarchy and **never visually clash**.

- **Color Separation Rule:** Bright yellow (`#FFD026`) belongs **exclusively** to the bottom live subtitle keyword highlight. **Never** use a yellow pill/box in the top title.
- **Font Family:** `'Hind Siliguri', 'Noto Sans Bengali', system-ui, sans-serif`

---

## 1. Bottom Subtitles — Live Word-by-Word Slide-Up + Yellow Keyword Box

- **Placement (`1080×1920` stage):** Bottom safe zone centered at `x = 540`, lines around `y = 1435–1520` (above social UI chrome), over a soft bottom gradient scrim (`y = 1300` to `1920`: `rgba(10,12,20,0)` → `rgba(10,12,20,0.52)` → `rgba(10,12,20,0.72)`).
- **Normal Words:**
  - Fill: `#FAF7F2` (pure warm white), `font-size: 48–54px`, `font-weight: 700`
  - Subtle thin dark outline: `stroke: #0e1018`, `stroke-width: 3.5`, `stroke-linejoin: round`, `paint-order: stroke fill`
  - Soft drop shadow: `0 4px 12px rgba(0, 0, 0, 0.72)`
- **Highlighted Keyword (1 key word or tight 2-word phrase per caption):**
  - Rounded pill background: `linear-gradient(180deg, #FFE047 0%, #FFD026 100%)`, `rx = 18` (HTML: `border-radius: 10–14px`), horizontal padding `20–24px`, soft drop shadow `0 6px 18px rgba(0,0,0,0.38)`
  - Text color: `#111111`, `font-weight: 700`, **no text stroke**, subtle pop `scale(1.03)`
- **Live Word-by-Word Slide-Up Animation (Required — never show the whole line at once):**
  - Each word enters individually from below: `translateY(+28px) scale(0.94)` → `translateY(0) scale(1.0)` (or `scale(1.03)` for yellow highlight word), `opacity: 0 → 1`, duration `~0.24s`, `easeOutCubic` / `cubic-bezier(0.22, 1, 0.36, 1)`.
  - **Voiceover Sync:** Lock word reveal times to `<audio>.currentTime`. Within each caption's `[start_s, end_s]` window, compute each word's reveal time proportionally to its Bengali character/syllable weight (adding extra weight for punctuation `। , ? ! —`), or use exact word-level timestamps when available, so every word slides up right as it is spoken.
  - Keep max 2 balanced centered lines per caption chunk (4–8 words total) so words never jump lines mid-reveal.

---

## 2. Top Section Title — Theme 3 (Editorial Rule · Boxless)

Use this clean documentary/editorial header at the top of each section (`x = 540`, `y ≈ 235–340` on `1080×1920`). **No pill box, no yellow background.**

1. **Kicker / Eyebrow (top line):**
   - Format: `পর্ব ০১ · অটো অ্যালার্ট` (chapter number + short descriptor)
   - Size: `26–28px`, `font-weight: 700`, `letter-spacing: 0.06em`
   - Color: `#5EEAD4` (soft teal) with subtle dark shadow on dark scenes; `#0F766E` (deep teal, no shadow) on light/cream scenes.
2. **Main Title (middle line):**
   - Format: Short bold Bengali section title (e.g. `উপস্থিতি`)
   - Size: `58–66px`, `font-weight: 700`
   - Color: `#FFFFFF` with soft drop shadow (`0 4px 14px rgba(0,0,0,0.65)`) on dark scenes; `#1C1917` (deep charcoal ink, no shadow) on light/cream scenes.
3. **Accent Underline Rule (bottom):**
   - Centered horizontal bar (`width: 140px`, `height: 6px`, `rx: 3`) positioned `16px` below the main title.
   - Color: `#2DD4BF` on dark scenes; `#0D9488` on light/cream scenes.
4. **Entry / Exit Motion:**
   - Whole header gently slides down `translateY(-16px → 0)` + `opacity: 0 → 1` over `0.32s` (`easeOutCubic`); accent rule expands `scaleX(0 → 1)` over `0.35s`; smooth fade out (`0.25s`) at section end.
