# Production & QC Report

Generated: 2026-11-24 03:07

## Campaign
Discover Something Worth Having — Amazon storefront promotion

- Storefront: https://www.amazon.com/shop/thedarkangel2
- Duration: 60 seconds
- Formats: 1080x1920 vertical (primary), 1920x1080 horizontal
- Codec: H.264 video / AAC audio, fast-start MP4

## Sources and compliance

- Products: names and benefits copied from the live storefront on 2026-11-24
  (see `product_research.json`). No prices, ratings, discounts or invented claims.
- Official product images taken from Amazon's public listing-image CDN.
- Storefront images are screenshots of the **public** storefront view.
- Atmosphere footage: locally generated Wan 2.2 5B, separately composed for each
  orientation, upscaled to 1080p. Exact prompts/seeds in `broll_settings.json`.
- Voiceover: Kokoro ONNX local TTS, English voice `af_heart`, no cloud service.
- Music: original ambient bed composed locally with Python/numpy; no third-party
  samples, no licence required, no attribution needed.
- Disclosure: “As an Amazon Associate I earn from qualifying purchases.” — spoken in the voiceover, on the end card, in overlays and in every caption.

## QC results

**25/25 checks passed**

| Check | Result | Detail |
|---|---|---|
| vertical: export exists | PASS | D:\SocialStudioAI\GeneratedVideos\Drafts\Amazon_Storefront_Promotion\Amazon_Storefront_Pro |
| vertical: H.264 video | PASS | h264 |
| vertical: AAC audio | PASS | aac |
| vertical: resolution 1080x1920 | PASS | 1080x1920 |
| vertical: ~60s duration | PASS | 60.00s |
| vertical: full decode | PASS | 1800 frames decoded, last PTS 59.97s |
| vertical: end card visible at 0:58 | PASS | pixel std 41, mean 42 |
| vertical: all segments assembled | PASS | 13 |
| horizontal: export exists | PASS | D:\SocialStudioAI\GeneratedVideos\Drafts\Amazon_Storefront_Promotion\Amazon_Storefront_Pro |
| horizontal: H.264 video | PASS | h264 |
| horizontal: AAC audio | PASS | aac |
| horizontal: resolution 1920x1080 | PASS | 1920x1080 |
| horizontal: ~60s duration | PASS | 60.00s |
| horizontal: full decode | PASS | 1800 frames decoded, last PTS 59.97s |
| horizontal: end card visible at 0:58 | PASS | pixel std 57, mean 51 |
| horizontal: all segments assembled | PASS | 13 |
| 12 B-roll scenes verified | PASS | 12 completed records |
| each B-roll clip decoded to exact frame count | PASS | a_kitchen_morning/vertical:121, a_kitchen_morning/horizontal:121, b_desk_gadgets/vertical: |
| 5 researched products with official images | PASS | cosori_turboblaze_air_fryer, carote_21pc_cookware_set, stanley_quencher_h2o_40oz, bedsure_ |
| disclosure in every caption set | PASS | 7 occurrences across captions/script/subtitles |
| storefront URL in captions | PASS | 8 occurrences |
| on-screen disclosure present in overlays | PASS |  |
| narration inside 60s timeline | PASS | all 11 lines fit |
| no narration overlaps | PASS | clean |
| no Final/Published copies created automatically | PASS |  |

## Deliverables

- `Amazon_Storefront_Promotion_Vertical_001.mp4` — 24,258,967 bytes
- `Amazon_Storefront_Promotion_Horizontal_001.mp4` — 28,024,333 bytes
- `Scripts/final_script.md`, `Scripts/storyboard.json`
- `Reports/product_research.json`, `Reports/broll_settings.json`, `Reports/assembly_report.json`
- `Audio/Voiceover/*.wav`, `Audio/Music/ambient_bed.wav`
- `Subtitles/*.srt`, `Subtitles/*.vtt`
- `Captions/Caption_*.md`, `Captions/disclosure.txt`
- `Thumbnails/Thumbnail_Vertical.png`, `Thumbnails/Thumbnail_Horizontal.png`

## Status

DRAFT — awaiting your review. Nothing has been published or uploaded.
Use the Video Engine panel (http://127.0.0.1:8189) to Approve or Reject.
