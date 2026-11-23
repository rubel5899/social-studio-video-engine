# Social Studio Video Engine

A **local-only** AI video generation workstation. ComfyUI on an NVIDIA RTX 3060 does all
inference and rendering. This GitHub repository is the **source-code backup and version
control location only** — generation never runs here and finished videos are never stored here.

## What is tracked here

| Path | Purpose |
|------|---------|
| `VideoEngine/engine_server.py` | Local aiohttp control panel (port 8189) that drives ComfyUI (port 8188) |
| `VideoEngine/static/index.html` | Control panel UI |
| `VideoEngine/PromoPipeline/` | Reusable, tested campaign pipeline (voiceover, music, graphics, captions, B-roll, assembly, QC) |
| `Workflows/` | Reusable ComfyUI workflow JSON files for Wan 2.2 5B TI2V |
| `Guides/` | Plain-English setup and usage guides, with screenshots |
| `Prompts/` | Saved prompt library |
| `Reports/` | System and generation verification reports |
| `GeneratedVideos/Drafts/Amazon_Storefront_Promotion/{Scripts,Reports,Captions,Subtitles}/` | Text sources and production reports for the completed promo campaign |
| `config.example.json` | Reference template of the local paths and settings in use |

## What is deliberately NOT tracked

Everything below stays on the local `D:` drive and is excluded by `.gitignore`:

- `Models/` — all AI model weights (Wan 2.2, umt5, VAE, Kokoro, voices)
- `ComfyUI/` — the Comfy Desktop installation
- `GeneratedVideos/` — generated MP4 drafts and finals
- `Assets/`, `Audio/`, `Temp/`, `Logs/` — campaign binaries, voiceover WAVs, intermediates and logs
- `config.local.json`, `.env`, credential files — private machine configuration and secrets

No API keys, tokens, passwords or other credentials belong in this repository.

## Local environment

- OS: Windows
- GPU: NVIDIA GeForce RTX 3060 (12 GB)
- Engine: ComfyUI at `http://127.0.0.1:8188`, started/stopped by the panel at `http://127.0.0.1:8189`
- Baseline model: Wan 2.2 5B TI2V — 832x480, 33 frames, 24 fps, 20 steps, CFG 5, uni_pc/simple, shift 8
- Narration: local Kokoro ONNX TTS (`af_heart`) — no cloud voice service
- Music: locally synthesized original ambient bed — no licences or attribution required
- ffmpeg: local installation on `D:`

See `config.example.json` for the exact paths used by the current scripts. To run on a
different machine, copy it to `config.local.json` (ignored by Git) and adjust the paths in
the scripts; never commit the local copy.

## Quick start (on the local machine)

1. Double-click `Start Video Engine.bat`.
2. Open `http://127.0.0.1:8189` in a browser.
3. Follow `Guides/HOW_TO_CREATE_YOUR_FIRST_VIDEO.md`.

For repeatable storefront promos, follow `Guides/HOW_TO_MAKE_A_STOREFRONT_PROMO.md` and run
`VideoEngine/PromoPipeline/run_pipeline.py`. All inference stays on the RTX 3060; no paid
cloud services, paid APIs or paid storage are used.

## Campaign documentation

The completed Amazon storefront promo campaign's script, storyboard, product research,
subtitles, captions and QC report are under
`GeneratedVideos/Drafts/Amazon_Storefront_Promotion/`. Its files stay in **Drafts** until
explicitly approved; nothing is published or uploaded automatically.
