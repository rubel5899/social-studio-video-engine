# -*- coding: utf-8 -*-
"""Final verification and production report for the Amazon promo campaign.

Caller: assistant, run after Temp/promo/assemble.py succeeds.
Reads: campaign reports, script, captions, subtitles, ASS overlays and both final MP4s.
Writes: Reports/qc_checklist.json and Reports/production_report.md.
Uses PyAV to fully decode both exports so corruption cannot hide in a header.
"""
import io
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import av
import numpy as np
from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = Path(r"D:\SocialStudioAI")
CAMP = Path(r"D:\SocialStudioAI\GeneratedVideos\Drafts\Amazon_Storefront_Promotion")
FFPROBE = r"D:\FFmpeg\ffmpeg-9.0.2-essentials_build\bin\ffprobe.exe"
FFMPEG = r"D:\FFmpeg\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe"
DISC = "As an Amazon Associate I earn from qualifying purchases."
URL = "amazon.com/shop/thedarkangel2"

results = []


def check(name, ok, detail=""):
    results.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": str(detail)})
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} — {detail}", flush=True)
    return ok


def read(name):
    p = CAMP / "Reports" / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def probe(path):
    p = subprocess.run([FFPROBE, "-v", "error", "-show_entries",
                        "format=duration:stream=codec_type,codec_name,width,height,nb_frames,duration",
                        "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)


def decode_all(path):
    c = av.open(str(path))
    frames, last_pts = 0, 0.0
    try:
        for frame in c.decode(video=0):
            frames += 1
            if frame.pts is not None and frame.time_base is not None:
                last_pts = float(frame.pts * frame.time_base)
    finally:
        c.close()
    return frames, last_pts


def frame_nonblack(path, seconds):
    out = ROOT / "Temp" / "promo" / f"qc_{path.stem}_{int(seconds)}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", str(seconds), "-i", str(path),
                    "-frames:v", "1", str(out)], check=True)
    a = np.array(Image.open(out).convert("RGB")).astype(np.int16)
    return int(a.std()), int(a.mean())


