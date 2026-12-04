# Release Notes Draft — Social Studio Video Engine (Source/Documentation Release)

> **Draft — source release/documentation only.**  
> This draft describes a **source code + documentation** release. It does **not** describe a standalone installer or independently runnable packaged application.

## Release summary

Social Studio Video Engine is a local-only Python aiohttp control panel that drives an existing ComfyUI installation for Wan 2.2 5B TI2V video generation on an NVIDIA-capable Windows workstation. This release draft covers source code and documentation for setup, dependencies, and future packaging planning.

## Highlights

- Local control panel (`VideoEngine/engine_server.py`) for driving ComfyUI at `127.0.0.1:8188` from a panel at `127.0.0.1:8189`.
- ComfyUI workflow templates for Wan 2.2 5B TI2V under `Workflows/`.
- Promo pipeline scripts for campaign voiceover, music, graphics, captions, B-roll, assembly, and QC under `VideoEngine/PromoPipeline/`.
- Documentation deliverables for installation, dependency inventory, and future packaging planning.

## Important limitations / non-claims

- **Not a standalone installer.** No EXE, DMG, AppImage, DEB, APK, or app-store package is provided.
- **External dependencies required.** Users must install/configure ComfyUI, FFmpeg/FFprobe, Python dependencies, and required AI models.
- **Hardcoded paths remain.** Current source assumes Windows paths such as `D:\SocialStudioAI`, Comfy Desktop install paths, and local FFmpeg/model locations.
- **No independent operation claim.** The repo is not self-contained and cannot run without external runtimes/models.
- **No automatic publishing.** Generated outputs remain local drafts/finals per workflow; review is required before any publication.

## System requirements (current baseline)

| Requirement | Current baseline / note |
|-------------|-------------------------|
| OS | Windows (current scripts/launcher assumptions) |
| GPU | NVIDIA GPU; project baseline references RTX 3060 12 GB |
| VRAM | 12 GB baseline for current Wan 2.2 5B TI2V settings |
| Disk | Substantial free space for ComfyUI, models, outputs, temp files |
| Python/runtime | ComfyUI venv Python with required packages |
| External tools | ComfyUI, FFmpeg, FFprobe |
| Models | Wan 2.2 TI2V 5B, UMT5 XXL text encoder, Wan VAE, Kokoro ONNX + voices |

## Required external dependencies

### Python packages (observed in source)

- `aiohttp`
- `av` (PyAV)
- `numpy`
- `Pillow`
- `kokoro-onnx` (voiceover pipeline)

### External software

- ComfyUI with compatible workflow/model support.
- FFmpeg and FFprobe.
- Windows-compatible local environment for current launcher/scripts.

### AI models / assets

- `wan2.2_ti2v_5B_fp16.safetensors`
- `umt5_xxl_fp8_e4m3fn_scaled.safetensors`
- `wan2.2_vae.safetensors`
- `kokoro-v1.0.onnx`
- `voices-v1.0.bin`

**License/terms notice:** users must verify licenses, usage rights, and redistribution constraints for all models, tools, fonts, and assets before downloading or using them. Model weights are not included in this repository.

## Setup / configuration notes

- Use `config.example.json` as a reference template; copy to `config.local.json` for local machine reference.
- `config.local.json` is gitignored and must not be committed.
- Current `engine_server.py` does **not** fully load config at runtime; many paths are hardcoded in source. Machine-specific setup may require code edits.
- Keep services local (`127.0.0.1`) unless you have a deliberate, secured remote-access design.

## Documentation included

- `docs/INSTALLATION_GUIDE.md` — setup, requirements, troubleshooting, explicit non-standalone notice.
- `docs/DEPENDENCY_INVENTORY.md` — Python/external/model/path inventory and license notes.
- `docs/FUTURE_PACKAGING_PLAN.md` — realistic refactor/packaging roadmap and platform feasibility.
- Existing guides in `Guides/` remain relevant for operational usage.

## Known gaps for future work

- Add `pyproject.toml` / `requirements.txt` and tested dependency versions.
- Refactor hardcoded paths into config/env-driven runtime settings.
- Add preflight checks and smoke tests.
- Evaluate portable Windows bootstrap before any installer claim.
- Do not pursue macOS/Linux/Android packaged claims until supported runtime paths are implemented and tested.

## Verification / release checklist

- [ ] Documentation accurately reflects source behavior.
- [ ] No standalone installer/package claims.
- [ ] External dependency and model license responsibilities stated clearly.
- [ ] No secrets, credentials, model weights, or generated binaries added.
- [ ] No source behavior changed for this documentation pass.
