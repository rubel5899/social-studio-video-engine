# Social Studio Video Engine — Dependency Inventory

> **Source-only inventory.** This file lists dependencies observed in the repository as of this documentation pass. It is not a claim that the project is self-contained or independently installable.

## 1. Python dependencies

### 1.1 Third-party packages observed in source

| Package | Import observed | Used by | Purpose | Notes |
|---------|-----------------|---------|---------|-------|
| `aiohttp` | `import aiohttp`, `from aiohttp import web` | `VideoEngine/engine_server.py` | Local HTTP control panel, ComfyUI HTTP/WS client | Required for control panel runtime. |
| `av` (PyAV) | `import av` | `engine_server.py`, `PromoPipeline/gen_broll.py`, `PromoPipeline/qc_report.py` | Video container/frame verification and decode checks | Required for video verification/QC. |
| `numpy` | `import numpy as np` | `PromoPipeline/gen_voiceover.py`, `PromoPipeline/gen_music.py`, `PromoPipeline/qc_report.py` | Audio synthesis/PCM conversion, QC image stats | Required for promo pipeline steps. |
| `Pillow` | `from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps` | `PromoPipeline/gen_graphics.py`, `PromoPipeline/qc_report.py` | End cards/thumbnails/image composition, QC frame inspection | Required for graphics/QC steps. |
| `kokoro-onnx` | `from kokoro_onnx import Kokoro` (lazy import) | `PromoPipeline/gen_voiceover.py` | Local Kokoro TTS voiceover generation | Required only for voiceover generation path; model/voice files also required. |

### 1.2 Standard library modules observed

`asyncio`, `json`, `re`, `shutil`, `subprocess`, `sys`, `time`, `datetime`, `pathlib`, `io`, `os`, `wave`, `urllib.request`, `argparse`.

### 1.3 Packaging metadata

- **No `requirements.txt`, `pyproject.toml`, `setup.py`, or lockfile** was found in the repository at documentation time.
- The current workflow assumes running under the ComfyUI virtual environment Python.

## 2. External tools and runtimes

| Dependency | Current reference | Required for | Notes / license consideration |
|------------|-------------------|--------------|-------------------------------|
| ComfyUI | `http://127.0.0.1:8188`, `D:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\main.py` | Core video generation | External install; verify ComfyUI license and custom-node licenses. |
| ComfyUI Python venv | `D:\Comfy-Desktop\...\ComfyUI\.venv\Scripts\python.exe` | Running control panel and pipeline scripts | Environment is external to this repo. |
| FFmpeg | `D:\FFmpeg\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe` | Promo assembly, overlays, audio mix, QC frame extraction | Verify FFmpeg build/license (LGPL/GPL components depend on build). |
| FFprobe | `D:\FFmpeg\ffmpeg-9.0.2-essentials_build\bin\ffprobe.exe` | Promo/QC metadata probing | Same distribution/license considerations as FFmpeg. |
| Windows cmd/PowerShell | `Start Video Engine.bat` uses PowerShell TCP check | Launcher behavior | Windows-specific. |
| Web browser | User opens `http://127.0.0.1:8189` | Control panel UI | Any modern local browser; not bundled. |

## 3. AI models and data assets

> **User responsibility:** verify licenses/terms, usage rights, and redistribution constraints before downloading or using any model. Do not commit model weights to this repo.

| Asset | Referenced filename/path | Used by | Purpose | License/notes |
|-------|--------------------------|---------|---------|---------------|
| Wan 2.2 TI2V 5B UNet | `wan2.2_ti2v_5B_fp16.safetensors` | Engine/promo B-roll workflow | Main video diffusion model | Verify upstream Wan license/terms; large file, not included. |
| UMT5 XXL text encoder | `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | Engine/promo B-roll workflow | Text encoder | Verify upstream model license/terms. |
| Wan VAE | `wan2.2_vae.safetensors` | Engine/promo B-roll workflow | VAE encode/decode | Verify upstream model license/terms. |
| Kokoro ONNX model | `D:\SocialStudioAI\Models\kokoro\kokoro-v1.0.onnx` | `gen_voiceover.py` | Local TTS inference | Verify model license and usage restrictions. |
| Kokoro voice data | `D:\SocialStudioAI\Models\kokoro\voices-v1.0.bin` | `gen_voiceover.py` | Voice embeddings/data | Verify license/terms. |

## 4. Hardcoded paths and environment assumptions

| Path / assumption | Where observed | Impact |
|-------------------|----------------|--------|
| `D:\SocialStudioAI` root | `engine_server.py`, promo scripts, `config.example.json` | Core runtime assumes this layout. |
| `D:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\...` | `engine_server.py`, `Start Video Engine.bat`, `run_pipeline.py` | Ties runtime to a specific Comfy Desktop install. |
| `D:\Comfy-Desktop\ComfyUI-Shared\input|output` | `engine_server.py`, `gen_broll.py` | Assumes Comfy shared folders. |
| `C:\Users\<user>\AppData\Roaming\Comfy Desktop\instance-model-paths\inst-1795421402438.yaml` | `engine_server.py` / config template | User/machine-specific Comfy Desktop config. |
| `D:\FFmpeg\ffmpeg-9.0.2-essentials_build\bin\...` | `assemble.py`, `qc_report.py`, config template | FFmpeg path is not portable. |
| `C:/Windows/Fonts/arial.ttf`, `arialbd.ttf` | `gen_graphics.py` | Windows font dependency; license/availability varies by environment. |
| `127.0.0.1:8188` / `8189` | Engine/server scripts | Local-only ports; conflicts possible. |
| NVIDIA RTX 3060 baseline | README/config/docs references | GPU/VRAM assumptions are not abstracted. |

## 5. Repository-tracked vs external/runtime files

### Tracked in repo (representative)

- Source: `VideoEngine/`, `Workflows/`, `Start Video Engine.bat`.
- Docs/guides: `README.md`, `Guides/`, `Reports/` (text reports as present).
- Config template: `config.example.json`.

### Intentionally not tracked / external (per `.gitignore` and project design)

- Model weights/runtimes: `Models/`, `ComfyUI/`, `*.safetensors`, `*.onnx`, `*.bin`, etc.
- Generated media/binaries: `GeneratedVideos/**` (with limited text exceptions), `Audio/`, `Assets/`, `Temp/`, `Logs/`.
- Local config/secrets: `config.local.json`, `.env*`, keys/tokens/credentials.

## 6. Inventory gaps / follow-up

- Add a `pyproject.toml` or `requirements.txt` with pinned/compatible versions after validating the real runtime environment.
- Record exact tested versions for Python, ComfyUI, FFmpeg, PyAV, Pillow, numpy, aiohttp, kokoro-onnx.
- Replace hardcoded paths with config loading to make this inventory actionable for setup automation.
- Add license review notes for all model and font assets before any redistribution.
