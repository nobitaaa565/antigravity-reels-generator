#!/usr/bin/env python3
"""
render_reel.py — Portable, zero-OOM 9:16 (1080x1920 @ 30fps) Reel MP4 Renderer.
Uses 2-worker 500-frame fresh-browser chunks + MJPEG pipe + FFmpeg audio mix.
Never use stderr=PIPE with FFmpeg; logs go to a file so renders never deadlock.
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FPS = 30
WIDTH, HEIGHT = 1080, 1920
CHUNK_FRAMES = 500
WORKERS = 2


def run_doctor() -> int:
    ffmpeg_ok = shutil.which("ffmpeg") is not None
    ffprobe_ok = shutil.which("ffprobe") is not None
    py_ok = sys.version_info >= (3, 9)
    try:
        import playwright  # noqa: F401
        pw_ok = True
    except ImportError:
        pw_ok = False
    try:
        import numpy  # noqa: F401
        np_ok = True
    except ImportError:
        np_ok = False
    env_ok = (ROOT / ".env").exists()

    print("=== Reel Production Studio Pre-Flight Check (--doctor) ===")
    print(f"  [{'OK' if py_ok else 'FAIL'}] Python >= 3.9 : {sys.version.split()[0]}")
    print(f"  [{'OK' if ffmpeg_ok else 'FAIL'}] ffmpeg on PATH : {shutil.which('ffmpeg') or 'NOT FOUND'}")
    print(f"  [{'OK' if ffprobe_ok else 'FAIL'}] ffprobe on PATH: {shutil.which('ffprobe') or 'NOT FOUND'}")
    print(f"  [{'OK' if pw_ok else 'FAIL'}] playwright     : {'Installed' if pw_ok else 'Missing (pip install -r requirements.txt && playwright install chromium)'}")
    print(f"  [{'OK' if np_ok else 'WARN'}] numpy          : {'Installed' if np_ok else 'Missing (needed for 10ms speech islands)'}")
    print(f"  [{'OK' if env_ok else 'WARN'}] .env file      : {'Found' if env_ok else 'Missing (copy .env.example to .env)'}")
    return 0 if (py_ok and ffmpeg_ok and ffprobe_ok and pw_ok) else 1


def _render_chunk(args):
    idx, html_path, f_start, f_end, chunk_mp4 = args
    from playwright.sync_api import sync_playwright

    t0 = time.time()
    log_path = str(chunk_mp4) + ".log"
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "-",
        "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        str(chunk_mp4),
    ]
    with open(log_path, "wb") as err_f:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=err_f)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
            page.goto(f"file://{html_path}", wait_until="networkidle")
            page.evaluate("document.body.classList.add('rec-mode')")
            page.wait_for_timeout(300)
            for f in range(f_start, f_end):
                t_sec = f / FPS
                page.evaluate(f"if (window.setTime) window.setTime({t_sec:.4f}); else if (window.render) {{ window.playing=false; window.curT={t_sec:.4f}; window.render({t_sec:.4f}); }}")
                proc.stdin.write(page.screenshot(type="jpeg", quality=95))
            browser.close()
        proc.stdin.close()
        ret = proc.wait()
    if ret != 0:
        err = Path(log_path).read_text(encoding="utf-8", errors="ignore")[-800:]
        raise RuntimeError(f"Chunk {idx} failed ({ret}): {err}")
    Path(log_path).unlink(missing_ok=True)
    print(f"  [Chunk {idx}] {f_end - f_start} frames done in {time.time() - t0:.1f}s", flush=True)
    return str(chunk_mp4)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 9:16 HTML Reel to 1080x1920 30fps MP4.")
    parser.add_argument("--doctor", action="store_true", help="Check Playwright, FFmpeg, and Python deps")
    parser.add_argument("--reel-dir", help="Path to reel folder containing index.html and vo_full.mp3 (or vo.mp3)")
    parser.add_argument("--out", help="Output MP4 path (default: <reel-dir>/<slug>-reel-9x16.mp4)")
    args = parser.parse_args()

    if args.doctor:
        sys.exit(run_doctor())

    if not args.reel_dir:
        parser.error("--reel-dir is required unless using --doctor")

    reel_dir = Path(args.reel_dir).resolve()
    html_path = reel_dir / "index.html"
    vo_path = reel_dir / ("vo_full.mp3" if (reel_dir / "vo_full.mp3").exists() else "vo.mp3")
    if not html_path.exists() or not vo_path.exists():
        sys.exit(f"ERROR: Need {html_path} and {vo_path}")

    out_mp4 = Path(args.out) if args.out else (reel_dir / f"{reel_dir.name}-reel-9x16.mp4")
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(vo_path)],
        text=True,
    ).strip())
    n_frames = math.ceil(dur * FPS)
    print(f"Rendering {reel_dir.name}: {dur:.2f}s ({n_frames} frames @ {FPS}fps) -> {out_mp4}", flush=True)

    # Mix VO + SFX_PLAN if present in index.html
    mix_wav = reel_dir / "_mix_audio_tmp.wav"
    html_txt = html_path.read_text(encoding="utf-8")
    m_sfx = re.search(r"const SFX_PLAN = (\[.*?\]);", html_txt, re.S)
    sfx_plan = json.loads(m_sfx.group(1)) if m_sfx else []
    inputs = ["-i", str(vo_path)]
    f_parts = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo[vo]"]
    labels = ["[vo]"]
    i = 1
    for s in sfx_plan:
        clip = ROOT / s["clip"].replace("../../", "")
        if not clip.exists():
            continue
        inputs += ["-i", str(clip)]
        ms = int(round(s["t"] * 1000))
        vol = s.get("vol", 0.16)
        f_parts.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[s{i}]")
        labels.append(f"[s{i}]")
        i += 1
    fc = ";".join(f_parts) + f";{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.95[out]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(mix_wav)], check=True)

    chunk_dir = reel_dir / "_render_chunks_tmp"
    chunk_dir.mkdir(exist_ok=True)
    jobs = []
    for idx, f0 in enumerate(range(0, n_frames, CHUNK_FRAMES), 1):
        jobs.append((idx, html_path, f0, min(n_frames, f0 + CHUNK_FRAMES), chunk_dir / f"chunk_{idx:03d}.mp4"))

    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        chunks = list(ex.map(_render_chunk, jobs))

    concat_txt = chunk_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{c}'" for c in chunks), encoding="utf-8")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-i", str(mix_wav),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(out_mp4),
    ], check=True)

    for p in chunk_dir.iterdir():
        p.unlink(missing_ok=True)
    chunk_dir.rmdir()
    mix_wav.unlink(missing_ok=True)
    print(f"DONE -> {out_mp4}")


if __name__ == "__main__":
    main()
