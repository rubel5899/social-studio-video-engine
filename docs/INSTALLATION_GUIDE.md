# Social Studio Video Engine — Installation & Setup Guide

> **Status: source-only project. Not a standalone installer.**  
> This repository contains Python source code and workflow assets. It does **not** include a packaged EXE/DMG/AppImage/DEB/APK, bundled models, bundled ComfyUI, bundled FFmpeg, or a one-click installer that makes it independently runnable.

## 1. What this project is

Social Studio Video Engine is a **local-only** AI video generation workstation:

- `VideoEngine/engine_server.py` runs a local aiohttp control panel on `http://127.0.0.1:8189`.
- The panel drives an existing **ComfyUI** installation on `http://127.0.0.1:8188`.
- `VideoEngine/PromoPipeline/` contains campaign/promo pipeline scripts for voiceover, music, graphics, captions, B-roll generation, assembly, and QC.
- `Workflows/` contains ComfyUI workflow JSON templates for Wan 2.2 5B TI2V.

Generation runs locally through ComfyUI. Finished media is not stored in this Git repository.

## 2. Current packaging reality

This project **cannot be honestly packaged today as a standalone installer** for end users without substantial refactoring and dependency bundling work. Current blockers include:

- **Hardcoded Windows paths** in source (for example `D:\SocialStudioAI`, `D:\Comfy-Desktop\...`, `D:\FFmpeg\...`, `C:\Windows\Fonts\...`).
- **External runtime dependencies** not included in the repo: ComfyUI, Python environment, FFmpeg/FFprobe, and AI model weights.
- **Large AI model files** with separate licenses/terms; they must be obtained by the user and are intentionally not tracked.
- **NVIDIA/CUDA-specific local inference path** through ComfyUI/Wan 2.2; no macOS/Linux/Android runtime path is implemented or verified in this repo.
- **Windows-specific launcher behavior** (`Start Video Engine.bat`, `creationflags=subprocess.CREATE_NO_WINDOW`).

Do not represent this repository as an independently operating, no-dependency, or app-store-ready package.

## 3. Hardware requirements

These are practical requirements inferred from the repository's current configuration and scripts; validate on your own machine before production use.

| Area | Requirement | Notes |
|------|-------------|-------|
| OS | Windows (current scripts assume Windows) | Bat launcher, Windows paths, Windows font paths, and Windows process flags are used. |
| GPU | NVIDIA GPU with CUDA-capable ComfyUI setup | Project docs/config reference **NVIDIA GeForce RTX 3060 (12 GB)** as the baseline. |
| VRAM | 12 GB VRAM baseline for current Wan 2.2 5B TI2V settings | Lower VRAM may fail or require workflow/config changes not covered here. |
| System RAM | 16 GB+ recommended | Not explicitly enforced by repo; leave headroom for ComfyUI, Python, FFmpeg, and OS. |
| Disk | Large free space required | Model weights, ComfyUI install, generated videos, temp files, and FFmpeg outputs can consume tens to hundreds of GB depending on use. |
| CPU | Modern multi-core CPU | Needed for FFmpeg encoding, Python orchestration, and general desktop responsiveness. |

## 4. Required external software

Install/configure these outside this repository:

### 4.1 ComfyUI

- A working ComfyUI installation with API access on `127.0.0.1:8188`.
- The control panel expects ComfyUI's Python/runtime and model paths as currently hardcoded in `VideoEngine/engine_server.py`.
- The repo includes `Workflows/Wan22_5B_First_Test.json` and `Workflows/Templates/Wan22_5B_Template.json`; ComfyUI/custom nodes must be compatible with the workflow nodes used.

### 4.2 FFmpeg / FFprobe

- FFmpeg and FFprobe are required by promo pipeline scripts (`assemble.py`, `qc_report.py`) and useful for inspection.
- Current scripts hardcode `D:\FFmpeg\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe` and `ffprobe.exe`.
- Install a compatible FFmpeg build and update paths in code/config as needed for your machine.

### 4.3 Python environment

- The project is run with the **ComfyUI virtual environment Python** in the current setup.
- `Start Video Engine.bat` launches: `D:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe`.
- Python dependencies observed in source include `aiohttp`, `av` (PyAV), `numpy`, and `Pillow`; `kokoro-onnx` is imported by the voiceover pipeline. Standard library modules are also used.

## 5. AI model requirements and license considerations

**You must verify licenses/terms and obtain required models yourself.** This repo does not distribute model weights.

| Model / asset | Referenced name/path | Used for | Notes |
|---------------|----------------------|----------|-------|
| Wan 2.2 TI2V 5B UNet | `wan2.2_ti2v_5B_fp16.safetensors` | Video generation | Verify Wan/model license, redistribution terms, and acceptable use before downloading/using. |
| UMT5 XXL text encoder | `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | Text encoding in ComfyUI workflow | Verify upstream license/terms. |
| Wan VAE | `wan2.2_vae.safetensors` | Latent decode/encode | Verify upstream license/terms. |
| Kokoro ONNX model | `D:\SocialStudioAI\Models\kokoro\kokoro-v1.0.onnx` | Local TTS voiceover | Verify Kokoro/model license and any voice usage restrictions. |
| Kokoro voices | `D:\SocialStudioAI\Models\kokoro\voices-v1.0.bin` | Voice data for Kokoro | Verify license/terms. |

Also verify licenses/terms for ComfyUI, custom nodes, FFmpeg builds, fonts, and any third-party assets you add. Do not assume commercial rights.

## 6. Configuration instructions

### 6.1 `config.example.json`

`config.example.json` is a **reference template** of paths/settings used by the current local setup. Copy it to `config.local.json` for machine-local reference:

```text
copy config.example.json config.local.json
```

`config.local.json` is gitignored. **Do not commit it.**

### 6.2 Important current limitation

The main control panel (`VideoEngine/engine_server.py`) currently uses **hardcoded constants** for root paths, ComfyUI paths, ports, model names, and folders. It does **not** fully read `config.local.json` at runtime. Several PromoPipeline scripts also contain hardcoded defaults, though some accept environment variables/arguments:

- `run_pipeline.py` supports `--campaign` and uses `SOCIALSTUDIO_CAMPAIGN` when invoking steps.
- Some promo scripts read `SOCIALSTUDIO_CAMPAIGN`.
- Many paths (FFmpeg, Comfy shared output, model files, fonts, temp/report locations) remain hardcoded.

For a different machine, you may need to update source constants/scripts carefully. Treat this as source setup, not turnkey configuration.

### 6.3 Paths/folders expected by current scripts

The default local layout assumed by code/config includes:

```text
D:\SocialStudioAI\
  VideoEngine\
  Workflows\
  Prompts\
  Reports\Generation_Logs\
  GeneratedVideos\Drafts|Final|Failed
  Models\kokoro\
  Temp\
