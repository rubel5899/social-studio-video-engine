# -*- coding: utf-8 -*-
"""Generate all campaign narration lines with local Kokoro TTS (free, on-device).

Caller: run directly by the assistant after pip install kokoro-onnx completes:
  python.exe D:\\SocialStudioAI\\Temp\\promo\\gen_voiceover.py
Reads:  <campaign>\\Scripts\\storyboard.json  ("narration" list, "voice" settings)
        D:\\SocialStudioAI\\Models\\kokoro\\kokoro-v1.0.onnx + voices-v1.0.bin
Writes: <campaign>\\Audio\\Voiceover\\<id>.wav (24 kHz mono) and
        <campaign>\\Reports\\voiceover_settings.json (text, voice, durations)
Re-runnable: skips lines whose wav already exists.
"""
import io
import json
import os
import sys
import wave
from pathlib import Path

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = Path(r"D:\SocialStudioAI")
CAMP = Path(os.environ.get("SOCIALSTUDIO_CAMPAIGN", str(ROOT / "GeneratedVideos" / "Drafts" / "Amazon_Storefront_Promotion")))
SB = json.loads((CAMP / "Scripts" / "storyboard.json").read_text(encoding="utf-8"))
OUT_DIR = CAMP / "Audio" / "Voiceover"
OUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT = CAMP / "Reports" / "voiceover_settings.json"


def main():
    from kokoro_onnx import Kokoro

    v = SB["voice"]
    print("Loading Kokoro model...", flush=True)
    kokoro = Kokoro(v["model"], v["voices"])
    record = []
    for line in SB["narration"]:
        dest = OUT_DIR / f"{line['id']}.wav"
        if dest.exists():
            with wave.open(str(dest), "rb") as w:
                dur = w.getnframes() / w.getframerate()
            print(f"SKIP {line['id']} ({dur:.2f}s already exists)", flush=True)
            record.append({"id": line["id"], "text": line["text"], "start": line["start"],
                           "duration": round(dur, 3), "file": str(dest), "voice": v["voice"]})
            continue
        speed = line.get("speed", v["speed"])
        samples, sr = kokoro.create(line["text"], voice=v["voice"], speed=speed, lang=v["lang"])
        pcm = np.clip(samples, -1.0, 1.0)
        pcm16 = (pcm * 32767).astype(np.int16)
        with wave.open(str(dest), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(pcm16.tobytes())
        dur = len(pcm16) / sr
        print(f"OK {line['id']}: {dur:.2f}s -> {dest.name}", flush=True)
        record.append({"id": line["id"], "text": line["text"], "start": line["start"],
                       "duration": round(dur, 3), "sample_rate": sr,
                       "file": str(dest), "voice": v["voice"], "speed": v["speed"]})
    REPORT.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    # Check narration fits its scene windows
    scenes = {s["id"]: s for s in SB["scenes"]}
    problems = []
    for r in record:
        line = next(n for n in SB["narration"] if n["id"] == r["id"])
        sc = scenes[line["scene"]]
        end = r["start"] + r["duration"]
        if end > sc["start"] + sc["dur"] + 0.25:
            problems.append(f"{r['id']} ends at {end:.2f}s but scene {sc['id']} ends at {sc['start']+sc['dur']:.2f}s")
    if problems:
        print("TIMING WARNINGS:", *problems, sep="\n  ", flush=True)
    else:
        print("All narration fits inside its scene windows.", flush=True)
    print("VOICEOVER DONE", flush=True)


if __name__ == "__main__":
    main()