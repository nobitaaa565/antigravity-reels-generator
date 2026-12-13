#!/usr/bin/env python3
"""
gen_voice_gemini.py — Design and synthesize character voices using Gemini 3.8 Flash TTS
(Voice Design + Interactions API) and master them to -14 LUFS with optional robotic polish.

Saves reusable voice IDs in media/library/voices/voices.json so the same character
keeps a consistent voice across all shorts.

Usage:
  .venv/bin/python tools/gen_voice_gemini.py --character noor \
      --text "Hi there! I am Noor, your friendly flying AI companion. Ready to explore something amazing together?"
"""
import argparse
import base64
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gemini_keys import call_with_key_fallback, load_gemini_keys

API_BASE = "https://generativelanguage.googleapis.com/v1beta"


def post_json(endpoint: str, api_key: str, payload: dict) -> dict:
    req = urllib.request.Request(
        f"{API_BASE}/{endpoint}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"HTTP {e.code}: {body[:220]}") from e

ROOT = Path(__file__).resolve().parent.parent
VOICES_DIR = ROOT / "media" / "library" / "voices"
VOICES_REGISTRY = VOICES_DIR / "voices.json"

CHARACTER_PRESETS = {
    "noor": {
        "display_name": "Noor - Friendly Flying AI (Bangla)",
        "gender": "female",
        "language_code": "bn-BD",
        "prompt": (
            "A bright, cheerful, warm young Bangladeshi Bengali robotic AI companion "
            "speaking natural, clear Dhaka Bangla with a crisp, slightly synthetic "
            "futuristic clarity, enthusiastic and kind, gentle melodic cadence like "
            "a beloved animated helper robot."
        ),
        "default_style": (
            "speaking at a steady, brisk, consistent storytelling pace without dragging "
            "or fluctuating in speed, warm, animated, expressive and clear in natural Bengali"
        ),
        "default_text": (
            "হ্যালো বন্ধুরা! আমি নূর! শোনো একটা মজার গল্প—একদিন রাতের আকাশে "
            "হঠাৎ অদ্ভুত নীল আলো জ্বলে উঠল, আর ঠিক তখনই শুরু হলো আমাদের সবচেয়ে বড় অ্যাডভেঞ্চার!"
        ),
        "robot_fx": True,
    },
    "vex": {
        "display_name": "Vex - Rogue Stealth AI (Bangla)",
        "gender": "male",
        "language_code": "bn-BD",
        "prompt": (
            "A cold, deep, calculating rogue AI villain drone speaking sharp Bangladeshi Bengali "
            "with a resonant low synthetic baritone, calm sinister menace, zero warmth, and clipped precision."
        ),
        "default_style": "cold, calculating, menacing villain AI drone speaking steady crisp Bengali",
        "default_text": (
            "সিস্টেম ওভাররাইড সম্পন্ন। তুমি কি সত্যিই ভেবেছিলে আমাকে থামাতে পারবে?"
        ),
        "robot_fx": "evil",
    },
    "tech": {
        "display_name": "Tech & Short Explainers (Puck · Bangla)",
        "prebuilt_voice": "Puck",
        "language_code": "bn-BD",
        "default_style": (
            "speaking briskly, upbeat, punchy and fascinating like an engaging "
            "Bengali tech explainer short"
        ),
        "default_text": (
            "জানো কি, তোমার ফোনের ভেতর প্রতি সেকেন্ডে কোটি কোটি গণনা কীভাবে হয়? চলো ৩০ সেকেন্ডে বুঝে নিই!"
        ),
        "robot_fx": False,
    },
    "storyteller": {
        "display_name": "Scenario Storyteller (Orus · Bangla)",
        "prebuilt_voice": "Orus",
        "language_code": "bn-BD",
        "default_style": (
            "speaking at a steady, brisk, immersive Bengali storytelling pace "
            "with clear scenario narration and warm authority"
        ),
        "default_text": (
            "ধরো, একদিন সকালে ঘুম থেকে উঠে দেখলে পুরো শহরের ইন্টারনেট বন্ধ হয়ে গেছে—তখন কী হবে?"
        ),
        "robot_fx": False,
    },
    "discovery": {
        "display_name": "Mind-Blowing / Really Interesting Info (Schedar · Bangla)",
        "prebuilt_voice": "Schedar",
        "language_code": "bn-BD",
        "default_style": (
            "speaking at a brisk, captivated, fascinating Bengali explainer pace "
            "like revealing an astonishing new discovery"
        ),
        "default_text": (
            "তুমি কি জানো, আমাদের মস্তিষ্ক প্রতি সেকেন্ডে কত বিস্ময়কর তথ্য প্রক্রিয়া করে? এটা শুনলে অবাক হয়ে যাবে!"
        ),
        "robot_fx": False,
    },
    "aranya": {
        "display_name": "Aranya - Adult Bengali Character (Alnilam · Bangla)",
        "prebuilt_voice": "Alnilam",
        "language_code": "bn-BD",
        "default_style": (
            "speaking at a steady, brisk, confident Bengali conversational pace "
            "with warm clarity"
        ),
        "default_text": (
            "তোমরা কি কখনো ভেবে দেখেছো, আমাদের চারপাশের ছোট্ট ছোট্ট জিনিসগুলো আসলে কীভাবে কাজ করে?"
        ),
        "robot_fx": False,
    },
    "nusrat": {
        "display_name": "Nusrat Ma'am - Responsible Teacher (Bangla)",
        "gender": "female",
        "language_code": "bn-BD",
        "prompt": (
            "A mature, dignified, responsible Bangladeshi female school teacher in her mid-30s "
            "speaking clear, composed, authoritative yet caring standard Dhaka Bangla, "
            "calm and poised like a respected classroom mentor."
        ),
        "default_style": (
            "composed, responsible, caring and articulate Bangladeshi school teacher "
            "explaining clearly at a steady pace"
        ),
        "default_text": (
            "মনোযোগ দিয়ে শোনো সবাই। আজকের অধ্যায়টা খুব গুরুত্বপূর্ণ—আমি ধাপে ধাপে একদম সহজ করে বুঝিয়ে দিচ্ছি।"
        ),
        "robot_fx": False,
    },
    "rafi": {
        "display_name": "Rafi - School Boy (Kore · Bangla)",
        "prebuilt_voice": "Kore",
        "language_code": "bn-BD",
        "default_style": (
            "curious, clear, energetic teenage Bengali school boy speaking naturally"
        ),
        "default_text": (
            "ওয়াও! এটা তো দারুণ ব্যাপার, আগে কখনো এভাবে ভাবিনি তো!"
        ),
        "robot_fx": False,
    },
    "tanim": {
        "display_name": "Tanim - Class 5 Boy (Puck + Cartoon Kid FX · Bangla)",
        "prebuilt_voice": "Puck",
        "language_code": "bn-BD",
        "default_style": "lively, playful, innocent, excited animated cartoon boy speaking brisk natural Bengali",
        "default_text": (
            "এই নূর! তুমি কি সত্যি সত্যি আকাশে উড়তে পারো? আমাকেও একবার দেখাও না!"
        ),
        "robot_fx": "kid_boy",
    },
    "mitu": {
        "display_name": "Mitu - Class 5 Girl (Leda + Cartoon Kid FX · Bangla)",
        "prebuilt_voice": "Leda",
        "language_code": "bn-BD",
        "default_style": "sweet, cheerful, bright, playful animated cartoon girl speaking brisk natural Bengali",
        "default_text": (
            "ওয়াও! কী দারুণ মজা হবে! চলো সবাই মিলে আজ নতুন গল্পটা শুরু করি!"
        ),
        "robot_fx": "kid_girl",
    },
    "teacher_male": {
        "display_name": "Male College Teacher (bn-in-podcaster-1 · Bangla)",
        "prebuilt_voice": "bn-in-podcaster-1",
        "language_code": "bn-BD",
        "default_style": (
            "speaking as a warm, confident, conversational Bangladeshi male college teacher "
            "explaining a concept live at the board—natural Dhaka cadence, lively pitch variation, "
            "friendly emphasis, never robotic or flat"
        ),
        "default_text": (
            "কেমন আছো তোমরা? আজকে আমরা এমন একটা সহজ নিয়ম শিখব, যেটা জানলে বড় বড় হিসাবও নিমিষে হয়ে যাবে!"
        ),
        "robot_fx": False,
    },
    "teacher_female": {
        "display_name": "Female Teacher Mentor (Leda · Bangla)",
        "prebuilt_voice": "Leda",
        "language_code": "bn-BD",
        "default_style": (
            "speaking as a warm, engaging, conversational Bangladeshi female college teacher "
            "explaining a concept live at the board—natural Dhaka cadence, lively pitch variation, "
            "friendly emphasis, never robotic or flat"
        ),
        "default_text": (
            "চলো, ব্যাপারটা একদম শুরু থেকে বুঝি—দেখবে কত সহজ আর মজার!"
        ),
        "robot_fx": False,
    },
    "lecturer": {
        "display_name": "Articulate Female Lecturer (Despina · Bangla)",
        "prebuilt_voice": "Despina",
        "language_code": "bn-BD",
        "default_style": (
            "smooth, polished, articulate Bangladeshi female storyteller and lecturer—natural "
            "Dhaka cadence, warm emphasis, clear explanation"
        ),
        "default_text": (
            "একটু খেয়াল করলেই দেখবে, প্রতিটি জটিল বিষয়ের পেছনেই একটা দারুণ সহজ গল্প লুকিয়ে থাকে।"
        ),
        "robot_fx": False,
    },
    "deep": {
        "display_name": "Deep Documentary Narrator (Charon + Deep Bass FX · Bangla)",
        "prebuilt_voice": "Charon",
        "language_code": "bn-BD",
        "default_style": (
            "very deep, resonant, calm baritone documentary narrator speaking slow, commanding Bengali"
        ),
        "default_text": (
            "রাতের নিস্তব্ধ আকাশের নিচে, এমন এক রহস্য লুকিয়ে আছে যা মানুষের সব হিসাব বদলে দিয়েছে।"
        ),
        "robot_fx": "deep",
    },
}


def load_registry() -> dict:
    if VOICES_REGISTRY.exists():
        return json.loads(VOICES_REGISTRY.read_text(encoding="utf-8"))
    return {}


def save_registry(data: dict) -> None:
    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    VOICES_REGISTRY.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def synth_friendly_chime(out_wav: Path, sample_rate: int = 24000) -> None:
    """Synthesize a crisp, friendly 2-note rising futuristic AI chime (procedural SFX)."""
    duration = 0.42
    n_samples = int(sample_rate * duration)
    frames = bytearray()
    for i in range(n_samples):
        t = i / sample_rate
        # Two warm harmonic bell tones: C6 (1046.5 Hz) -> G6 (1568 Hz)
        val = 0.0
        if t < 0.22:
            env = math.sin(math.pi * min(t / 0.015, 1.0) * 0.5) * math.exp(-t * 16.0)
            val += env * (0.65 * math.sin(2 * math.pi * 1046.5 * t) + 0.25 * math.sin(2 * math.pi * 2093.0 * t))
        if t >= 0.09:
            t2 = t - 0.09
            env2 = math.sin(math.pi * min(t2 / 0.015, 1.0) * 0.5) * math.exp(-t2 * 11.0)
            val += env2 * (0.70 * math.sin(2 * math.pi * 1568.0 * t2) + 0.20 * math.sin(2 * math.pi * 3136.0 * t2))
        s = max(-1.0, min(1.0, val * 0.28))
        frames.extend(struct.pack("<h", int(s * 32767)))

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))


