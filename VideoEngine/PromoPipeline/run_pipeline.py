# -*- coding: utf-8 -*-
"""One-command orchestrator for a complete Social Studio promo campaign.

Caller (user/assistant), with the ComfyUI venv Python:
  python.exe D:\\SocialStudioAI\\VideoEngine\\PromoPipeline\\run_pipeline.py --campaign "D:\\...\\Amazon_Storefront_Promotion"

Optional flags:
  --only images,voice,music,graphics,captions,broll,assemble   (comma-separated subset)

To omit the long GPU step, simply leave "broll" out of --only after scenes exist.

Every step logs to <campaign>\\Reports\\pipeline_<step>.log. Completed steps are
skipped only when their expected outputs exist; nothing is ever deleted or
overwritten in GeneratedVideos. The Video Engine panel owns the GPU engine.
"""
import argparse
import io
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

HERE = Path(__file__).resolve().parent
ROOT = Path(r"D:\SocialStudioAI")
PY = r"D:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe"
DEFAULT_CAMPAIGN = ROOT / "GeneratedVideos" / "Drafts" / "Amazon_Storefront_Promotion"

STEPS = ["images", "voice", "music", "graphics", "captions", "broll", "assemble"]
SCRIPTS = {
    "voice": "gen_voiceover.py", "music": "gen_music.py", "graphics": "gen_graphics.py",
    "captions": "gen_captions.py", "broll": "gen_broll.py", "assemble": "assemble.py",
}


def log(msg):
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)


def run_step(name, campaign):
    script = HERE / SCRIPTS[name]
    env = dict(os.environ, SOCIALSTUDIO_CAMPAIGN=str(campaign))
    logfile = campaign / "Reports" / f"pipeline_{name}.log"
    logfile.parent.mkdir(parents=True, exist_ok=True)
    log(f"STEP {name}: {script.name}")
    with logfile.open("a", encoding="utf-8") as f:
        f.write(f"\n=== {datetime.now().isoformat()} ===\n")
        p = subprocess.run([PY, str(script)], cwd=str(HERE), env=env,
                           stdout=f, stderr=subprocess.STDOUT, timeout=14400)
    if p.returncode != 0:
        tail = "".join(logfile.read_text(encoding="utf-8").splitlines(keepends=True)[-25:])
        raise RuntimeError(f"Step {name} failed (exit {p.returncode}). Last log lines:\n{tail}")
    log(f"STEP {name}: OK (log: {logfile.name})")


def step_images(campaign):
    research = campaign / "Reports" / "product_research.json"
    if not research.exists():
        raise FileNotFoundError(f"Missing {research} - add verified product research first.")
    data = json.loads(research.read_text(encoding="utf-8"))
    dest_dir = campaign / "Assets" / "ProductImages"
    dest_dir.mkdir(parents=True, exist_ok=True)
    import urllib.request
    for p in data["selected_products"]:
        dest = dest_dir / f"{p['slug']}.jpg"
        if dest.exists() and dest.stat().st_size > 10000:
            continue
        log(f"Downloading official image: {p['slug']}")
        urllib.request.urlretrieve(p["image_source"], str(dest))
    log("STEP images: OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", default=str(DEFAULT_CAMPAIGN))
    ap.add_argument("--only", default=None, help="comma-separated step names")
    args = ap.parse_args()
    campaign = Path(args.campaign).resolve()
    if not campaign.is_dir():
        ap.error(f"Campaign folder not found: {campaign}")
    steps = [s.strip() for s in args.only.split(",")] if args.only else STEPS
    unknown = [s for s in steps if s not in STEPS]
    if unknown:
        ap.error(f"Unknown steps: {unknown}. Choose from {STEPS}")
    log(f"PIPELINE START — campaign: {campaign.name} — steps: {', '.join(steps)}")
    for name in steps:
        if name == "images":
            step_images(campaign)
        else:
            run_step(name, campaign)
    log("PIPELINE COMPLETE")


if __name__ == "__main__":
    main()