# How to Create Your First Video — Black Luxury SUV (Coastal Sunset)

**Good news: your first video has already been created and verified.** ✅
This guide shows you where it is, how to watch it, and exactly how to make it again (or make a new one) yourself, step by step.

You do **not** need to understand programming or ComfyUI nodes to follow this.

---

## Part 1 — Watch your first video (30 seconds)

1. Open **File Explorer** (the yellow folder icon on your taskbar).
2. Click on **Local Disk (D:)** in the left sidebar.
3. Double-click these folders, one after another:
   **SocialStudioAI → GeneratedVideos → Drafts**
4. Double-click the file named:
   **`Black_Luxury_SUV_Coastal_Sunset_001.mp4`**

The video opens in your default video player (usually **Media Player** or **Movies & TV**).
It is a **1.4-second test clip** at 832×480 — short on purpose, because its job was to prove the whole system works. It worked: all 33 frames were checked and play correctly.

Next to the video you will see a file with the same name ending in **`.json`**. That is the "recipe" — it stores the exact prompt and settings used, so the video can always be reproduced.

**If the video will not open:** right-click it → **Open with** → choose **Media Player**. If it still fails, tell your assistant — the file was verified frame-by-frame on 23 Nov 2026, so a player problem is the likely cause, not the file.

---

## Part 2 — What was built for you (quick tour)

Everything lives in **`D:\SocialStudioAI`**:

| Folder | What it holds |
|---|---|
| `GeneratedVideos\Drafts` | New videos waiting for your review |
| `GeneratedVideos\Final` | Videos you approved |
| `GeneratedVideos\Failed` | Unsuccessful generations (kept for diagnosis) |
| `Workflows` | The saved recipe ComfyUI uses (`Wan22_5B_First_Test.json`) |
| `Workflows\Templates` | A blank-start recipe for future videos |
| `Prompts` | A copy of every prompt + settings used |
| `Reports\Generation_Logs` | Proof of what happened in each run |
| `Guides` | These instructions |

The heavy machinery (ComfyUI itself and the 17 GB of AI models) stays where it was installed — nothing there was deleted or moved.

---

## Part 3 — Make the video again, yourself, in ComfyUI Desktop

This is the "manual" way. It is useful to know, but for everyday use the simpler **Video Engine control panel** is described in the other guide (`HOW_TO_USE_SOCIAL_STUDIO_VIDEO_ENGINE.md`).

### Step 1 — Open ComfyUI Desktop

1. Click the **Start** button (Windows logo) on your taskbar.
2. Type **Comfy Desktop**.
3. Click the app **Comfy Desktop** in the results.

**What you should see:** a window titled ComfyUI with a large dark canvas. It may take 30–60 seconds to start.

**If it says the port is busy or fails to start:** another copy of the engine may already be running (for example the Video Engine control panel starts it automatically). Close the other one first, or just use the control panel instead.

### Step 2 — Open the saved workflow

1. On the **left edge** of the window, click the button labelled **Workflows (w)** (it looks like a small folder/list icon).
2. A sidebar opens listing saved workflows. Click **`Wan22_5B_First_Test`**.

**What you should see:** the canvas fills with connected boxes ("nodes"), grouped under blue headings: *Step1 - Load models*, *Step3 - Prompt*, *Video Size & length*.

![The full workflow](images/01_workflow_overview.jpeg)

**If `Wan22_5B_First_Test` is missing from the list:**
- Click the **Refresh** button at the top of the sidebar.
- Still missing? In File Explorer go to `D:\SocialStudioAI\Workflows`, then drag the file `Wan22_5B_First_Test.json` onto the ComfyUI canvas. It loads the same recipe.

### Step 3 — Check (or change) the prompt

1. Find the node titled **CLIP Text Encode (Positive Prompt)** under the *Step3 - Prompt* heading.
2. **Double-click** its text box. The text becomes editable.
3. You will see the SUV prompt already written there:

![The positive prompt node](images/02_positive_prompt.jpeg)