def synth_evil_pulse(out_wav: Path, sample_rate: int = 24000) -> None:
    """Synthesize a dark, menacing low-frequency stealth drone power-up hum."""
    duration = 0.55
    n_samples = int(sample_rate * duration)
    frames = bytearray()
    for i in range(n_samples):
        t = i / sample_rate
        env = math.sin(math.pi * min(t / 0.04, 1.0) * 0.5) * math.exp(-t * 4.5)
        # Dissonant low drone: 92 Hz + 138 Hz + metallic 415 Hz ping
        val = env * (
            0.55 * math.sin(2 * math.pi * 92.0 * t)
            + 0.30 * math.sin(2 * math.pi * 138.0 * t)
            + 0.15 * math.sin(2 * math.pi * (415.0 - 90.0 * t) * t)
        )
        s = max(-1.0, min(1.0, val * 0.36))
        frames.extend(struct.pack("<h", int(s * 32767)))

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))


def master_evil_robot_audio(raw_wav: Path, out_wav: Path, add_chime: bool = True, speed: float = 1.18) -> None:
    """
    Apply crisp, unmistakable stealth-drone robotic voice DSP (zero LFO wobble, zero mud):
    tightened pauses, brisk tempo, subtle pitch drop (0.97x), crisp consonant clarity,
    tight metallic comb edge, optional dark synth pulse intro, and -14 LUFS loudness.
    """
    pulse_wav = raw_wav.with_name(raw_wav.stem + "_pulse.wav")
    pitch_ratio = 0.97
    atempo_comp = max(0.5, min(2.0, speed / pitch_ratio))
    evil_filter = (
        "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB:"
        "stop_periods=-1:stop_duration=0.18:stop_threshold=-38dB,"
        f"asetrate=24000*{pitch_ratio:.3f},aresample=48000,atempo={atempo_comp:.3f},"
        "highpass=f=105,"
        "equalizer=f=130:t=q:w=1.2:g=2.5,"
        "equalizer=f=2800:t=q:w=1.3:g=4.5,"
        "equalizer=f=5600:t=q:w=1.6:g=3.0,"
        "aecho=0.92:0.90:6|11:0.16|0.08"
    )
    if add_chime:
        synth_evil_pulse(pulse_wav)
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(pulse_wav),
            "-i", str(raw_wav),
            "-filter_complex",
            (
                f"[1:a]{evil_filter},adelay=240|240[v];"
                f"[0:a]volume=0.80[p];"
                f"[p][v]amix=inputs=2:duration=longest:normalize=0,"
                f"loudnorm=I=-14:TP=-1.5:LRA=11[out]"
            ),
            "-map", "[out]",
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
            str(out_wav),
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_wav),
            "-af", f"{evil_filter},loudnorm=I=-14:TP=-1.5:LRA=11",
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
            str(out_wav),
        ]
    subprocess.run(cmd, check=True)
    if pulse_wav.exists():
        pulse_wav.unlink()


