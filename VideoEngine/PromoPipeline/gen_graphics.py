# -*- coding: utf-8 -*-
"""Render the end cards and campaign thumbnails with Pillow (no cloud, no templates).

Caller: run directly by the assistant with the ComfyUI venv Python.
Reads:  <campaign>\\Assets\\ProductImages\\*.jpg, storyboard.json (URL/disclosure)
Writes: <campaign>\\Assets\\Endcard_Vertical.png, Endcard_Horizontal.png,
        <campaign>\\Thumbnails\\Thumbnail_Vertical.png, Thumbnail_Horizontal.png
"""
import io
import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = Path(r"D:\SocialStudioAI")
CAMP = Path(os.environ.get("SOCIALSTUDIO_CAMPAIGN", str(ROOT / "GeneratedVideos" / "Drafts" / "Amazon_Storefront_Promotion")))
SB = json.loads((CAMP / "Scripts" / "storyboard.json").read_text(encoding="utf-8"))
URL = SB["storefront_short"]
DISC = SB["disclosure"]
FONT_B = "C:/Windows/Fonts/arialbd.ttf"
FONT_R = "C:/Windows/Fonts/arial.ttf"
PRODUCTS = ["cosori_turboblaze_air_fryer", "carote_21pc_cookware_set",
            "stanley_quencher_h2o_40oz", "bedsure_gentlesoft_throw",
            "astroai_l7_tire_inflator"]


def font(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size)


