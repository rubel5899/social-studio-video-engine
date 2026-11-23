# How to Make Another Storefront Promo Video

This guide explains the **automated promo pipeline** we built after the first Amazon promo.
You do not need to write code. Ask the assistant to do these steps for you.

## What the pipeline does

Starting from a research file about real products, it automatically:

1. Downloads the official product images
2. Writes the voiceover with a free local voice (Kokoro TTS — no internet voice service)
3. Composes original background music (no licence needed)
4. Draws the end cards, thumbnails and storefront visual
5. Writes subtitles and platform captions with the affiliate disclosure
6. Generates the atmosphere scenes on your RTX 3060 through ComfyUI
7. Assembles two finished MP4s — vertical 1080×1920 and horizontal 1920×1080 — with captions, music and disclosure

## For a new campaign, the assistant needs

- The **storefront URL** (or the list of products to feature)
- 3–5 products that are genuinely on that storefront, with their Amazon links
- The exact words you want said, if you want to change the script
- Confirmation before the GPU work starts (it takes about an hour)

## Where the automation lives

`D:\SocialStudioAI\VideoEngine\PromoPipeline\`

| File | Job |
|------|-----|
| `run_pipeline.py` | Runs all the steps in order, logs each one |
| `gen_broll.py` | Renders every atmosphere scene twice (vertical + horizontal) |
| `gen_voiceover.py` | Local voiceover from the storyboard |
| `gen_music.py` | Original music bed |
| `gen_graphics.py` | End cards, phone-framed storefront visual, thumbnails |
| `gen_captions.py` | Subtitles and platform captions |
| `assemble.py` | Builds both final MP4s and verifies them |

## The one command (for the assistant)

```
D:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe ^
  D:\SocialStudioAI\VideoEngine\PromoPipeline\run_pipeline.py ^
  --campaign "D:\SocialStudioAI\GeneratedVideos\Drafts\YOUR_CAMPAIGN_FOLDER"
```

To run only some steps, add: `--only voice,graphics,captions,assemble`

## Important rules the pipeline follows

- It **never overwrites** an existing video — it numbers new drafts `_001`, `_002`, etc.
- It reuses already-rendered, verified scenes, so a restarted run does not waste GPU time.
- The Video Engine panel (port 8189) starts/stops ComfyUI itself; the pipeline does not touch your ComfyUI Desktop install.
- Everything lands in `GeneratedVideos\Drafts\`. Nothing is uploaded or published.
- The final files are only drafts until **you** approve them in the panel.

## Safety/compliance checklist for any new promo

- [ ] Products really are on the storefront; names copied exactly
- [ ] No prices, ratings, discounts, or invented specifications
- [ ] Disclosure on screen, in voiceover context, and in every caption
- [ ] URL spelled correctly everywhere
- [ ] No implication Amazon endorses the video
- [ ] Both orientations checked for readability on a phone