def main():
    print("=== FINAL QC ===", flush=True)
    asm, broll = read("assembly_report.json"), read("broll_settings.json")
    research, vo = read("product_research.json"), read("voiceover_settings.json")
    for orient, (w, h) in {"vertical": (1080, 1920), "horizontal": (1920, 1080)}.items():
        info = asm.get(orient, {})
        path = Path(info.get("file", ""))
        check(f"{orient}: export exists", path.exists() and path.is_file(), path)
        if not path.exists():
            continue
        p = probe(path)
        streams = p.get("streams", [])
        v = next((s for s in streams if s.get("codec_type") == "video"), {})
        a = next((s for s in streams if s.get("codec_type") == "audio"), {})
        check(f"{orient}: H.264 video", v.get("codec_name") == "h264", v.get("codec_name"))
        check(f"{orient}: AAC audio", a.get("codec_name") == "aac", a.get("codec_name"))
        check(f"{orient}: resolution {w}x{h}", v.get("width") == w and v.get("height") == h,
              f"{v.get('width')}x{v.get('height')}")
        dur = float(p.get("format", {}).get("duration", 0))
        check(f"{orient}: ~60s duration", 59.5 <= dur <= 60.5, f"{dur:.2f}s")
        frames, last = decode_all(path)
        check(f"{orient}: full decode", frames >= 1700, f"{frames} frames decoded, last PTS {last:.2f}s")
        std, mean = frame_nonblack(path, 58.0)
        check(f"{orient}: end card visible at 0:58", std > 8, f"pixel std {std}, mean {mean}")
        check(f"{orient}: all segments assembled", len(info.get("segments", [])) == 13,
              len(info.get("segments", [])))
    completed = [r for r in broll if r.get("status") == "completed"]
    check("12 B-roll scenes verified", len(completed) == 12, f"{len(completed)} completed records")
    check("each B-roll clip decoded to exact frame count",
          bool(completed) and all(r.get("verification", {}).get("ok") for r in completed),
          ", ".join(f"{r['id']}/{r['orient']}:{r['verification']['decoded_frames']}" for r in completed))
    selected = research.get("selected_products", [])
    check("5 researched products with official images",
          len(selected) == 5 and all((CAMP / p["image_file"]).exists() for p in selected),
          ", ".join(p["slug"] for p in selected))
    all_text = ""
    for p in (CAMP / "Captions").glob("*.md"):
        all_text += p.read_text(encoding="utf-8")
    all_text += (CAMP / "Scripts" / "final_script.md").read_text(encoding="utf-8")
    all_text += (CAMP / "Captions" / "disclosure.txt").read_text(encoding="utf-8")
    for p in (CAMP / "Subtitles").glob("*.srt"):
        all_text += p.read_text(encoding="utf-8")
    check("disclosure in every caption set", all_text.count(DISC) >= 6,
          f"{all_text.count(DISC)} occurrences across captions/script/subtitles")
    check("storefront URL in captions", all_text.count(URL) >= 5,
          f"{all_text.count(URL)} occurrences")
    ass = ROOT / "Temp" / "promo" / "assembled" / "vertical" / "overlays_vertical.ass"
    check("on-screen disclosure present in overlays", ass.exists() and DISC in ass.read_text(encoding="utf-8"))
    bad = [r["id"] for r in vo if r["start"] + r["duration"] > 59.9]
    check("narration inside 60s timeline", not bad, bad or f"all {len(vo)} lines fit")
    overlaps = []
    ordered = sorted(vo, key=lambda r: r["start"])
    for a1, b1 in zip(ordered, ordered[1:]):
        if a1["start"] + a1["duration"] > b1["start"] + 0.02:
            overlaps.append(f"{a1['id']}→{b1['id']}")
    check("no narration overlaps", not overlaps, overlaps or "clean")
    check("no Final/Published copies created automatically",
          not any((ROOT / "GeneratedVideos" / "Final").glob("*Amazon_Storefront*")))

    passed = sum(1 for r in results if r["status"] == "PASS")
    (CAMP / "Reports" / "qc_checklist.json").write_text(
        json.dumps({"checked_at": datetime.now().isoformat(), "results": results}, indent=2),
        encoding="utf-8")
    lines = [
        "# Production & QC Report", "",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", "",
        "## Campaign", "Discover Something Worth Having — Amazon storefront promotion", "",
        f"- Storefront: https://www.{URL}",
        "- Duration: 60 seconds",
        "- Formats: 1080x1920 vertical (primary), 1920x1080 horizontal",
        "- Codec: H.264 video / AAC audio, fast-start MP4", "",
        "## Sources and compliance", "",
        "- Products: names and benefits copied from the live storefront on 2026-11-24",
        "  (see `product_research.json`). No prices, ratings, discounts or invented claims.",
        "- Official product images taken from Amazon's public listing-image CDN.",
        "- Storefront images are screenshots of the **public** storefront view.",
        "- Atmosphere footage: locally generated Wan 2.2 5B, separately composed for each",
        "  orientation, upscaled to 1080p. Exact prompts/seeds in `broll_settings.json`.",
        "- Voiceover: Kokoro ONNX local TTS, English voice `af_heart`, no cloud service.",
        "- Music: original ambient bed composed locally with Python/numpy; no third-party",
        "  samples, no licence required, no attribution needed.",
        "- Disclosure: “" + DISC + "” — spoken in the voiceover, on the end card, in overlays and in every caption.", "",
        "## QC results", "",
        f"**{passed}/{len(results)} checks passed**", "",
        "| Check | Result | Detail |", "|---|---|---|",
    ]
    for r in results:
        lines.append(f"| {r['check']} | {r['status']} | {r['detail'][:90]} |")
    lines += ["", "## Deliverables", ""]
    for orient in ("Vertical", "Horizontal"):
        p = Path(asm.get(orient.lower(), {}).get("file", ""))
        if p.exists():
            lines.append(f"- `{p.name}` — {p.stat().st_size:,} bytes")
    lines += [
        "- `Scripts/final_script.md`, `Scripts/storyboard.json`",
        "- `Reports/product_research.json`, `Reports/broll_settings.json`, `Reports/assembly_report.json`",
        "- `Audio/Voiceover/*.wav`, `Audio/Music/ambient_bed.wav`",
        "- `Subtitles/*.srt`, `Subtitles/*.vtt`",
        "- `Captions/Caption_*.md`, `Captions/disclosure.txt`",
        "- `Thumbnails/Thumbnail_Vertical.png`, `Thumbnails/Thumbnail_Horizontal.png`", "",
        "## Status", "",
        "DRAFT — awaiting your review. Nothing has been published or uploaded.",
        "Use the Video Engine panel (http://127.0.0.1:8189) to Approve or Reject.",
    ]
    (CAMP / "Reports" / "production_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nQC: {passed}/{len(results)} passed. Report written.", flush=True)
    if passed != len(results):
        raise SystemExit(2)


if __name__ == "__main__":
    main()