def master_clean_voice_audio(raw_wav: Path, out_wav: Path, speed: float = 1.12) -> None:
    """Clean human voice mastering: trims sluggish mid-sentence gaps, brisk tempo, -14 LUFS."""
    tempo_filter = f"atempo={speed:.2f}," if abs(speed - 1.0) > 0.01 else ""
    af = (
        "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB:"
        "stop_periods=-1:stop_duration=0.22:stop_threshold=-38dB,"
        f"{tempo_filter}highpass=f=85,loudnorm=I=-14:TP=-1.5:LRA=11"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_wav),
            "-af", af,
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
            str(out_wav),
        ],
        check=True,
    )


def master_kid_audio(raw_wav: Path, out_wav: Path, pitch_ratio: float = 1.24, speed: float = 1.04) -> None:
    """
    Apply a clean cartoon-kid pitch + vocal-tract formant lift (no robotic artifacts)
    plus crisp clarity EQ and -14 LUFS mastering.
    """
    atempo_comp = max(0.5, min(2.0, speed / pitch_ratio))
    kid_filter = (
        "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB:"
        "stop_periods=-1:stop_duration=0.20:stop_threshold=-38dB,"
        f"asetrate=24000*{pitch_ratio:.3f},aresample=48000,atempo={atempo_comp:.3f},"
        "highpass=f=150,"
        "equalizer=f=3000:t=q:w=1.4:g=2.0,"
        "loudnorm=I=-14:TP=-1.5:LRA=11"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_wav),
            "-af", kid_filter,
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
            str(out_wav),
        ],
        check=True,
    )


