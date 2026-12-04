# Social Studio Video Engine — Future Packaging Plan

> **Planning document only.** This is a realistic future packaging roadmap. It does **not** claim that standalone installers/packages exist today. No fake EXE/DMG/AppImage/DEB/APK should be produced from the current source-only state.

## 1. Current state assessment

The project is currently a **source-only, machine-specific local workstation**:

- Control panel: Python `aiohttp` app driving ComfyUI on localhost.
- Hardcoded Windows paths in engine, launcher, and promo pipeline scripts.
- External dependencies required: ComfyUI, NVIDIA-capable GPU/runtime, FFmpeg/FFprobe, Python packages, and large AI model weights.
- No packaging metadata (`requirements.txt`/`pyproject.toml`), no installer scripts, no container definition, no CI packaging workflow.

**Conclusion:** honest packaging starts with refactoring and dependency management, not with wrapping the current tree into an installer.

## 2. Packaging principles

1. **No fake standalone packages.** Do not ship an installer that silently depends on missing ComfyUI/models/FFmpeg/GPU drivers.
2. **Declare external dependencies explicitly.** Installer/setup UX must check and report missing components.
3. **Separate code from models and generated media.** Model weights are large and have separate licenses/terms.
4. **Make configuration explicit.** All paths/ports/model names should be loaded from config/env with validation.
5. **Package only what is tested.** Unsupported platforms must be labeled unsupported, not "coming soon" binaries.

## 3. Phase 1 — Refactor for portability (prerequisite)

| Work item | Why | Acceptance criteria |
|-----------|-----|---------------------|
| Replace hardcoded paths with config loader | Current scripts assume `D:\SocialStudioAI` and specific install locations | `engine_server.py` and promo scripts read `config.local.json`/env vars with schema validation and clear errors. |
| Add `pyproject.toml` and/or `requirements.txt` | No dependency manifest exists | Reproducible install command for Python deps; versions pinned or constrained after testing. |
| Create startup/health checks | Failures are currently opaque on new machines | Preflight checks for Python deps, FFmpeg, ComfyUI API, model files, disk space, GPU visibility. |
| Separate campaign-specific logic from core engine | Promo pipeline contains campaign assumptions | Core engine can run without Amazon promo assets; campaign pipeline is optional module. |
| Normalize path handling and OS-specific code | Windows-only assumptions (`CREATE_NO_WINDOW`, fonts, bat) | OS-specific behavior behind interfaces; unsupported features fail with actionable messages. |
| Add basic automated tests | No packaging confidence without tests | Smoke tests for config loading, API routes, file operations, and mock ComfyUI interactions. |

## 4. Phase 2 — Honest Windows packaging options

### Option A: Portable Windows source bundle (most realistic near-term)

- Deliver a zip containing source, `pyproject.toml`/`requirements.txt`, config template, setup script, and docs.
- Include a PowerShell/bootstrap script that:
  - checks Python version,
  - creates/uses a venv,
  - installs Python deps,
  - validates FFmpeg/ComfyUI/model paths,
  - launches the control panel.
- **Still not standalone**: ComfyUI, FFmpeg, NVIDIA drivers/CUDA runtime as required by ComfyUI, and model weights remain external.

### Option B: Windows installer/bootstrapper (MSI/EXE)

- Use an installer only as a **bootstrapper**, not a fake all-in-one app.
- It may install Python deps and create shortcuts, but must clearly prompt for or detect external prerequisites.
- If model downloads are offered, implement license acknowledgment, checksums, and resume/retry; do not silently redistribute restricted weights.

### Option C: Docker (limited scope)

- Docker can package Python deps and possibly FFmpeg.
- **Caveats:** NVIDIA GPU passthrough on Windows requires WSL2/NVIDIA Container Toolkit setup; ComfyUI/models are large; desktop integration and local file paths are more complex.
- Docker image is useful for advanced users, not a drop-in replacement for the current Windows desktop workflow.

## 5. Platform feasibility

| Platform | Feasibility now | Why | What would be required |
|----------|-----------------|-----|------------------------|
| Windows (NVIDIA) | **Best near-term target** | Current code and workflow are Windows/NVIDIA/ComfyUI Desktop oriented | Refactor hardcoded paths, add config/deps manifest, preflight checks, tested bootstrapper. |
| Linux (NVIDIA) | **Possible with significant work** | ComfyUI can run on Linux, but this repo has Windows-specific paths/launcher assumptions | Linux path support, service/start scripts, font handling, CUDA/driver docs, end-to-end testing. |
| macOS | **Not currently feasible** | Current baseline is NVIDIA RTX 3060/CUDA ComfyUI workflow; no Apple Silicon/Metal path implemented or validated | Separate inference backend/workflow, model compatibility evaluation, UI/launcher changes, performance validation. No macOS installer should be claimed. |
| Android | **Not currently feasible** | App requires local ComfyUI, large models, FFmpeg workflows, GPU/VRAM far beyond typical mobile constraints | Would require a fundamentally different architecture (remote backend or heavily reduced on-device models). No APK should be claimed. |

## 6. Model and license packaging constraints

- **Wan 2.2 / UMT5 / VAE / Kokoro models:** verify license terms before redistribution, mirroring, or bundling. Many model licenses restrict redistribution or impose usage conditions.
- **FFmpeg:** distribution license depends on build configuration and included codecs/libraries.
- **Fonts:** `gen_graphics.py` currently uses Arial from Windows fonts; do not bundle proprietary fonts without rights.
- **Third-party product/media assets:** campaign assets may have separate rights; keep them out of generic installers.

## 7. Recommended roadmap

1. **Document current reality** (this stage) — done.
2. **Refactor config + dependency manifest** — required before any packaging claim.
3. **Create portable Windows bootstrap** — source bundle + preflight/setup script.
4. **Add CI smoke tests** — lint/import/config/startup checks on clean Windows environment.
5. **Evaluate advanced packaging** — installer/bootstrapper or Docker only after prerequisites are reliably detectable and documented.
6. **Reassess cross-platform** — only after backend abstraction and real test evidence.

## 8. Explicit non-goals

- No EXE/DMG/AppImage/DEB/APK claiming standalone operation.
- No bundling model weights without license review and explicit user consent.
- No “works on any machine” claim while paths and external dependencies are hardcoded.
- No auto-publish/cloud deployment claims.
