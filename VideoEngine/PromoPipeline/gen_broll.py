# -*- coding: utf-8 -*-
"""Render all campaign B-roll scenes via the local ComfyUI engine.

Caller: launched directly in background by the assistant:
  python.exe D:\\SocialStudioAI\\Temp\\promo\\gen_broll.py
Reads:  <campaign>\\Scripts\\storyboard.json  (scenes, prompts, sampler settings)
Writes: <campaign>\\Assets\\Broll_Vertical\\<id>.mp4, Broll_Horizontal\\<id>.mp4,
        <campaign>\\Reports\\broll_settings.json, Temp\\promo\\broll_progress.log
Re-runnable: skips scenes whose output already exists and decodes correctly.
Engine: uses existing ComfyUI at 127.0.0.1:8188; if stopped, asks the Video Engine
panel (127.0.0.1:8189) to start it, so the panel keeps ownership.
"""
import io
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import av

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = Path(r"D:\SocialStudioAI")
CAMP = Path(os.environ.get("SOCIALSTUDIO_CAMPAIGN", str(ROOT / "GeneratedVideos" / "Drafts" / "Amazon_Storefront_Promotion")))
SB = json.loads((CAMP / "Scripts" / "storyboard.json").read_text(encoding="utf-8"))
SHARED_OUTPUT = Path(r"D:\Comfy-Desktop\ComfyUI-Shared\output")
COMFY = "http://127.0.0.1:8188"
PANEL = "http://127.0.0.1:8189"
LOG = ROOT / "Temp" / "promo" / "broll_progress.log"
SETTINGS_OUT = CAMP / "Reports" / "broll_settings.json"
LOG.parent.mkdir(parents=True, exist_ok=True)

MODELS = {
    "unet": "wan2.2_ti2v_5B_fp16.safetensors",
    "clip": "umt5_xxl_fp8_e4m3fn_scaled.safetensors",
    "vae": "wan2.2_vae.safetensors",
}
NEGATIVE = ("色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，"
            "JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，"
            "手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走")


def log(msg):
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def http_json(url, payload=None, timeout=30):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data,
                                 headers={"Content-Type": "application/json"} if data else {})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def engine_alive():
    try:
        http_json(COMFY + "/system_stats", timeout=4)
        return True
    except Exception:
        return False


def ensure_engine():
    if engine_alive():
        log("ComfyUI engine already running.")
        return
    log("Engine stopped - asking the Video Engine panel to start it...")
    try:
        http_json(PANEL + "/api/start-engine", payload={}, timeout=240)
    except Exception as e:
        log(f"Panel start request issue: {e}")
    for _ in range(60):
        if engine_alive():
            log("Engine is ready.")
            return
        time.sleep(3)
    raise RuntimeError("ComfyUI engine did not become ready.")


def build_prompt(text, width, height, length, seed, prefix):
    s = SB["sampler"]
    return {
        "37": {"class_type": "UNETLoader", "inputs": {"unet_name": MODELS["unet"], "weight_dtype": "default"}},
        "38": {"class_type": "CLIPLoader", "inputs": {"clip_name": MODELS["clip"], "type": "wan", "device": "default"}},
        "39": {"class_type": "VAELoader", "inputs": {"vae_name": MODELS["vae"]}},
        "48": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["37", 0], "shift": s["shift"]}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": text, "clip": ["38", 0]}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"text": NEGATIVE, "clip": ["38", 0]}},
        "55": {"class_type": "Wan22ImageToVideoLatent", "inputs": {
            "vae": ["39", 0], "width": width, "height": height, "length": length, "batch_size": 1}},
        "3": {"class_type": "KSampler", "inputs": {
            "model": ["48", 0], "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["55", 0],
            "seed": seed, "steps": s["steps"], "cfg": s["cfg"],
            "sampler_name": s["sampler_name"], "scheduler": s["scheduler"], "denoise": 1}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["39", 0]}},
        "57": {"class_type": "CreateVideo", "inputs": {
            "images": ["8", 0], "fps": s["fps"], "bit_depth": "auto", "color_space": "sRGB",
            "chroma_subsampling": "auto", "codec": "none"}},
        "58": {"class_type": "SaveVideo", "inputs": {
            "video": ["57", 0], "filename_prefix": prefix, "format": "auto", "codec": "auto"}},
    }


def verify(path, expected_frames):
    c = av.open(str(path))
    try:
        st = c.streams.video[0]
        n = sum(1 for _ in c.decode(video=0))
        return {"width": st.codec_context.width, "height": st.codec_context.height,
                "decoded_frames": n, "ok": n == expected_frames,
                "file_size_bytes": path.stat().st_size}
    finally:
        c.close()