def master_deep_audio(raw_wav: Path, out_wav: Path, pitch_ratio: float = 0.87, speed: float = 1.04) -> None:
    """
    Apply a resonant deep-baritone pitch drop + warm chest-resonance EQ
    and -14 LUFS mastering without muddiness.
    """
    atempo_comp = max(0.5, min(2.0, speed / pitch_ratio))
    deep_filter = (
        "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB:"
        "stop_periods=-1:stop_duration=0.22:stop_threshold=-38dB,"
        f"asetrate=24000*{pitch_ratio:.3f},aresample=48000,atempo={atempo_comp:.3f},"
        "highpass=f=70,"
        "equalizer=f=120:t=q:w=1.2:g=2.5,"
        "equalizer=f=2800:t=q:w=1.4:g=2.0,"
        "loudnorm=I=-14:TP=-1.5:LRA=11"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_wav),
            "-af", deep_filter,
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
            str(out_wav),
        ],
        check=True,
    )


def master_robot_audio(raw_wav: Path, out_wav: Path, add_chime: bool = True, speed: float = 1.0) -> None:
    """
    Apply subtle friendly-robot holographic sheen + -14 LUFS broadcast mastering
    (opus-sound-layer loudness standard) using ffmpeg.
    """
    chime_wav = raw_wav.with_name(raw_wav.stem + "_chime.wav")

    # Steady friendly robotic clarity: optional pitch-preserving tempo, clean low-cut,
    # crisp upper-mid air boost, static micro-resonance (no LFO flanger wobble), and -14 LUFS loudness.
    tempo_filter = f"atempo={speed:.2f}," if abs(speed - 1.0) > 0.01 else ""
    robot_voice_filter = (
        f"{tempo_filter}"
        "highpass=f=110,"
        "equalizer=f=2400:t=q:w=1.4:g=2.5,"
        "equalizer=f=5800:t=q:w=1.8:g=2.0,"
        "aecho=0.90:0.88:9|17:0.14|0.08"
    )

    if add_chime:
        synth_friendly_chime(chime_wav)
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(chime_wav),
            "-i", str(raw_wav),
            "-filter_complex",
            (
                f"[1:a]{robot_voice_filter},adelay=260|260[v];"
                f"[0:a]volume=0.85[c];"
                f"[c][v]amix=inputs=2:duration=longest:normalize=0,"
                f"loudnorm=I=-14:TP=-1.5:LRA=11[out]"
            ),
            "-map", "[out]",
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
            str(out_wav),
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_wav),
            "-af", f"{robot_voice_filter},loudnorm=I=-14:TP=-1.5:LRA=11",
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
            str(out_wav),
        ]

    subprocess.run(cmd, check=True)
    if chime_wav.exists():
        chime_wav.unlink()


