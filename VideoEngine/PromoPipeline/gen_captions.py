# -*- coding: utf-8 -*-
"""Write platform captions, disclosure copy and subtitle sidecars from verified data.

Caller: run directly by the assistant with the ComfyUI venv Python.
Reads:  storyboard.json + Reports/voiceover_settings.json (actual measured durations)
Writes: Captions/*.md, Scripts/disclosure.txt, Subtitles/*.srt and *.vtt
"""
import io
import json
import os
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

CAMP = Path(os.environ.get("SOCIALSTUDIO_CAMPAIGN", r"D:\SocialStudioAI\GeneratedVideos\Drafts\Amazon_Storefront_Promotion"))
SB = json.loads((CAMP / "Scripts" / "storyboard.json").read_text(encoding="utf-8"))
VO = json.loads((CAMP / "Reports" / "voiceover_settings.json").read_text(encoding="utf-8"))
URL_FULL = SB["storefront_url"]
URL_SHORT = SB["storefront_short"]
DISC = SB["disclosure"]


def stamp(seconds):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def vtt_stamp(seconds):
    return stamp(seconds).replace(",", ".")


def subtitles():
    lines = sorted(VO, key=lambda r: r["start"])
    srt, vtt = [], ["WEBVTT", ""]
    for i, r in enumerate(lines, 1):
        start = r["start"]
        end = min(start + r["duration"], start + 6.5)
        srt += [str(i), f"{stamp(start)} --> {stamp(end)}", r["text"], ""]
        vtt += [f"{stamp(start).replace(',', '.')} --> {stamp(end).replace(',', '.')}", r["text"], ""]
    (CAMP / "Subtitles" / "Amazon_Storefront_Promotion.srt").write_text("\n".join(srt), encoding="utf-8")
    (CAMP / "Subtitles" / "Amazon_Storefront_Promotion.vtt").write_text("\n".join(vtt), encoding="utf-8")
    mobile = ["WEBVTT", ""]
    idx = 0
    for r in lines:
        words = r["text"].replace(" P FAS ", " PFAS ").replace("Astro A I", "AstroAI").split()
        chunks, cur = [], ""
        for w in words:
            if len(cur + " " + w) > 42 and cur:
                chunks.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            chunks.append(cur)
        per = r["duration"] / len(chunks) if chunks else r["duration"]
        for j, chunk in enumerate(chunks):
            idx += 1
            st, en = r["start"] + j * per, r["start"] + (j + 1) * per
            mobile += [f"{vtt_stamp(st)} --> {vtt_stamp(en)}", chunk, ""]
    (CAMP / "Subtitles" / "Amazon_Storefront_Promotion_Mobile.vtt").write_text("\n".join(mobile), encoding="utf-8")
    print("Subtitles written:", len(lines), "lines /", idx, "mobile chunks")


def captions():
    disc_line = DISC
    common = f"Storefront: {URL_FULL}\n\n{disc_line}"
    y = f"""DISCOVER SOMETHING WORTH HAVING

A few practical finds from my Amazon storefront — kitchen, home, everyday essentials and more.

{common}

YouTube note: this link is clickable in this description and in the pinned comment. Timestamps:
0:00 Discover something worth having
0:05 Everyday discoveries
0:15 Featured finds
0:35 More to explore
0:47 Visit my storefront
0:56 Disclosure

#AmazonFinds #Storefront #HomeEssentials
"""
    tt = f"""Things worth having ✨ A few finds from my Amazon storefront — kitchen, home and everyday essentials.

Tap the link in my bio to explore: {URL_SHORT}

{disc_line}

#AmazonFinds #HomeFinds #KitchenEssentials #EverydayEssentials #AmazonStorefront
"""
    ig = f"""Discover something worth having ✨

A curated mix of practical picks for the kitchen, desk and home. Explore them all at the link in my bio: {URL_SHORT}

{disc_line}

#AmazonFinds #AmazonStorefront #HomeEssentials #KitchenFinds #DeskSetup
"""
    fb = f"""Discover something worth having.

Here are a few finds from my Amazon storefront — practical picks for the kitchen, home and everyday life.

Explore the full collection: {URL_FULL}

{disc_line}
"""
    x = f"""Discover something worth having — a few practical finds from my Amazon storefront.

Explore: {URL_FULL}

{disc_line}
"""
    for name, text in [("YouTube", y), ("TikTok", tt), ("Instagram", ig), ("Facebook", fb), ("X", x)]:
        (CAMP / "Captions" / f"Caption_{name}.md").write_text(text, encoding="utf-8")
    (CAMP / "Captions" / "disclosure.txt").write_text(
        DISC + "\n\nRequired on screen, in voiceover context, and in every platform caption.\n"
        "Social-app captions: links are generally not clickable — use 'link in bio' where noted.\n"
        "No claim of Amazon sponsorship or endorsement is made in this video.",
        encoding="utf-8")
    print("Platform captions written.")


if __name__ == "__main__":
    subtitles()
    captions()