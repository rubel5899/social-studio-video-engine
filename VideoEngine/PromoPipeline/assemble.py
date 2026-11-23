# -*- coding: utf-8 -*-
"""Assemble the promo into vertical and horizontal H.264/AAC MP4 drafts.

Caller: run directly by the assistant with the ComfyUI venv Python AFTER gen_broll.py finishes.
Reads:  Assets/Broll_*/<id>.mp4, Assets/ProductImages/*.jpg, Assets/Storefront*/PNG,
        Assets/Endcard_*.png, Audio/Voiceover/*.wav, Audio/Music/ambient_bed.wav,
        Scripts/storyboard.json, Reports/voiceover_settings.json.
Writes: <campaign>/Amazon_Storefront_Promotion_{Vertical|Horizontal}_NNN.mp4,
        Reports/assembly_report.json, Temp/promo/overlays_*.ass (intermediate).
Never overwrites an existing numbered export.
"""
import io
import json
import os
import subprocess
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = Path(r"D:\SocialStudioAI")
CAMP = Path(os.environ.get("SOCIALSTUDIO_CAMPAIGN", str(ROOT / "GeneratedVideos" / "Drafts" / "Amazon_Storefront_Promotion")))
TMP = ROOT / "Temp" / "promo" / "assembled"
TMP.mkdir(parents=True, exist_ok=True)
FFMPEG = r"D:\FFmpeg\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe"
FFPROBE = r"D:\FFmpeg\ffmpeg-9.0.2-essentials_build\bin\ffprobe.exe"
SB = json.loads((CAMP / "Scripts" / "storyboard.json").read_text(encoding="utf-8"))
VO = json.loads((CAMP / "Reports" / "voiceover_settings.json").read_text(encoding="utf-8"))
DISC = SB["disclosure"]
URL = SB["storefront_short"]

DISPLAY_FIX = {" P FAS ": " PFAS ", "Astro A I's": "AstroAI's"}


def display(text):
    for a, b in DISPLAY_FIX.items():
        text = text.replace(a, b)
    return text


def run(cmd, label, timeout=900, cwd=None):
    print(f"[{label}] " + " ".join(str(c) for c in cmd[:5]) + " ...", flush=True)
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, timeout=timeout, cwd=cwd)
    if p.returncode != 0:
        print((p.stderr or "")[-4000:], flush=True)
        raise RuntimeError(f"{label} failed with exit code {p.returncode}")
    return p


def tstamp(s):
    m, sec = divmod(s, 60)
    return f"0:{int(m):02d}:{sec:05.2f}"


def enc_args():
    return ["-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", "30", "-g", "60"]


def segment_broll(src, dest, w, h, dur):
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
          f"fps=30,trim=duration={dur},setpts=PTS-STARTPTS,"
          f"unsharp=5:5:0.32:5:5:0.0,eq=contrast=1.03:saturation=1.05,format=yuv420p")
    run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-vf", vf, "-an",
         *enc_args(), "-t", dur, dest], f"broll {src.stem}")


def segment_product(src, dest, w, h, dur, orient):
    fg_w, fg_h = (900, 900) if orient == "vertical" else (820, 820)
    x = (w - fg_w) // 2 if orient == "vertical" else 150
    y = 430 if orient == "vertical" else 130
    graph = (
        f"[0:v]scale={int(w*1.12)}:{int(h*1.12)}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},gblur=sigma=26,eq=brightness=-0.14:saturation=0.55[bg];"
        f"[0:v]scale={fg_w}:{fg_h}:force_original_aspect_ratio=decrease[fg];"
        f"[bg][fg]overlay={x}:{y},"
        f"zoompan=z='1+0.055*on/{int(dur*30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d=1:s={w}x{h}:fps=30,format=yuv420p[out]"
    )
    run([FFMPEG, "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", src,
         "-filter_complex", graph, "-map", "[out]", "-an", *enc_args(), "-t", dur, dest],
        f"product {src.stem}")


def segment_image(src, dest, w, h, dur, mode):
    frames = int(dur * 30)
    if mode == "storefront" and w > h:
        vf = (f"scale=1920:-1,crop=1920:1080:0:0,"
              f"zoompan=z='1+0.035*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
              f"d=1:s={w}x{h}:fps=30,eq=brightness=-0.10,format=yuv420p")
    else:
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
              f"zoompan=z='1+0.03*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
              f"d=1:s={w}x{h}:fps=30,format=yuv420p")
    run([FFMPEG, "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", src,
         "-vf", vf, "-an", *enc_args(), "-t", dur, dest], f"image {mode}")


