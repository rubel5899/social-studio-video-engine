# How to Use the Social Studio Video Engine

This is your **everyday tool** for making AI videos on your own computer — free, private, no internet needed for generation.

The whole flow is: **describe your idea → press Generate → watch it → Approve or Reject.** That's it.

![The control panel](images/04_control_panel.jpeg)

---

## Part 1 — Open the application (one double-click)

1. Open **File Explorer** and go to **Local Disk (D:) → SocialStudioAI**.
2. Double-click the file **`Start Video Engine`** (it may show as `Start Video Engine.bat`).
3. A black window appears (that's the engine's console — **leave it open**, minimised is fine), and your web browser opens the control panel automatically.

**What you should see:** a dark page titled **🎬 Social Studio Video Engine** with three sections: *1 · Describe your video*, *2 · Review the result* (appears after a generation), and *3 · Your video library*.

You can also open it any time by typing this into your browser's address bar:
**`http://127.0.0.1:8189`**

**If the browser page doesn't open:** type the address above manually.
**If the black window shows an error and closes:** read the last line, take a photo of it, and tell your assistant.
**If you double-click it twice:** no harm — it detects the running panel and just opens the page again.

### The engine indicator (top right)

- **● engine running** (green) — the AI engine (ComfyUI) is ready. You can generate immediately.
- **● engine stopped** (yellow) — not running yet. Either press **Start engine**, or just press **Generate video** — it starts the engine automatically (takes up to ~2 minutes the first time).
- **Stop engine** frees your graphics card when you're done for the day. Your videos are files on disk; stopping never deletes anything.

**Important:** don't run **Comfy Desktop** and the panel's engine at the same time — they share one "slot" (port 8188). Use one or the other. The panel is the easier option.

---

## Part 2 — Make a video, step by step

### Step 1 — Give it a title
In the box **Video title (used for the file name)**, type a short name, e.g. `Black_Luxury_SUV_Coastal_Sunset`. Letters, numbers, spaces, `_` and `-` only. The file will be saved as `YourTitle_001.mp4`, then `_002`, `_003`… — **previous videos are never overwritten**.

### Step 2 — Choose a template
**Template** → keep **Wan 2.2 5B — Cinematic realism (recommended)**. It's the verified setup for your RTX 3060 12GB. (More templates can be added later.)

### Step 3 — Describe your idea
In **Your idea / advertising prompt (plain English)**, write what you want to see. The SUV advert prompt is pre-filled as a working example — replace it with your own idea.

Good prompts describe: **subject + action + setting + lighting + camera movement + style**. Example:
> "A cinematic close-up of a barista pouring latte art in a warm cosy café, morning sunlight through the window, slow camera push-in, photorealistic, shallow depth of field."

### Step 4 — Pick quality and duration
- **Quality**: **480p — fast & safe (recommended)** for everyday use. **720p** is sharper but much slower and may run out of graphics memory on longer clips — try it only on short durations.
- **Duration**: from **~1.4 seconds (quick test)** up to **~5 seconds (longest)**. Longer = more time and memory. Your verified reference: 1.4 s at 480p took **about 2 minutes**.

### Step 5 — Press **▶ Generate video**
**What you should see:** a progress bar appears under the button with text like *"Generating video on your GPU… step 7 of 20 (35%)"*. Keep the page open. The button stays greyed out until the job finishes — one video at a time keeps your GPU safe.

**If it says "A generation is already running":** wait for the current one to finish.
**If it fails:** the exact reason appears in red under the button. Nothing is lost — tell your assistant the red text, or press Generate again.

### Step 6 — Watch and decide
When it finishes, section **2 · Review the result** appears with the video playing right in the page, plus a line confirming size, frames verified and time taken.

- Happy with it? Press **✔ Approve → Final**. The file moves to `GeneratedVideos\Final`.
- Not happy? Press **✘ Reject → Failed**. The file moves to `GeneratedVideos\Failed` (kept, not deleted, so problems can be diagnosed).

Either way, the exact prompt and settings are saved automatically next to the video as a `.json` file, and a copy goes into the `Prompts` folder — so any video can be recreated exactly.

### Step 7 — Find your videos
Section **3 · Your video library** lists everything, with tabs **Drafts**, **Final**, **Failed** and a **play** link for each file. Every video in **Drafts** also has its own **✔ Approve** and **✘ Reject** buttons right in the list — so you can decide on older drafts too, not just the newest one.

On disk they live in:
- `D:\SocialStudioAI\GeneratedVideos\Drafts` — new, awaiting your decision
- `D:\SocialStudioAI\GeneratedVideos\Final` — approved
- `D:\SocialStudioAI\GeneratedVideos\Failed` — rejected/failed

You can double-click any MP4 in File Explorer to play it in your normal video player.

---

## Part 3 — When you're finished

1. Press **Stop engine** (top right) to free your graphics card.
2. Close the browser page.
3. Close the black console window (click its **X**).

Next time, just double-click **`Start Video Engine`** again.

---

## Troubleshooting quick table

| What you see | What to do |
|---|---|
| Page won't load at `http://127.0.0.1:8189` | Double-click `Start Video Engine.bat` again; make sure the black window stays open |
| "engine stopped" won't turn green | Press **Start engine** and wait up to 2 minutes; if it errors, check `Reports\Generation_Logs\comfyui_server.log` or tell your assistant |
| Comfy Desktop won't start / port busy | The panel's engine is running — press **Stop engine** in the panel first |
| Generation fails with red text | Note the exact text; common causes are 720p + long duration (memory). Try 480p and a shorter duration |
| Video looks wrong but plays | Press **✘ Reject → Failed** and describe what's wrong — that guides the next attempt |
| Everything is slow | Close other GPU-heavy apps (games, other AI tools) while generating |

---

## What's next (recommended improvements, in order)

1. **Longer clips at 480p** — try ~3.4 s (81 frames) next; expect roughly 5–8 minutes.
2. **Image-to-video** — give the engine a real photo of a car/product as the first frame for far more control (the workflow already supports it; the panel can gain an "upload reference image" option).
3. **720p short clips** — sharper output for final adverts, once durations are proven safe.
4. **Prompt library** — save your best prompts as one-click templates in the panel.
5. **Social Studio integration** — connect the engine to your Social Studio project so approved videos flow straight into your content pipeline (design proposal available on request).

All of these stay free and local. Nothing here sends your prompts or videos to any cloud service.