def render_one(item, orient, idx, settings_record):
    fmt = SB["formats"][orient]
    dest_dir = CAMP / "Assets" / ("Broll_Vertical" if orient == "vertical" else "Broll_Horizontal")
    dest = dest_dir / f"{item['id']}.mp4"
    if dest.exists():
        try:
            v = verify(dest, item["frames"])
            if v["ok"]:
                log(f"SKIP {item['id']} [{orient}] - already rendered and verified.")
                return True
        except Exception:
            pass
        dest.rename(dest.with_suffix(".bad.mp4"))
    hint = " Vertical 9:16 composition." if orient == "vertical" else " Wide 16:9 composition."
    seed = SB["sampler"]["seed_base"] + idx * 100 + (0 if orient == "vertical" else 1)
    prefix = f"video/amazon_promo/{item['id']}_{orient}"
    prompt = build_prompt(item["prompt"] + hint, fmt["broll_width"], fmt["broll_height"],
                          item["frames"], seed, prefix)
    log(f"RENDER {item['id']} [{orient}] {fmt['broll_width']}x{fmt['broll_height']} "
        f"{item['frames']}f seed={seed}")
    started = time.time()
    resp = http_json(COMFY + "/prompt", {"prompt": prompt, "client_id": "promo-broll"})
    if "error" in resp:
        log(f"  REJECTED: {json.dumps(resp)[:800]}")
        settings_record.append({"id": item["id"], "orient": orient, "status": "rejected",
                                "error": resp, "seed": seed})
        return False
    pid = resp["prompt_id"]
    hist = None
    while time.time() - started < 1500:
        time.sleep(6)
        h = http_json(COMFY + f"/history/{pid}", timeout=15)
        if pid in h:
            hist = h[pid]
            break
    if hist is None:
        log("  TIMEOUT after 25 min.")
        settings_record.append({"id": item["id"], "orient": orient, "status": "timeout", "seed": seed})
        return False
    status = hist.get("status", {})
    if status.get("status_str") != "success":
        log(f"  ENGINE ERROR: {json.dumps(status)[:800]}")
        settings_record.append({"id": item["id"], "orient": orient, "status": "engine_error",
                                "detail": status, "seed": seed})
        return False
    saved = [it for out in hist.get("outputs", {}).values()
             for it in out.get("images", []) if isinstance(it, dict) and it.get("filename")]
    if not saved:
        log("  NO OUTPUT FILE.")
        settings_record.append({"id": item["id"], "orient": orient, "status": "no_output", "seed": seed})
        return False
    it = saved[0]
    src = SHARED_OUTPUT / it.get("subfolder", "") / it["filename"]
    v = verify(src, item["frames"])
    dest_dir.mkdir(parents=True, exist_ok=True)
    import shutil
    shutil.copy2(src, dest)
    v2 = verify(dest, item["frames"])
    elapsed = round(time.time() - started, 1)
    log(f"  DONE in {elapsed}s -> {dest.name} ({v2['decoded_frames']} frames verified)")
    settings_record.append({
        "id": item["id"], "orient": orient, "status": "completed",
        "prompt": item["prompt"] + hint, "negative_prompt": NEGATIVE,
        "width": fmt["broll_width"], "height": fmt["broll_height"],
        "frames": item["frames"], "fps": SB["sampler"]["fps"], "seed": seed,
        "sampler": SB["sampler"], "models": MODELS, "prompt_id": pid,
        "elapsed_seconds": elapsed, "verification": v2, "file": str(dest),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    })
    return True


def main():
    log("=== AMAZON PROMO B-ROLL PRODUCTION START ===")
    ensure_engine()
    record = []
    if SETTINGS_OUT.exists():
        try:
            record = json.loads(SETTINGS_OUT.read_text(encoding="utf-8"))
        except Exception:
            record = []
    ok = fail = 0
    for idx, item in enumerate(SB["broll"]):
        for orient in ("vertical", "horizontal"):
            try:
                if render_one(item, orient, idx, record):
                    ok += 1
                else:
                    fail += 1
            except Exception as e:
                log(f"  EXCEPTION {item['id']} [{orient}]: {e}")
                record.append({"id": item["id"], "orient": orient, "status": "exception", "error": str(e)})
                fail += 1
            SETTINGS_OUT.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"=== B-ROLL PRODUCTION FINISHED: {ok} ok, {fail} failed ===")


if __name__ == "__main__":
    main()