def build_segments(orient):
    w = SB["formats"][orient]["width"]
    h = SB["formats"][orient]["height"]
    bdir = CAMP / "Assets" / ("Broll_Vertical" if orient == "vertical" else "Broll_Horizontal")
    sdir = TMP / orient
    sdir.mkdir(parents=True, exist_ok=True)
    segs = []

    def one(name, src, dur, kind):
        dest = sdir / f"{name}.mp4"
        if not dest.exists():
            if kind == "broll":
                segment_broll(src, dest, w, h, dur)
            elif kind == "product":
                segment_product(src, dest, w, h, dur, orient)
            else:
                segment_image(src, dest, w, h, dur, kind)
        segs.append((name, dest, dur))

    # Scene 1 (5s)
    one("s1", bdir / "a_kitchen_morning.mp4", 5.0, "broll")
    # Scene 2 (10s)
    one("s2a", bdir / "b_desk_gadgets.mp4", 5.0, "broll")
    one("s2b", bdir / "c_food_plating.mp4", 5.0, "broll")
    # Scene 3 (5 x 4s)
    for i, item in enumerate(SB["scenes"][2]["items"], 1):
        one(f"s3_{i}", CAMP / "Assets" / "ProductImages" / f"{item['slug']}.jpg", 4.0, "product")
    # Scene 4 (12s)
    one("s4a", bdir / "d_living_room.mp4", 4.0, "broll")
    one("s4b", bdir / "e_coastal_road.mp4", 4.0, "broll")
    one("s4c", bdir / "f_kitchen_shelf.mp4", 4.0, "broll")
    # Scene 5 (9s)
    shot = (CAMP / "Assets" / "Storefront_Vertical.png" if orient == "vertical"
            else CAMP / "Assets" / "Storefront" / "storefront_top.png")
    one("s5", shot, 9.0, "storefront")
    # Scene 6 (4s)
    one("s6", CAMP / "Assets" / ("Endcard_Vertical.png" if orient == "vertical"
                                 else "Endcard_Horizontal.png"), 4.0, "endcard")
    total = sum(d for _, _, d in segs)
    assert abs(total - 60.0) < 0.01, f"timeline is {total}s, expected 60s"
    return segs, w, h


def concat(segs, orient):
    listing = TMP / orient / "concat.txt"
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for _, p, _ in segs), encoding="utf-8")
    master = TMP / orient / "master.mp4"
    run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listing,
         "-c", "copy", "-an", master], f"concat {orient}")
    return master


def ass_escape(text):
    # Keep intentional ASS override codes (e.g. \N for a line break) intact.
    return text.replace("{", "\\{").replace("}", "\\}")