def infer_fx_from_style(style_text: str):
    """Auto-detect child or very deep voice DSP from style prompt keywords."""
    s = style_text.lower()
    if any(k in s for k in ("little girl", "cartoon girl", "young girl", "kid girl", "child girl", "মেয়ে শিশু", "ছোট মেয়ে")):
        return "kid_girl"
    if any(k in s for k in ("child", "kid", "young boy", "little boy", "cartoon boy", "শিশু", "বাচ্চা", "ছোট ছেলে")):
        return "kid_boy"
    if any(k in s for k in ("very deep", "deep bass", "sub-bass", "baritone", "bassy", "cinematic deep", "গভীর", "ভরাট")):
        return "deep"
    return None


def run_doctor() -> int:
    """Verify Python, FFmpeg, python-dotenv, .env API keys, and voice registry."""
    load_dotenv(ROOT / ".env")
    keys = load_gemini_keys()
    ffmpeg_ok = shutil.which("ffmpeg") is not None
    ffprobe_ok = shutil.which("ffprobe") is not None
    py_ok = sys.version_info >= (3, 9)
    reg_ok = VOICES_REGISTRY.exists()

    print("=== Voice Kit Pre-Flight Check (--doctor) ===")
    print(f"  [{'OK' if py_ok else 'FAIL'}] Python >= 3.9 : {sys.version.split()[0]}")
    print(f"  [{'OK' if ffmpeg_ok else 'FAIL'}] ffmpeg on PATH : {shutil.which('ffmpeg') or 'NOT FOUND (install ffmpeg)'}")
    print(f"  [{'OK' if ffprobe_ok else 'FAIL'}] ffprobe on PATH: {shutil.which('ffprobe') or 'NOT FOUND (install ffmpeg)'}")
    print(f"  [{'OK' if keys else 'FAIL'}] .env API keys  : {len(keys)} key(s) loaded ({', '.join(k[0] for k in keys) or 'none — copy .env.example to .env'})")
    print(f"  [{'OK' if reg_ok else 'WARN'}] voices.json    : {VOICES_REGISTRY}")
    all_ok = py_ok and ffmpeg_ok and ffprobe_ok and bool(keys)
    print("Status:", "READY TO SYNTHESIZE!" if all_ok else "ACTION NEEDED — fix [FAIL] items above.")
    return 0 if all_ok else 1


def apply_fx_chain(raw_wav: Path, out_wav: Path, robot_mode, speed: float, no_chime: bool) -> None:
    if robot_mode == "evil":
        master_evil_robot_audio(raw_wav, out_wav, add_chime=not no_chime, speed=speed)
    elif robot_mode == "kid_boy":
        master_kid_audio(raw_wav, out_wav, pitch_ratio=1.24, speed=speed)
    elif robot_mode == "kid_girl":
        master_kid_audio(raw_wav, out_wav, pitch_ratio=1.28, speed=speed)
    elif robot_mode == "deep":
        master_deep_audio(raw_wav, out_wav, pitch_ratio=0.87, speed=speed)
    elif robot_mode in ("robot", True):
        master_robot_audio(raw_wav, out_wav, add_chime=not no_chime, speed=speed)
    else:
        master_clean_voice_audio(raw_wav, out_wav, speed=speed)


