# -*- coding: utf-8 -*-
r"""Social Studio Video Engine - simple local control panel.

Run via: D:\SocialStudioAI\Start Video Engine.bat
Serves a one-page control panel at http://127.0.0.1:8189 and drives the
existing ComfyUI installation at http://127.0.0.1:8188 as the generation
engine. Free, local-only, no new dependencies (uses ComfyUI's own Python).

Folders used (all under D:\SocialStudioAI):
  GeneratedVideos\Drafts | Final | Failed, Prompts, Reports\Generation_Logs
"""
import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import aiohttp
from aiohttp import web

def _env_path(name, default):
    v = os.environ.get(name, "").strip()
    return Path(v) if v else Path(default)


_FROZEN_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else None
ROOT = _env_path("SSVE_ROOT", (_FROZEN_DIR / "SocialStudioAI") if _FROZEN_DIR else r"D:\SocialStudioAI")
COMFY_BASE = os.environ.get("SSVE_COMFY_BASE", "http://127.0.0.1:8188")
COMFY_WS = os.environ.get("SSVE_COMFY_WS", "ws://127.0.0.1:8188/ws")
COMFY_PY = _env_path("SSVE_COMFY_PY", r"D:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe")
COMFY_MAIN = _env_path("SSVE_COMFY_MAIN", r"D:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\main.py")
COMFY_DIR = COMFY_MAIN.parent
MODEL_PATHS_YAML = Path(os.environ.get("SSVE_MODEL_PATHS_YAML") or (Path.home() / "AppData/Roaming/Comfy Desktop/instance-model-paths/inst-1795421402438.yaml"))
SHARED_INPUT = _env_path("SSVE_SHARED_INPUT", r"D:\Comfy-Desktop\ComfyUI-Shared\input")
SHARED_OUTPUT = _env_path("SSVE_SHARED_OUTPUT", r"D:\Comfy-Desktop\ComfyUI-Shared\output")

DRAFTS = ROOT / "GeneratedVideos" / "Drafts"
FINAL = ROOT / "GeneratedVideos" / "Final"
FAILED = ROOT / "GeneratedVideos" / "Failed"
PROMPTS = ROOT / "Prompts"
LOGS = ROOT / "Reports" / "Generation_Logs"
STATIC = Path(__file__).parent / "static"

for d in (DRAFTS, FINAL, FAILED, PROMPTS, LOGS, ROOT / "Temp"):
    d.mkdir(parents=True, exist_ok=True)

# Verified settings from Workflows\Wan22_5B_First_Test.json (validated 2026-11-23)
MODELS = {
    "unet": "wan2.2_ti2v_5B_fp16.safetensors",
    "clip": "umt5_xxl_fp8_e4m3fn_scaled.safetensors",
    "vae": "wan2.2_vae.safetensors",
}
NEGATIVE = ("色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，"
            "JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，"
            "手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走")
QUALITIES = {"480p": (832, 480), "720p": (1280, 720)}
LENGTHS = {33, 49, 65, 81, 97, 121}
FPS = 24
TITLE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_\- ]{0,79}$")

JOBS = {}          # job_id -> dict
COMFY_PROC = None  # only a process WE started; never touch someone else's


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def sanitize_title(raw):
    raw = (raw or "").strip()
    if not TITLE_RE.match(raw):
        raise ValueError("Title may only contain letters, numbers, spaces, _ and - (max 80 chars).")
    return re.sub(r"[ \-]+", "_", raw).strip("_")


def build_prompt(title, prompt_text, width, height, length, seed):
    return {
        "37": {"class_type": "UNETLoader", "inputs": {"unet_name": MODELS["unet"], "weight_dtype": "default"}},
        "38": {"class_type": "CLIPLoader", "inputs": {"clip_name": MODELS["clip"], "type": "wan", "device": "default"}},
        "39": {"class_type": "VAELoader", "inputs": {"vae_name": MODELS["vae"]}},
        "48": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["37", 0], "shift": 8}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt_text, "clip": ["38", 0]}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"text": NEGATIVE, "clip": ["38", 0]}},
        "55": {"class_type": "Wan22ImageToVideoLatent", "inputs": {
            "vae": ["39", 0], "width": width, "height": height, "length": length, "batch_size": 1}},
        "3": {"class_type": "KSampler", "inputs": {
            "model": ["48", 0], "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["55", 0],
            "seed": seed, "steps": 20, "cfg": 5, "sampler_name": "uni_pc", "scheduler": "simple", "denoise": 1}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["39", 0]}},
        "57": {"class_type": "CreateVideo", "inputs": {
            "images": ["8", 0], "fps": FPS, "bit_depth": "auto", "color_space": "sRGB",
            "chroma_subsampling": "auto", "codec": "none"}},
        "58": {"class_type": "SaveVideo", "inputs": {
            "video": ["57", 0], "filename_prefix": f"video/{title}", "format": "auto", "codec": "auto"}},
    }


