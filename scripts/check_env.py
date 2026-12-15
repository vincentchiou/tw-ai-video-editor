#!/usr/bin/env python3
"""
Setup & environment profiler inspired by cursor/plugins/pstack.
Detects working hardware encoders, ASR engines, TTS, and Traditional Chinese fonts,
caching the result to work/env_profile.json so subsequent runs skip probing.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys


PROFILE_VERSION = 2
VIDEO_ENCODER_OPTIONS = {
    "h264_qsv": ["-preset", "medium", "-global_quality", "20", "-pix_fmt", "nv12"],
    "h264_nvenc": ["-preset", "p4", "-cq", "20", "-pix_fmt", "yuv420p"],
    "libx264": ["-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p"],
}


def select_video_encoder(ffmpeg_path: str) -> str:
    for encoder in ("h264_qsv", "h264_nvenc"):
        command = [
            ffmpeg_path, "-nostdin", "-hide_banner", "-v", "error",
            "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30",
            "-frames:v", "12", "-c:v", encoder, *VIDEO_ENCODER_OPTIONS[encoder],
            "-f", "null", "-",
        ]
        try:
            result = subprocess.run(command, capture_output=True, timeout=15)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if result.returncode == 0:
            return encoder
    return "libx264"


def probe_env() -> dict:
    ffmpeg_path = shutil.which("ffmpeg")
    encoder = select_video_encoder(ffmpeg_path) if ffmpeg_path else "libx264"
    profile = {
        "profile_version": PROFILE_VERSION,
        "ffmpeg": ffmpeg_path is not None,
        "ffprobe": shutil.which("ffprobe") is not None,
        "video_encoder": encoder,
        "video_encoder_args": ["-c:v", encoder, *VIDEO_ENCODER_OPTIONS[encoder]],
        "cuda": False,
        "asr_engine": None,
        "tts_engine": "windows_sapi",
        "tw_fonts": [],
    }

    # Check CUDA
    try:
        import torch
        profile["cuda"] = bool(torch.cuda.is_available())
    except ImportError:
        pass

    # Check ASR priority: faster_whisper -> openai-whisper
    for pkg in ("faster_whisper", "whisper"):
        try:
            __import__(pkg)
            profile["asr_engine"] = pkg
            break
        except ImportError:
            continue

    # Check edge-tts
    try:
        __import__("edge_tts")
        profile["tts_engine"] = "edge_tts+sapi_fallback"
    except ImportError:
        pass

    # Check common TW fonts on Windows
    font_candidates = [
        r"C:\Windows\Fonts\msjhbd.ttc",
        r"C:\Windows\Fonts\msjh.ttc",
        r"C:\Windows\Fonts\kaiu.ttf",
        r"C:\Windows\Fonts\NotoSansTC-Bold.otf",
    ]
    profile["tw_fonts"] = [f for f in font_candidates if os.path.exists(f)]
    return profile


def main() -> int:
    parser = argparse.ArgumentParser(description="Probe and cache video editing environment profile")
    parser.add_argument("--out", default="work/env_profile.json", help="Output JSON path")
    parser.add_argument("--refresh", action="store_true", help="Force re-probe even if cache exists")
    args = parser.parse_args()

    if not args.refresh and os.path.exists(args.out):
        with open(args.out, "r", encoding="utf-8") as f:
            cached = json.load(f)
        if cached.get("profile_version") == PROFILE_VERSION:
            print(f"Loaded cached env_profile from {args.out}:")
            print(json.dumps(cached, ensure_ascii=False, indent=2))
            return 0

    profile = probe_env()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)
    print(f"Saved env_profile to {args.out}:")
    print(json.dumps(profile, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