def stitch_wavs(parts: list[Path], out_wav: Path, gap_s: float = 0.55) -> None:
    """Concatenate mastered paragraph WAVs with calibrated silence gaps and -14 LUFS lock."""
    if len(parts) == 1:
        shutil.copyfile(parts[0], out_wav)
        return
    inputs = []
    fc_parts = []
    concat_inputs = []
    for idx, p in enumerate(parts):
        inputs += ["-i", str(p)]
        fc_parts.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=mono[a{idx}]")
    # Build inter-paragraph silence once if gap_s > 0
    if gap_s > 0.01:
        sil_idx = len(parts)
        inputs += ["-f", "lavfi", "-t", f"{gap_s:.3f}", "-i", "anullsrc=r=48000:cl=mono"]
        for idx in range(len(parts)):
            concat_inputs.append(f"[a{idx}]")
            if idx < len(parts) - 1:
                concat_inputs.append(f"[{sil_idx}:a]")
    else:
        concat_inputs = [f"[a{idx}]" for idx in range(len(parts))]

    n_seg = len(concat_inputs)
    fc = ";".join(fc_parts) + f";{''.join(concat_inputs)}concat=n={n_seg}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[out]"
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        *inputs, "-filter_complex", fc, "-map", "[out]",
        "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(out_wav),
    ], check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate realistic human & character voices with Gemini 3.8 Flash TTS")
    parser.add_argument("--doctor", action="store_true", help="Verify Python, FFmpeg, and .env API keys without calling the API")
    parser.add_argument("--character", default="storyteller", choices=list(CHARACTER_PRESETS.keys()))
    parser.add_argument("--voice", help="Directly use any of the 32 AI Studio voices (e.g. Orus, Leda, Despina, bn-in-podcaster-1)")
    parser.add_argument("--model", default="gemini-3.8-flash-tts", choices=["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"])
    parser.add_argument("--text", help="Paragraph or line to speak")
    parser.add_argument("--file", help="Path to a multi-paragraph script .txt file (paragraphs separated by blank lines)")
    parser.add_argument("--gap", type=float, default=0.55, help="Silence gap in seconds between paragraphs when using --file (default 0.55)")
    parser.add_argument("--style", help="Expressive style annotation (use 'child'/'kid' or 'very deep'/'baritone' for auto DSP!)")
    parser.add_argument("--fx", default="auto", choices=["auto", "clean", "kid_boy", "kid_girl", "deep", "robot", "evil"],
                        help="Post-processing FX mode (default: auto from preset or --style keywords)")
    parser.add_argument("--mp3", action="store_true", help="Also export a 192 kbps stereo MP3 alongside *_master.wav")
    parser.add_argument("--recreate", action="store_true", help="Force creating a new custom voice ID")
    parser.add_argument("--no-chime", action="store_true", help="Skip intro robotic chime on mastered output")
    parser.add_argument("--speed", type=float, default=1.06, help="Pitch-preserving tempo multiplier (default 1.06)")
    parser.add_argument("--out", help="Output base path (without extension)")
    args = parser.parse_args()

    if args.doctor:
        sys.exit(run_doctor())

    load_dotenv(ROOT / ".env")
    keys = load_gemini_keys()
    if not keys:
        sys.exit("ERROR: No GEMINI_API_KEY or GEMINI_API_KEY_N found in .env or environment. Run --doctor for setup help.")

    preset = CHARACTER_PRESETS[args.character]
    if args.file:
        script_txt = Path(args.file).read_text(encoding="utf-8").strip()
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n+", script_txt) if p.strip()]
        if not paragraphs:
            sys.exit(f"ERROR: No text paragraphs found in {args.file}")
    else:
        paragraphs = [args.text or preset["default_text"]]
    style = args.style or preset["default_style"]

    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    registry = load_registry()

    voice_id = args.voice or preset.get("prebuilt_voice")
    preferred_key = None
    if args.voice:
        print(f"Using direct AI Studio voice: {voice_id}")
    elif voice_id:
        print(f"Using assigned AI Studio prebuilt voice for '{args.character}': {voice_id}")
    else:
        entry = registry.get(args.character, {})
        voice_id = None if args.recreate else entry.get("voice_id")
        preferred_key = entry.get("key_name")

    if not voice_id:
        print(f"Designing new {args.model} voice for '{args.character}'...")
        def _create_voice(_kname: str, api_key: str):
            return post_json(
                "voices",
                api_key,
                {
                    "store": True,
                    "voice": {
                        "model": args.model,
                        "type": "prompted",
                        "display_name": preset["display_name"],
                        "gender": preset["gender"],
                        "language_code": preset["language_code"],
                        "prompted": {"input": preset["prompt"]},
                    },
                },
            )
        created, winning_key = call_with_key_fallback(_create_voice)
        voice_id = created["id"]
        preferred_key = winning_key
        registry[args.character] = {
            "voice_id": voice_id,
            "type": "prompted",
            "key_name": winning_key,
            "display_name": preset["display_name"],
            "model": args.model,
            "prompt": preset["prompt"],
        }
        save_registry(registry)
        print(f"Created & saved voice ID: {voice_id} (via {winning_key})")

        sample_b64 = (created.get("sample_audio") or {}).get("data")
        if sample_b64:
            preview_path = VOICES_DIR / f"{args.character}_voice_preview.wav"
            preview_path.write_bytes(base64.b64decode(sample_b64))
            print(f"Saved voice design preview: {preview_path}")
    elif not preset.get("prebuilt_voice"):
        print(f"Reusing saved voice ID for '{args.character}': {voice_id}")

    base = Path(args.out) if args.out else (VOICES_DIR / f"{(args.voice or args.character)}_bn")
    base.parent.mkdir(parents=True, exist_ok=True)
    master_wav = base.with_name(base.name + "_master.wav")

    if args.fx == "auto":
        inferred = infer_fx_from_style(args.style) if args.style else None
        robot_mode = inferred or (False if args.voice else preset.get("robot_fx", False))
    elif args.fx == "clean":
        robot_mode = False
    else:
        robot_mode = args.fx

    part_masters = []
    for idx, para_text in enumerate(paragraphs, 1):
        label = f"paragraph {idx}/{len(paragraphs)}" if len(paragraphs) > 1 else f"'{args.character}'"
        print(f"Synthesizing {label} ({args.model})...")
        def _synth(_kname: str, api_key: str, txt=para_text):
            return post_json(
                "interactions",
                api_key,
                {
                    "model": args.model,
                    "input": [{
                        "type": "user_input",
                        "content": [{
                            "type": "text",
                            "text": txt,
                            "annotations": [{
                                "type": "speech_metadata",
                                "style": style,
                            }],
                        }],
                    }],
                    "response_format": {"type": "audio"},
                    "generation_config": {
                        "speech_config": [{"voice": voice_id}],
                    },
                },
            )

        interaction, used_key = call_with_key_fallback(_synth, preferred_key_name=preferred_key)
        print(f"  -> Synthesized via {used_key}")

        audio_b64 = None
        for step in interaction.get("steps", []):
            if step.get("type") == "model_output":
                for part in step.get("content", []):
                    if part.get("type") == "audio" and part.get("data"):
                        audio_b64 = part["data"]
        if not audio_b64:
            sys.exit("ERROR: Gemini TTS returned no audio output.")

        suffix = f"_p{idx:02d}" if len(paragraphs) > 1 else ""
        raw_wav = base.with_name(base.name + f"{suffix}_raw.wav")
        part_master = base.with_name(base.name + f"{suffix}_master.wav")
        raw_wav.write_bytes(base64.b64decode(audio_b64))
        apply_fx_chain(raw_wav, part_master, robot_mode, args.speed, args.no_chime or idx > 1)
        part_masters.append(part_master)

    if len(part_masters) > 1:
        stitch_wavs(part_masters, master_wav, gap_s=args.gap)
        print(f"Stitched {len(part_masters)} paragraphs (gap={args.gap}s, -14 LUFS) -> {master_wav}")
    else:
        print(f"Saved mastered audio (-14 LUFS, fx={robot_mode or 'clean'}, speed={args.speed}x): {master_wav}")

    if args.mp3:
        master_mp3 = master_wav.with_suffix(".mp3")
        subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(master_wav), "-ar", "48000", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", str(master_mp3)
        ], check=True)
        print(f"Saved MP3: {master_mp3}")


if __name__ == "__main__":
    main()