def build_ass(orient, w, h):
    vertical = orient == "vertical"
    styles = [
        ("Caption", 46 if vertical else 42, "&H00FFFFFF", "&H90000000", -1, 3, 2, 2),
        ("Title", 76 if vertical else 86, "&H00E8F4FA", "&H00000000", -1, 1, 3, 0),
        ("ProductName", 52 if vertical else 60, "&H00E8F4FA", "&H00000000", -1, 1, 3, 0),
        ("ProductBenefit", 33 if vertical else 38, "&H0070BAE8", "&H90000000", 0, 3, 2, 0),
        ("Chip", 38 if vertical else 44, "&H00FFFFFF", "&H90000000", -1, 3, 2, 0),
        ("Cta", 62 if vertical else 72, "&H00E8F4FA", "&H00000000", -1, 1, 3, 0),
        ("Url", 40 if vertical else 46, "&H0070BAE8", "&H90000000", 0, 3, 2, 0),
        ("Small", 25 if vertical else 27, "&H00DCD2C8", "&H90000000", 0, 3, 1, 0),
    ]
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}",
        "WrapStyle: 0", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    ]
    for name, size, col, back, bold, border, outline, shadow in styles:
        lines.append(f"Style: {name},Arial,{size},{col},&H000000FF,&H00000000,{back},"
                     f"{bold},0,0,0,100,100,0,0,{border},{outline},{shadow},5,20,20,20,1")
    lines += ["", "[Events]",
              "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]

    def dl(start, end, style, text, pos, fad="200,200"):
        lines.append(f"Dialogue: 0,{tstamp(start)},{tstamp(end)},{style},,0,0,0,,"
                     f"{{\\fad({fad})\\pos({pos})}}{ass_escape(text)}")

    cx = w // 2
    dl(0.2, 4.9, "Title", "DISCOVER SOMETHING\\N WORTH HAVING",
       f"{cx},{260 if vertical else 250}", "450,400")
    for i, item in enumerate(SB["scenes"][2]["items"]):
        st, en = 15.0 + i * 4, 19.0 + i * 4
        if vertical:
            dl(st + 0.1, en - 0.1, "ProductName", item["name"], f"{cx},1320")
            dl(st + 0.1, en - 0.1, "ProductBenefit", item["benefit"], f"{cx},1425")
        else:
            dl(st + 0.1, en - 0.1, "ProductName", item["name"], "1420,400")
            dl(st + 0.1, en - 0.1, "ProductBenefit", item["benefit"], "1420,510")
    chips = SB["scenes"][3]["overlay"]["text"]
    dl(35.3, 46.8, "Chip", "   ".join(chips), f"{cx},{300 if vertical else 280}", "400,350")
    cta = SB["scenes"][4]["overlay"]
    dl(47.3, 55.8, "Cta", cta["text"], f"{cx},{330 if vertical else 290}", "400,400")
    dl(47.3, 55.8, "Url", URL, f"{cx},{450 if vertical else 400}", "400,400")
    dl(15.0, 56.0, "Small", DISC, f"{cx},{1870 if vertical else 1045}", "500,500")
    for r in VO:
        text = display(r["text"])
        st = r["start"]
        en = min(st + r["duration"] + 0.12, 59.8)
        dl(st, en, "Caption", text, f"{cx},{1710 if vertical else 930}", "160,160")
    path = TMP / orient / f"overlays_{orient}.ass"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def burn(master, orient, w, h, ass):
    dest = TMP / orient / "subtitled.mp4"
    vf = f"ass={ass.name}"
    run([FFMPEG, "-y", "-loglevel", "error", "-i", master.name, "-vf", vf,
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         "-an", dest], f"burn overlays {orient}", timeout=1200, cwd=TMP / orient)
    return dest


def mix_audio(video, orient):
    dest = TMP / orient / "with_audio.mp4"
    inputs = [video]
    filt, labels = [], []
    for i, r in enumerate(VO, 1):
        inputs.append(Path(r["file"]))
        delay = int(round(r["start"] * 1000))
        filt.append(f"[{i}:a]adelay={delay}|{delay},volume=1.0[a{i}]")
        labels.append(f"[a{i}]")
    mi = len(inputs)
    inputs.append(CAMP / "Audio" / "Music" / "ambient_bed.wav")
    filt.append(f"[{mi}:a]volume=0.13[music]")
    labels.append("[music]")
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0,"
                "acompressor=threshold=-12dB:ratio=2:attack=10:release=200,"
                "alimiter=limit=0.95,aresample=48000[a]")
    cmd = [FFMPEG, "-y", "-loglevel", "error"]
    for inp in inputs:
        cmd += ["-i", inp]
    cmd += ["-filter_complex", ";".join(filt), "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart", "-t", "60", dest]
    run(cmd, f"audio mix {orient}")
    return dest


def next_name(orient):
    n = 1
    while True:
        p = CAMP / f"Amazon_Storefront_Promotion_{orient.capitalize()}_{n:03d}.mp4"
        if not p.exists():
            return p
        n += 1


def probe(path):
    p = subprocess.run([FFPROBE, "-v", "error", "-show_entries",
                        "format=duration:stream=index,codec_type,codec_name,width,height,r_frame_rate,nb_frames",
                        "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)


def main():
    report = {}
    for orient in ("vertical", "horizontal"):
        print(f"\n=== ASSEMBLING {orient.upper()} ===", flush=True)
        segs, w, h = build_segments(orient)
        print(f"Segments: {len(segs)}, total 60.0s", flush=True)
        master = concat(segs, orient)
        ass = build_ass(orient, w, h)
        burned = burn(master, orient, w, h, ass)
        with_audio = mix_audio(burned, orient)
        final = next_name(orient)
        with_audio.replace(final)
        info = probe(final)
        report[orient] = {"file": str(final), "size_bytes": final.stat().st_size,
                          "resolution": f"{w}x{h}", "probe": info,
                          "segments": [n for n, _, _ in segs]}
        print(f"EXPORTED {final.name} ({final.stat().st_size} bytes)", flush=True)
    (CAMP / "Reports" / "assembly_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nAssembly complete.", flush=True)


if __name__ == "__main__":
    main()