def gradient(w, h, top=(11, 18, 32), bottom=(23, 26, 38)):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        f = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * f) for a, b in zip(top, bottom)))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([w * 0.5 - w * 0.75, -h * 0.35, w * 0.5 + w * 0.75, h * 0.45],
               fill=(214, 158, 80, 52))
    gd.ellipse([-w * 0.3, h * 0.55, w * 0.7, h * 1.25], fill=(42, 92, 120, 34))
    glow = glow.filter(ImageFilter.GaussianBlur(w // 8))
    return Image.alpha_composite(img.convert("RGBA"), glow)


def centered(d, xy, text, fnt, fill, anchor="mm"):
    d.text(xy, text, font=fnt, fill=fill, anchor=anchor)


def pill(d, box, text, fnt, fill, bg, outline=None):
    d.rounded_rectangle(box, radius=(box[3] - box[1]) // 2, fill=bg, outline=outline, width=2)
    d.text(((box[0] + box[2]) // 2, (box[1] + box[3]) // 2), text,
           font=fnt, fill=fill, anchor="mm")


def wrap(d, text, fnt, max_width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def endcard(w, h, path):
    img = gradient(w, h)
    d = ImageDraw.Draw(img)
    cream, gold, muted = (250, 244, 232, 255), (232, 186, 112, 255), (190, 200, 214, 255)
    if h > w:
        d.line([(w // 2 - 110, 300), (w // 2 + 110, 300)], fill=gold, width=5)
        centered(d, (w // 2, 380), "MY AMAZON STOREFRONT", font(38), gold)
        for i, line in enumerate(["Discover", "Something", "Worth Having"]):
            centered(d, (w // 2, 620 + i * 145), line, font(104), cream)
        pill(d, (140, 1130, w - 140, 1260), URL, font(48, False), cream, (24, 34, 50, 245), gold)
        centered(d, (w // 2, 1350), "Explore my recommended products", font(40, False), muted)
        d.line([(180, 1470), (w - 180, 1470)], fill=(120, 132, 150, 120), width=2)
        y = 1560
        for line in wrap(d, DISC, font(34, False), w - 180):
            centered(d, (w // 2, y), line, font(34, False), muted)
            y += 54
    else:
        d.line([(220, 210), (400, 210)], fill=gold, width=5)
        d.text((220, 270), "MY AMAZON STOREFRONT", font=font(36), fill=gold)
        d.text((220, 380), "Discover Something", font=font(112), fill=cream)
        d.text((220, 520), "Worth Having", font=font(112), fill=cream)
        pill(d, (225, 700, 1190, 800), URL, font(46, False), cream, (24, 34, 50, 245), gold)
        d.text((225, 855), "Explore my recommended products", font=font(34, False), fill=muted)
        for slug, x in zip(PRODUCTS[:3], [1320, 1510, 1700]):
            p = CAMP / "Assets" / "ProductImages" / f"{slug}.jpg"
            if p.exists():
                im = ImageOps.contain(Image.open(p).convert("RGBA"), (240, 600))
                img.alpha_composite(im, (x - im.width // 2, 660 - im.height // 2))
        d = ImageDraw.Draw(img)
        d.text((220, 1010), DISC, font=font(28, False), fill=muted)
    img.convert("RGB").save(path, quality=96)
    print("Saved", path.name, img.size)


def thumbnail(w, h, path):
    img = gradient(w, h, top=(12, 20, 36), bottom=(32, 22, 24))
    d = ImageDraw.Draw(img)
    cream, gold = (252, 246, 235, 255), (235, 185, 105, 255)
    if h > w:
        for y, line, col in [(240, "DISCOVER", gold), (380, "SOMETHING", cream),
                             (520, "WORTH", cream), (660, "HAVING", cream)]:
            d.text((90, y), line, font=font(112), fill=col)
        d.text((92, 900), "My Amazon Storefront", font=font(52, False), fill=(210, 220, 232, 255))
        for slug, box in zip(PRODUCTS[:3], [(90, 1120, 520, 1550), (560, 1120, 990, 1550),
                                             (90, 1590, 990, 1830)]):
            p = CAMP / "Assets" / "ProductImages" / f"{slug}.jpg"
            if p.exists():
                im = ImageOps.fit(Image.open(p).convert("RGBA"),
                                  (box[2] - box[0], box[3] - box[1]), method=Image.Resampling.LANCZOS)
                img.alpha_composite(im, (box[0], box[1]))
    else:
        d.text((120, 180), "DISCOVER SOMETHING", font=font(106), fill=gold)
        d.text((120, 330), "WORTH HAVING", font=font(106), fill=cream)
        d.text((125, 530), "My Amazon Storefront  ·  " + URL, font=font(44, False), fill=(210, 220, 232, 255))
        for i, slug in enumerate(PRODUCTS[:4]):
            p = CAMP / "Assets" / "ProductImages" / f"{slug}.jpg"
            if p.exists():
                im = ImageOps.fit(Image.open(p).convert("RGBA"), (400, 400), method=Image.Resampling.LANCZOS)
                img.alpha_composite(im, (120 + i * 420, 640))
    img.convert("RGB").save(path, quality=96)
    print("Saved", path.name, img.size)


def storefront_vertical(w, h, path):
    """Phone-framed public storefront screenshot for the vertical call-to-action."""
    img = gradient(w, h, top=(10, 17, 31), bottom=(18, 24, 36))
    shot = Image.open(CAMP / "Assets" / "Storefront" / "storefront_top.png").convert("RGB")
    # crop the storefront to its header + first product row
    cw, ch = shot.size
    shot = shot.crop((int(cw * 0.10), 0, int(cw * 0.90), min(ch, int(cw * 0.60))))
    tw = 940
    shot = shot.resize((tw, int(shot.height * tw / shot.width)), Image.Resampling.LANCZOS)
    # soft shadow behind the phone
    pad, r = 34, 38
    card = Image.new("RGBA", (shot.width + pad * 2, shot.height + pad * 2 + 90), (14, 20, 32, 255))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, card.width - 1, card.height - 1), radius=r, fill=(30, 40, 58, 255))
    cd.rounded_rectangle((pad - 8, pad - 8, pad + shot.width + 8, pad + shot.height + 8),
                         radius=14, fill=(232, 186, 112, 180))
    card.alpha_composite(shot.convert("RGBA"), (pad, pad))
    cd = ImageDraw.Draw(card)
    centered(cd, (card.width // 2, pad + shot.height + 48), URL, font(38, False), (235, 240, 248, 255))
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    x = (w - card.width) // 2
    y = 640
    sd.rounded_rectangle((x - 10, y - 10, x + card.width + 10, y + card.height + 10),
                         radius=r + 10, fill=(0, 0, 0, 120))
    shadow = shadow.filter(ImageFilter.GaussianBlur(35))
    img = Image.alpha_composite(img, shadow)
    img.alpha_composite(card, (x, y))
    img.convert("RGB").save(path, quality=96)
    print("Saved", path.name, img.size)


def main():
    endcard(1080, 1920, CAMP / "Assets" / "Endcard_Vertical.png")
    endcard(1920, 1080, CAMP / "Assets" / "Endcard_Horizontal.png")
    storefront_vertical(1080, 1920, CAMP / "Assets" / "Storefront_Vertical.png")
    thumbnail(1080, 1920, CAMP / "Thumbnails" / "Thumbnail_Vertical.png")
    thumbnail(1920, 1080, CAMP / "Thumbnails" / "Thumbnail_Horizontal.png")


if __name__ == "__main__":
    main()