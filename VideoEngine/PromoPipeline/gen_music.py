# -*- coding: utf-8 -*-
"""Synthesize a warm, modern 60-second ambient bed for the promo (fully owned audio).

Caller: run directly by the assistant with the ComfyUI venv Python.
Writes: <campaign>\\Audio\\Music\\ambient_bed.wav (44.1 kHz stereo PCM)
Design: gentle Am9 - Fmaj7 - Cmaj7 - G6 pad progression, soft bell arpeggio,
sub bass, light kick/hat pulse and soft transition swells. Restrained enough
to sit under narration without competing with it. No third-party samples.
"""
import io
import os
import sys
import wave
from pathlib import Path

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

OUT = Path(os.environ.get("SOCIALSTUDIO_CAMPAIGN", r"D:\SocialStudioAI\GeneratedVideos\Drafts\Amazon_Storefront_Promotion")) / "Audio" / "Music" / "ambient_bed.wav"
SR = 44100
DUR = 62.0
N = int(SR * DUR)
t = np.arange(N) / SR

CHORDS = [
    # (root midi, [chord midi notes])
    (45, [57, 60, 64, 67, 71]),   # Am9
    (41, [53, 57, 60, 64, 69]),   # Fmaj7
    (48, [55, 60, 64, 67, 71]),   # Cmaj7 (voiced)
    (43, [55, 59, 62, 67, 69]),   # G6
]
BAR = 4.0


def midi(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def env_adsr(n, attack, release):
    e = np.ones(n)
    a = int(attack * SR)
    r = int(release * SR)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def add_pad(buf, start, dur, notes):
    n = int(dur * SR)
    i0 = int(start * SR)
    if i0 + n > len(buf):
        n = len(buf) - i0
    if n <= 0:
        return
    local = np.arange(n) / SR
    e = env_adsr(n, 0.55, 0.8)
    wave_ = np.zeros(n)
    for j, note in enumerate(notes):
        f = midi(note)
        det = 0.997 + 0.0015 * j
        wave_ += (np.sin(2 * np.pi * f * det * local) * 0.6
                  + np.sin(2 * np.pi * f * 2 * local) * 0.12
                  + np.sin(2 * np.pi * f * 0.5 * local) * 0.18)
    buf[i0:i0 + n] += (wave_ / len(notes)) * e * 0.30


def add_bells(buf, start, dur, notes):
    n = int(dur * SR)
    i0 = int(start * SR)
    if i0 + n > len(buf):
        n = len(buf) - i0
    if n <= 0:
        return
    pattern = [0, 2, 1, 3, 2, 4, 1, 2]
    step = dur / len(pattern)
    for k, idx in enumerate(pattern):
        s = int(k * step * SR)
        length = min(int(1.1 * SR), n - s)
        if length <= 0:
            continue
        f = midi(notes[idx % len(notes)] + 12)
        x = np.arange(length) / SR
        decay = np.exp(-3.0 * x)
        tone = (np.sin(2 * np.pi * f * x) * 0.7
                + np.sin(2 * np.pi * f * 2.01 * x) * 0.16)
        buf[i0 + s:i0 + s + length] += tone * decay * 0.055


def add_bass(buf, start, dur, root):
    n = int(dur * SR)
    i0 = int(start * SR)
    if i0 + n > len(buf):
        n = len(buf) - i0
    if n <= 0:
        return
    local = np.arange(n) / SR
    f = midi(root - 12)
    e = env_adsr(n, 0.05, 0.35)
    buf[i0:i0 + n] += np.sin(2 * np.pi * f * local) * e * 0.14


def add_rhythm(buf, noise):
    # soft kick on beats 1 and 3, brushed hat on 8ths, very low level
    beat = 0.75
    for b in range(int(DUR / beat)):
        st = b * beat
        if b % 4 in (0, 2):
            i0 = int(st * SR)
            n = min(int(0.18 * SR), len(buf) - i0)
            if n > 0:
                x = np.arange(n) / SR
                f = 95 * np.exp(-18 * x) + 45
                buf[i0:i0 + n] += np.sin(2 * np.pi * f * x) * np.exp(-16 * x) * 0.10
        i0 = int((st + beat / 2) * SR)
        n = min(int(0.06 * SR), len(buf) - i0)
        if n > 0:
            seg = noise[i0:i0 + n]
            hp = seg - np.concatenate(([0], seg[:-1]))
            buf[i0:i0 + n] += hp * np.exp(-55 * np.arange(n) / SR) * 0.018


def add_swells(buf):
    # gentle rising air at the scene-change points in the 60s timeline
    rng = np.random.default_rng(42)
    for st in [5.0, 15.0, 35.0, 47.0, 56.0]:
        i0 = int(st * SR)
        n = min(int(0.9 * SR), len(buf) - i0)
        if n <= 0:
            continue
        x = np.arange(n) / SR
        rise = np.sin(np.pi * x / (n / SR)) ** 2
        air = rng.normal(0, 1, n)
        k = 220
        air = np.convolve(air, np.ones(k) / k, mode="same")
        buf[i0:i0 + n] += air / (np.std(air) + 1e-6) * rise * 0.035


def main():
    rng = np.random.default_rng(7)
    left = np.zeros(N)
    right = np.zeros(N)
    for bar_i in range(int(DUR / BAR) + 1):
        root, notes = CHORDS[bar_i % len(CHORDS)]
        st = bar_i * BAR
        add_pad(left, st, BAR + 0.4, notes)
        add_pad(right, st, BAR + 0.4, [n + 0.02 for n in notes])
        add_bass(left, st, BAR, root)
        add_bass(right, st, BAR, root)
        add_bells(left, st, BAR, notes)
        add_bells(right, st + 0.02, BAR, notes)
    noise = rng.normal(0, 1, N)
    add_rhythm(left, noise)
    add_rhythm(right, np.roll(noise, 13))
    add_swells(left)
    add_swells(right)
    for buf in (left, right):
        f = int(1.6 * SR)
        buf[:f] *= np.linspace(0, 1, f)
        o = int(2.0 * SR)
        buf[-o:] *= np.linspace(1, 0, o)
    mix = np.stack([left, right], axis=1)
    mix = np.tanh(mix * 1.15)
    mix *= 0.72 / (np.max(np.abs(mix)) + 1e-9)
    pcm = (mix * 32767).astype(np.int16)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"Music bed written: {OUT} ({OUT.stat().st_size} bytes, {DUR}s)", flush=True)


if __name__ == "__main__":
    main()