#!/usr/bin/env python3
"""
sync_captions.py — 10ms Acoustic Speech-Island Detector, VO Stitcher & Word-Timing Aligner.

Takes a JSON manifest of scene VO clips + spoken caption lines (with [gold] markers),
trims dead-air silences >0.24s, stitches vo_full.mp3, runs 10ms RMS energy detection
using ffmpeg + numpy to find exact speech islands, and distributes per-word t0 timestamps
using spoken Bengali/English phonetic syllable weights.

Usage:
  python tools/sync_captions.py --doctor
  python tools/sync_captions.py --spec reels/my-reel/sync_spec.json

sync_spec.json format:
{
  "out_mp3": "vo_full.mp3",
  "out_captions": "exact_word_captions.json",
  "out_islands": "speech_islands.json",
  "gap_between_scenes": 0.35,
  "scenes": [
    {
      "id": "s1",
      "audio": "vo_s1_hook.mp3",
      "lines": [
        "সকাল দশটা। ক্লাসে আপনার [সন্তান] নেই।",
        "অথচ ছুটির আগে আপনি সেটা [জানলেনই না!]"
      ]
    }
  ]
}
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_doctor() -> int:
    ffmpeg_ok = shutil.which("ffmpeg") is not None
    try:
        import numpy  # noqa: F401
        np_ok = True
    except ImportError:
        np_ok = False
    print("=== Sync Captions Pre-Flight Check (--doctor) ===")
    print(f"  [{'OK' if ffmpeg_ok else 'FAIL'}] ffmpeg on PATH : {shutil.which('ffmpeg') or 'NOT FOUND'}")
    print(f"  [{'OK' if np_ok else 'FAIL'}] numpy          : {'Installed' if np_ok else 'Missing (pip install -r requirements.txt)'}")
    return 0 if (ffmpeg_ok and np_ok) else 1


def detect_speech_islands(audio_path: Path, threshold_db: float = -34.0, min_gap_s: float = 0.18) -> tuple[list[dict], float]:
    """Decode audio to 16kHz mono PCM via ffmpeg and extract 10ms RMS speech islands."""
    import numpy as np

    sr = 16000
    hop = int(sr * 0.010)  # 10ms frames
    raw = subprocess.check_output([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(audio_path), "-f", "s16le", "-ac", "1", "-ar", str(sr), "pipe:1"
    ])
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    total_dur = len(samples) / sr
    n_frames = len(samples) // hop
    if n_frames == 0:
        return [], total_dur

    frames = samples[: n_frames * hop].reshape(n_frames, hop)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    db = 20.0 * np.log10(rms)
    active = db > threshold_db

    # Merge tiny silence gaps < min_gap_s
    min_gap_frames = int(round(min_gap_s / 0.010))
    islands = []
    in_seg = False
    start_f = 0
    for i, on in enumerate(active):
        if on and not in_seg:
            if islands and (i - int(round(islands[-1]["end"] / 0.010))) < min_gap_frames:
                in_seg = True
                start_f = int(round(islands.pop()["start"] / 0.010))
            else:
                in_seg = True
                start_f = i
        elif not on and in_seg:
            in_seg = False
            s_t = round(start_f * 0.010, 3)
            e_t = round(i * 0.010, 3)
            if e_t - s_t >= 0.08:
                islands.append({"start": s_t, "end": e_t})
    if in_seg:
        s_t = round(start_f * 0.010, 3)
        islands.append({"start": s_t, "end": round(total_dur, 3)})
    return islands, round(total_dur, 3)


def phonetic_weight(word: str) -> float:
    """Estimate spoken syllable weight for Bengali + English words."""
    w = re.sub(r"[\[\]]", "", word)
    # Expand common spoken math symbols for accurate timing
    w = w.replace("%", "পার্সেন্ট").replace("×", "গুণ").replace("=", "সমান")
    base = max(2.0, len(re.sub(r"[^\w\u0980-\u09FF]", "", w)))
    punct_pause = w.count("।") * 3.0 + w.count("?") * 3.0 + w.count(",") * 1.6 + w.count("—") * 2.2
    return base + punct_pause


def main() -> None:
    parser = argparse.ArgumentParser(description="10ms acoustic speech-island sync & VO stitcher.")
    parser.add_argument("--doctor", action="store_true", help="Check ffmpeg and numpy")
    parser.add_argument("--spec", help="Path to sync_spec.json")
    args = parser.parse_args()

    if args.doctor:
        sys.exit(run_doctor())
    if not args.spec:
        parser.error("--spec is required unless using --doctor")

    spec_path = Path(args.spec).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    base_dir = spec_path.parent
    gap_s = float(spec.get("gap_between_scenes", 0.35))

    trimmed_files = []
    scene_offsets = []
    cursor = 0.0

    for sc in spec["scenes"]:
        src = base_dir / sc["audio"]
        trim_wav = base_dir / f".trim_{sc['id']}.wav"
        subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src),
            "-af", "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB,areverse",
            "-ar", "48000", "-ac", "2", str(trim_wav),
        ], check=True)
        islands, dur = detect_speech_islands(trim_wav)
        scene_offsets.append({
            "id": sc["id"],
            "start": round(cursor, 3),
            "end": round(cursor + dur, 3),
            "islands": [{"start": round(cursor + isl["start"], 3), "end": round(cursor + isl["end"], 3)} for isl in islands],
            "lines": sc.get("lines", []),
        })
        trimmed_files.append((trim_wav, cursor))
        cursor += dur + gap_s

    total_dur = round(max(0.1, cursor - gap_s), 3)
    out_mp3 = base_dir / spec.get("out_mp3", "vo_full.mp3")

    # Stitch vo_full.mp3 with exact offsets
    inputs = ["-f", "lavfi", "-t", f"{total_dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    filters = []
    mix_labels = ["[0:a]"]
    for idx, (twav, offset) in enumerate(trimmed_files, 1):
        inputs += ["-i", str(twav)]
        ms = int(round(offset * 1000))
        filters.append(f"[{idx}:a]adelay={ms}|{ms}[a{idx}]")
        mix_labels.append(f"[a{idx}]")
    fc = ";".join(filters) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]"
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        *inputs, "-filter_complex", fc, "-map", "[out]", "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3)
    ], check=True)

    for twav, _ in trimmed_files:
        twav.unlink(missing_ok=True)

    # Distribute caption lines & per-word t0 proportional to phonetic weights inside spoken range
    captions = []
    for sc in scene_offsets:
        lines = sc["lines"]
        if not lines:
            continue
        sp_start = sc["islands"][0]["start"] if sc["islands"] else sc["start"]
        sp_end = sc["islands"][-1]["end"] if sc["islands"] else sc["end"]
        sp_dur = max(0.2, sp_end - sp_start)

        line_objs = []
        for raw_line in lines:
            toks = [t for t in raw_line.split() if t]
            weights = [phonetic_weight(t) for t in toks]
            line_objs.append((toks, weights, sum(weights)))
        tot_w = sum(x[2] for x in line_objs) or 1.0

        cur_t = sp_start
        for toks, weights, lw in line_objs:
            l_dur = sp_dur * (lw / tot_w)
            words_out = []
            w_cur = cur_t
            for tok, w in zip(toks, weights):
                hl = tok.startswith("[") and tok.endswith("]")
                clean = tok[1:-1] if hl else tok
                words_out.append({"text": clean, "hl": hl, "t0": round(w_cur, 3)})
                w_cur += (l_dur * 0.92) * (w / max(1.0, lw))
            captions.append({"start": round(cur_t, 3), "end": round(cur_t + l_dur, 3), "words": words_out})
            cur_t += l_dur

    out_caps = base_dir / spec.get("out_captions", "exact_word_captions.json")
    out_isl = base_dir / spec.get("out_islands", "speech_islands.json")
    out_caps.write_text(json.dumps(captions, ensure_ascii=False, indent=2), encoding="utf-8")
    out_isl.write_text(json.dumps({"total": total_dur, "scenes": scene_offsets}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Synced {len(captions)} caption chunks ({total_dur:.2f}s) -> {out_mp3.name}, {out_caps.name}, {out_isl.name}")


if __name__ == "__main__":
    main()