D:\Comfy-Desktop\...
D:\FFmpeg\...
```

Adjust to your environment only after reviewing the scripts that reference them.

## 7. Dependency inventory (summary)

See [`DEPENDENCY_INVENTORY.md`](./DEPENDENCY_INVENTORY.md) for the detailed inventory.

Quick summary:

- **Python packages:** `aiohttp`, `av`, `numpy`, `Pillow`, `kokoro-onnx` (plus standard library).
- **External tools:** ComfyUI, FFmpeg, FFprobe, Windows PowerShell/cmd for launcher behavior.
- **Models/assets:** Wan 2.2 5B TI2V, UMT5 XXL text encoder, Wan VAE, Kokoro ONNX + voices.
- **Runtime assumptions:** Windows, NVIDIA GPU, local ComfyUI Desktop-style layout, hardcoded paths.

## 8. Startup

### 8.1 Preferred local startup (current repo design)

1. Install and verify ComfyUI, FFmpeg, models, and Python dependencies.
2. Confirm paths in `Start Video Engine.bat` and `VideoEngine/engine_server.py` match your machine.
3. Double-click `Start Video Engine.bat`, or run the control panel with the ComfyUI venv Python:

```bat
"D:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe" "D:\SocialStudioAI\VideoEngine\engine_server.py"
```

4. Open `http://127.0.0.1:8189`.

### 8.2 Promo pipeline

The promo pipeline is campaign-specific and expects campaign files (storyboard, product research, assets, reports) in the campaign folder structure. Example:

```bat
"D:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe" "D:\SocialStudioAI\VideoEngine\PromoPipeline\run_pipeline.py" --campaign "D:\SocialStudioAI\GeneratedVideos\Drafts\Amazon_Storefront_Promotion"
```

Review `run_pipeline.py` before use; it has hardcoded defaults and step assumptions.

## 9. Troubleshooting

| Symptom | Likely cause | What to check |
|---------|--------------|---------------|
| Control panel does not start | Wrong Python path, missing deps, port conflict | Confirm venv Python, install `aiohttp`/`av` in that env, check port 8189. |
| Engine status stays stopped / generation fails to start | ComfyUI path wrong or ComfyUI cannot boot | Check `COMFY_PY`, `COMFY_MAIN`, `MODEL_PATHS_YAML`, and `Reports/Generation_Logs/comfyui_server.log`. |
| ComfyUI starts but workflow errors | Missing model/custom node/workflow mismatch | Confirm model filenames exist in ComfyUI model paths; verify workflow node compatibility. |
| `PyAV`/`av` import errors | `av` not installed in the Python env used | Install `av` in the same ComfyUI venv used to run scripts. |
| Voiceover step fails | `kokoro-onnx`, model files, or voice files missing | Install `kokoro-onnx`; verify Kokoro `.onnx` and voices `.bin` paths. |
| Promo assembly/QC fails | FFmpeg/FFprobe missing or wrong path | Install FFmpeg and update hardcoded paths in promo scripts. |
| Fonts/look different or text render fails | Windows Arial fonts missing at hardcoded path | `gen_graphics.py` expects `C:/Windows/Fonts/arial.ttf` and `arialbd.ttf`. |
| Paths not found on another machine | Hardcoded `D:\SocialStudioAI` / Comfy Desktop paths | Update source constants/scripts; do not assume `config.local.json` is fully wired. |
| Out of memory / slow generation | GPU VRAM insufficient or settings too high | Use baseline 832x480/33f/20 steps; avoid concurrent GPU workloads. |

## 10. Safety and operational notes

- Keep the service bound to `127.0.0.1` unless you fully understand the security implications.
- Do not expose ComfyUI/control panel publicly without authentication and network hardening.
- No credentials/API keys should be committed.
- Generated outputs should be reviewed before publishing; this repo does not publish automatically.
- Treat all model downloads and media assets as user-managed external dependencies.

## 11. Related docs

- [`DEPENDENCY_INVENTORY.md`](./DEPENDENCY_INVENTORY.md)
- [`FUTURE_PACKAGING_PLAN.md`](./FUTURE_PACKAGING_PLAN.md)
- [`../RELEASE_NOTES_DRAFT.md`](../RELEASE_NOTES_DRAFT.md)
- Existing guides: `Guides/HOW_TO_USE_SOCIAL_STUDIO_VIDEO_ENGINE.md`, `Guides/HOW_TO_CREATE_YOUR_FIRST_VIDEO.md`, `Guides/HOW_TO_MAKE_A_STOREFRONT_PROMO.md`