async def comfy_alive(session):
    try:
        async with session.get(COMFY_BASE + "/system_stats", timeout=aiohttp.ClientTimeout(total=4)) as r:
            return r.status == 200
    except Exception:
        return False


async def start_comfy():
    """Start ComfyUI headless with the same settings Comfy Desktop uses."""
    global COMFY_PROC
    async with aiohttp.ClientSession() as s:
        if await comfy_alive(s):
            return {"started": False, "message": "ComfyUI engine is already running."}
    if not COMFY_PY.exists() or not COMFY_MAIN.exists():
        raise RuntimeError("ComfyUI installation not found at the expected path.")
    args = [str(COMFY_PY), str(COMFY_MAIN), "--listen", "127.0.0.1", "--port", "8188",
            "--extra-model-paths-config", str(MODEL_PATHS_YAML),
            "--input-directory", str(SHARED_INPUT), "--output-directory", str(SHARED_OUTPUT)]
    log_out = open(LOGS / "comfyui_server.log", "a", encoding="utf-8")
    COMFY_PROC = subprocess.Popen(args, cwd=str(COMFY_DIR), stdout=log_out,
                                  stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
    (ROOT / "Temp" / "comfy_server_pid.txt").write_text(str(COMFY_PROC.pid))
    async with aiohttp.ClientSession() as s:
        for _ in range(90):
            await asyncio.sleep(2)
            if await comfy_alive(s):
                return {"started": True, "message": "ComfyUI engine started.", "pid": COMFY_PROC.pid}
    raise RuntimeError("ComfyUI did not become ready within 3 minutes. See Reports\\Generation_Logs\\comfyui_server.log")


async def stop_comfy():
    """Stop ONLY the engine process this panel started."""
    global COMFY_PROC
    if COMFY_PROC is None:
        return {"stopped": False, "message": "This panel did not start the engine (it was already running). Left untouched."}
    COMFY_PROC.terminate()
    try:
        await asyncio.get_event_loop().run_in_executor(None, COMFY_PROC.wait, 15)
    except Exception:
        COMFY_PROC.kill()
    COMFY_PROC = None
    return {"stopped": True, "message": "Engine stopped."}


def verify_video(path):
    import av
    container = av.open(str(path))
    try:
        st = container.streams.video[0]
        info = {"codec": st.codec_context.name, "width": st.codec_context.width,
                "height": st.codec_context.height,
                "fps": float(st.average_rate) if st.average_rate else None}
        n = sum(1 for _ in container.decode(video=0))
        info["decoded_frames"] = n
        info["file_size_bytes"] = path.stat().st_size
        return info
    finally:
        container.close()


def next_number(title):
    nums = [int(m.group(1)) for p in DRAFTS.glob(f"{title}_*.mp4")
            if (m := re.match(rf"{re.escape(title)}_(\d+)\.mp4$", p.name))]
    nums += [int(m.group(1)) for p in FINAL.glob(f"{title}_*.mp4")
             if (m := re.match(rf"{re.escape(title)}_(\d+)\.mp4$", p.name))]
    return max(nums, default=0) + 1


async def run_job(job_id):
    job = JOBS[job_id]
    loop = asyncio.get_event_loop()
    try:
        async with aiohttp.ClientSession() as session:
            if not await comfy_alive(session):
                job["stage"] = "starting engine"
                await start_comfy()
            job["stage"] = "queuing"
            async with session.post(COMFY_BASE + "/prompt",
                                    json={"prompt": job["api_prompt"], "client_id": f"ssve-{job_id}"}) as r:
                resp = await r.json()
            if "error" in resp:
                job.update(status="failed", stage="rejected by engine", error=str(resp)[:2000])
                return
            pid = resp["prompt_id"]
            job["prompt_id"] = pid
            job["stage"] = "generating"
            started = time.time()
            done = False
            try:
                async with session.ws_connect(COMFY_WS + f"?clientId=ssve-{job_id}") as ws:
                    while time.time() - started < 3600 and not done:
                        try:
                            msg = await asyncio.wait_for(ws.receive(), timeout=60)
                        except asyncio.TimeoutError:
                            async with session.get(COMFY_BASE + f"/history/{pid}") as r:
                                if pid in await r.json():
                                    done = True
                            continue
                        if msg.type != aiohttp.WSMsgType.TEXT:
                            continue
                        d = json.loads(msg.data)
                        t, data = d.get("type"), d.get("data", {})
                        if t == "progress":
                            job["progress"] = {"value": data.get("value"), "max": data.get("max")}
                        elif t == "executing" and data.get("prompt_id") == pid and data.get("node") is None:
                            done = True
                        elif t in ("execution_error", "execution_interrupted"):
                            job.update(status="failed", stage="engine error", error=str(data)[:2000])
                            return
            except Exception:
                while time.time() - started < 3600 and not done:
                    await asyncio.sleep(5)
                    async with session.get(COMFY_BASE + f"/history/{pid}") as r:
                        if pid in await r.json():
                            done = True
            if not done:
                job.update(status="failed", stage="timeout", error="Generation exceeded 60 minutes.")
                return
            async with session.get(COMFY_BASE + f"/history/{pid}") as r:
                history = (await r.json()).get(pid, {})
            saved = [item for out in history.get("outputs", {}).values()
                     for item in out.get("images", []) if isinstance(item, dict) and item.get("filename")]
            if not saved:
                job.update(status="failed", stage="no output", error="Engine finished but saved no file.")
                return
            item = saved[0]
            src = SHARED_OUTPUT / item.get("subfolder", "") / item["filename"]
            job["stage"] = "verifying"
            info = await loop.run_in_executor(None, verify_video, src)
            if info["decoded_frames"] != job["length"]:
                job["note"] = f"Expected {job['length']} frames, got {info['decoded_frames']}."
            num = next_number(job["title"])
            dest = DRAFTS / f"{job['title']}_{num:03d}.mp4"
            await loop.run_in_executor(None, shutil.copy2, src, dest)
            copy_info = await loop.run_in_executor(None, verify_video, dest)
            settings = {
                "title": job["title"], "project": "Social Studio Video Engine",
                "model": MODELS["unet"], "text_encoder": MODELS["clip"], "vae": MODELS["vae"],
                "prompt": job["prompt"], "negative_prompt": NEGATIVE,
                "width": job["width"], "height": job["height"],
                "length_frames": job["length"], "fps": FPS,
                "steps": 20, "cfg": 5, "sampler": "uni_pc", "scheduler": "simple",
                "seed": job["seed"], "shift": 8,
                "prompt_id": pid, "generated_at": now_iso(),
                "elapsed_seconds": round(time.time() - started, 1),
                "verification": copy_info,
                "status": "draft - awaiting quality review and user approval",
            }
            dest.with_suffix(".json").write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")
            (PROMPTS / dest.with_suffix(".json").name).write_text(
                json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")
            job.update(status="completed", stage="done", progress={"value": 20, "max": 20},
                       video=f"Drafts/{dest.name}", verification=copy_info,
                       elapsed_seconds=settings["elapsed_seconds"])
            (LOGS / f"job_{job_id}.json").write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as e:
        job.update(status="failed", stage="error", error=str(e)[:2000])


# ---------------------------- HTTP API ------------------------------------

async def api_status(request):
    async with aiohttp.ClientSession() as s:
        alive = await comfy_alive(s)
    running = [j for j in JOBS.values() if j["status"] == "running"]
    return web.json_response({"comfy_running": alive,
                              "panel_started_engine": COMFY_PROC is not None,
                              "active_jobs": len(running)})


async def api_start(request):
    try:
        return web.json_response(await start_comfy())
    except Exception as e:
        return web.json_response({"error": str(e)}, status=500)


async def api_stop(request):
    return web.json_response(await stop_comfy())


async def api_generate(request):
    try:
        body = await request.json()
        title = sanitize_title(body.get("title", ""))
        prompt_text = (body.get("prompt") or "").strip()
        if not (10 <= len(prompt_text) <= 4000):
            raise ValueError("Prompt must be between 10 and 4000 characters.")
        quality = body.get("quality", "480p")
        if quality not in QUALITIES:
            raise ValueError("Unknown quality.")
        length = int(body.get("length", 33))
        if length not in LENGTHS:
            raise ValueError("Length must be one of: " + ", ".join(map(str, sorted(LENGTHS))))
        if any(j["status"] == "running" for j in JOBS.values()):
            raise ValueError("A generation is already running. Please wait for it to finish.")
        seed = int(body.get("seed") or 0) or int(time.time() * 1000) % (2**53)
        width, height = QUALITIES[quality]
        job_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        job = {"id": job_id, "title": title, "prompt": prompt_text, "quality": quality,
               "width": width, "height": height, "length": length, "seed": seed,
               "status": "running", "stage": "preparing", "progress": None,
               "created_at": now_iso(), "video": None, "error": None}
        job["api_prompt"] = build_prompt(title, prompt_text, width, height, length, seed)
        JOBS[job_id] = job
        asyncio.get_event_loop().create_task(run_job(job_id))
        return web.json_response({"job_id": job_id})
    except ValueError as e:
        return web.json_response({"error": str(e)}, status=400)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=500)


async def api_job(request):
    job = JOBS.get(request.match_info["job_id"])
    if not job:
        return web.json_response({"error": "unknown job"}, status=404)
    view = {k: v for k, v in job.items() if k != "api_prompt"}
    return web.json_response(view)


def list_videos(folder):
    out = []
    for p in sorted(folder.glob("*.mp4"), reverse=True):
        out.append({"name": p.name, "folder": folder.name,
                    "size_bytes": p.stat().st_size,
                    "modified": datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds")})
    return out


async def api_videos(request):
    return web.json_response({"Drafts": list_videos(DRAFTS), "Final": list_videos(FINAL),
                              "Failed": list_videos(FAILED)})


async def api_decide(request):
    try:
        body = await request.json()
        name = Path(body.get("name", "")).name
        action = body.get("action")
        if action not in ("approve", "reject") or not name.endswith(".mp4"):
            raise ValueError("bad request")
        src = DRAFTS / name
        if not src.exists():
            raise ValueError("file not found in Drafts")
        dest_folder = FINAL if action == "approve" else FAILED
        dest = dest_folder / name
        if dest.exists():
            raise ValueError("a file with that name already exists in the destination")
        shutil.move(str(src), str(dest))
        sidecar = src.with_suffix(".json")
        if sidecar.exists():
            shutil.move(str(sidecar), str(dest.with_suffix(".json")))
        return web.json_response({"moved": f"{dest_folder.name}/{name}"})
    except ValueError as e:
        return web.json_response({"error": str(e)}, status=400)


async def serve_video(request):
    rel = request.match_info["tail"]
    base = (ROOT / "GeneratedVideos").resolve()
    target = (base / rel).resolve()
    if not str(target).startswith(str(base)) or not target.is_file():
        return web.Response(status=404)
    return web.FileResponse(target)


async def index(request):
    return web.FileResponse(STATIC / "index.html")


def make_app():
    app = web.Application()
    app.router.add_get("/", index)
    app.router.add_get("/api/status", api_status)
    app.router.add_post("/api/start-engine", api_start)
    app.router.add_post("/api/stop-engine", api_stop)
    app.router.add_post("/api/generate", api_generate)
    app.router.add_get("/api/job/{job_id}", api_job)
    app.router.add_get("/api/videos", api_videos)
    app.router.add_post("/api/decide", api_decide)
    app.router.add_get("/videos/{tail:.*}", serve_video)
    return app


if __name__ == "__main__":
    print("Social Studio Video Engine control panel: http://127.0.0.1:8189")
    web.run_app(make_app(), host="127.0.0.1", port=8189, print=None)