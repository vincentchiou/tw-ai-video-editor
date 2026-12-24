#!/usr/bin/env python3
"""
Deterministic verification gate for tw-ai-video-editor.
Checks SRT encoding, glossary forbidden terms, Traditional Chinese consistency,
and ffprobe video/audio stream compliance. Exits with non-zero on failure.
"""
import argparse
import json
import os
import subprocess
import sys


def verify_srt(
    srt_path: str,
    glossary_path: str | None = None,
    shorts_max_chars: int | None = None,
    require_opencc: bool = False,
) -> list[str]:
    errors: list[str] = []
    if not os.path.exists(srt_path):
        return [f"SRT file not found: {srt_path}"]

    with open(srt_path, "rb") as fb:
        raw = fb.read()
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append("SRT must be UTF-8 without BOM.")

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return [f"SRT is not valid UTF-8: {exc}"]

    if not text.strip():
        errors.append("SRT file is empty.")

    if glossary_path and os.path.exists(glossary_path):
        with open(glossary_path, "r", encoding="utf-8") as fg:
            glossary = json.load(fg)
        for bad in glossary.get("forbidden_terms", []):
            if bad in text:
                errors.append(f"Forbidden/uncorrected term found in SRT: '{bad}'")
        for wrong, right in glossary.get("replacements", {}).items():
            if wrong and wrong != right and wrong in text:
                errors.append(f"Glossary replacement missed in SRT: '{wrong}' -> should be '{right}'")

    if shorts_max_chars is not None:
        import re
        for idx, line in enumerate(text.splitlines(), 1):
            s = line.strip()
            if not s or s.isdigit() or "-->" in s:
                continue
            for seg in s.split("\\N"):
                cjk_count = len(re.findall(r"[\u4e00-\u9fff]", seg))
                if cjk_count > shorts_max_chars:
                    errors.append(
                        f"Shorts line {idx} has {cjk_count} CJK chars (> {shorts_max_chars}): '{seg}'"
                    )

    try:
        import opencc
        # Use s2tw (character-level TW standard) to check for residual Simplified Chinese
        # without re-triggering s2twp phrase expansion or s2t variant glyphs (e.g. 群->羣).
        cc = opencc.OpenCC("s2tw")
        converted = cc.convert(text)
        if converted != text:
            # Find first differing line for diagnostics
            for idx, (a, b) in enumerate(zip(text.splitlines(), converted.splitlines()), 1):
                if a != b:
                    errors.append(
                        f"Simplified Chinese character detected at line {idx}: '{a}' -> expected '{b}'"
                    )
                    break
    except ImportError:
        msg = "WARNING: opencc not installed; Simplified Chinese check skipped."
        if require_opencc:
            errors.append(msg)
        else:
            print(msg, file=sys.stderr)

    return errors


def verify_video(video_path: str, check_silence: bool = False, max_silence_sec: float = 1.5) -> list[str]:
    errors: list[str] = []
    if not os.path.exists(video_path):
        return [f"Video file not found: {video_path}"]

    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-show_entries", "stream=codec_type,codec_name,width,height,pix_fmt,sample_rate,channels",
        "-of", "json", video_path
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if res.returncode != 0:
        return [f"ffprobe failed for {video_path}: {res.stderr.strip()}"]

    data = json.loads(res.stdout)
    streams = data.get("streams", [])
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]

    if not v_streams:
        errors.append("Missing video stream.")
    else:
        vs = v_streams[0]
        if vs.get("pix_fmt") != "yuv420p":
            errors.append(f"Video pix_fmt is '{vs.get('pix_fmt')}', expected 'yuv420p'.")

    if not a_streams:
        errors.append("Missing audio stream (required for safe concat).")
    else:
        aus = a_streams[0]
        if str(aus.get("sample_rate")) != "48000":
            errors.append(f"Audio sample_rate is '{aus.get('sample_rate')}', expected '48000'.")
        if int(aus.get("channels", 0)) != 2:
            errors.append(f"Audio channels is '{aus.get('channels')}', expected 2 (stereo).")

    dur = float(data.get("format", {}).get("duration", 0))
    if dur <= 0:
        errors.append("Video duration is <= 0.")

    if check_silence:
        import re
        s_cmd = [
            "ffmpeg", "-nostdin", "-hide_banner", "-i", video_path,
            "-af", f"silencedetect=noise=-34dB:d={max_silence_sec}",
            "-f", "null", "-"
        ]
        s_res = subprocess.run(s_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        long_silences = [float(m) for m in re.findall(r"silence_duration:\s*([\d.]+)", s_res.stderr)]
        if long_silences:
            errors.append(
                f"Detected {len(long_silences)} residual silence segment(s) >= {max_silence_sec}s "
                f"(total {sum(long_silences):.1f}s, max {max(long_silences):.1f}s)."
            )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify SRT and/or Video for tw-ai-video-editor")
    parser.add_argument("--srt", help="Path to SRT file")
    parser.add_argument("--video", help="Path to MP4 video file")
    parser.add_argument("--check-silence", action="store_true", help="Fail if residual silence >= 1.5s is detected")
    parser.add_argument("--shorts-max-chars", type=int, help="Enforce max CJK chars per line (e.g. 14 for Shorts)")
    parser.add_argument("--require-opencc", action="store_true", help="Fail instead of warn if opencc is missing")
    parser.add_argument(
        "--glossary",
        default=os.path.join(os.path.dirname(__file__), "..", "references", "glossary_tw.json"),
        help="Path to glossary_tw.json",
    )
    args = parser.parse_args()

    if not args.srt and not args.video:
        parser.error("Provide at least --srt or --video")

    all_errors: list[str] = []
    if args.srt:
        all_errors.extend(
            verify_srt(
                args.srt,
                args.glossary,
                shorts_max_chars=args.shorts_max_chars,
                require_opencc=args.require_opencc,
            )
        )
    if args.video:
        all_errors.extend(verify_video(args.video, check_silence=args.check_silence))

    if all_errors:
        print("VERIFICATION FAILED:")
        for e in all_errors:
            print(f"  - {e}")
        return 1

    print("VERIFICATION PASSED: All checks green.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