> "A highly realistic cinematic automotive commercial featuring a beautiful modern black luxury SUV driving along a scenic coastal highway at golden sunset…"

4. To make a *different* video, replace this text with your own idea in plain English. Click anywhere outside the box when done.

**Tip:** leave the other prompt node (the negative prompt, in Chinese) exactly as it is. It tells the AI what to *avoid* (blur, distortion, text, bad quality) and is already tuned.

### Step 4 — Check the size and length

Find the node titled **Wan22ImageToVideoLatent** under the *Video Size & length* heading:

![Size and length settings](images/03_video_size_length.jpeg)

| Setting | Value | Meaning |
|---|---|---|
| width | 832 | picture width |
| height | 480 | picture height |
| length | 33 | number of frames (33 ÷ 24 fps ≈ 1.4 seconds) |
| batch_size | 1 | one video at a time |

These values are verified safe for your RTX 3060 12GB. **For longer videos**, change `length` to 49 (≈2 s), 65 (≈2.7 s) or 81 (≈3.4 s). Keep width/height the same until you are comfortable.

**If a number turns red:** it is not allowed. Length must be 1, 5, 9, 13, … (steps of 4). Width/height must be multiples of 32.

### Step 5 — Press Run

1. At the **top right** of the window, click the button labelled **Run** (it may show a ▶ play symbol).
2. **What you should see:** the button area shows a job counter ("1 active"), nodes light up one by one as they work, and a progress bar appears on the **KSampler** node.
3. Wait. On your computer the whole run took **about 2 minutes** (first run after starting the app can take a few minutes longer while models load).
4. When finished, the **Save Video** node shows a small video preview. Click it to play.

**If nothing happens after clicking Run:** look for a red error popup. The most common cause is a missing model — but all three models were verified present on your machine, so this is unlikely. Note the exact error text and tell your assistant.

### Step 6 — Find and keep the file

ComfyUI saves into its own output folder:
`D:\Comfy-Desktop\ComfyUI-Shared\output\video\`

The file is named something like `Black_Luxury_SUV_Coastal_Sunset_00001_.mp4`.

To keep your project organised, copy it into:
`D:\SocialStudioAI\GeneratedVideos\Drafts\`
and rename it with the next number, e.g. `Black_Luxury_SUV_Coastal_Sunset_002.mp4`. **Never overwrite an existing file.**

(The Video Engine control panel does this copying, numbering and recipe-saving automatically — another reason to prefer it.)

---

## Part 4 — Judging the quality

Watch the clip and check:

- Does the SUV look like a real car (correct proportions, four wheels touching the road)?
- Do the wheels appear to rotate naturally?
- Are reflections and sunset lighting believable?
- Is the camera movement smooth?
- Any weird text, logos or melting shapes?

Honest expectations for this first test: **1.4 seconds at 480p is a pipeline proof, not a finished advert.** Small imperfections are normal at this size. Write down what you like/dislike — the next improvements (longer clips, 720p, better prompts, image-to-video with a reference car photo) are listed in the engine guide.

- Happy with it? Move the file from `Drafts` to `Final` (or press **Approve** in the control panel).
- Not happy? Move it to `Failed` (or press **Reject**) and note what was wrong — that note guides the next attempt.

---

## Quick reference — the exact settings used for video 001

| Item | Value |
|---|---|
| Diffusion model | `wan2.2_ti2v_5B_fp16.safetensors` (5B — NOT 14B) |
| Text encoder | `umt5_xxl_fp8_e4m3fn_scaled.safetensors` |
| VAE | `wan2.2_vae.safetensors` |
| Resolution | 832 × 480 |
| Frames / FPS | 33 / 24 (1.375 s) |
| Sampler / Scheduler | uni_pc / simple |
| Steps / CFG / Shift | 20 / 5 / 8 |
| Seed | 898471028164125 (fixed, reproducible) |
| Generation time | 127 seconds |
| Verified | 33/33 frames decoded, h264 MP4, 392 KB |

Full proof: `D:\SocialStudioAI\Reports\Generation_Logs\generation_001_report.txt`