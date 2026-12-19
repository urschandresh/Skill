#!/usr/bin/env python3
"""Reusable short-form "what's in my bag" reel pipeline.

Usage:
    python3 EDIT_VIDEO.py RAW.mp4 [OUT_DIR]

Everything that is specific to one video lives in TIMELINE / INVENTORY below:
edit those tables for new footage and re-run. The raw file is only read.

Pipeline:
  1. Cut each timeline segment from the raw clip (frame-accurate re-encode),
     retime it to its output length (variable speed), apply an optional digital
     zoom, scale to 1080x1920 and grade it.
  2. Concatenate the segments into a silent base video.
  3. Synthesise an original music bed (120 BPM; every cut lands on an 8th note)
     plus typewriter ticks and title pops.  No third-party audio is used.
  4. Composite title, stickers and typewriter captions frame by frame (Pillow)
     and encode H.264 / AAC.
  5. Write PRODUCT_INVENTORY.csv, EDIT_TIMELINE.json and a preview frame.
"""
import csv, json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
BPM = 120
SR = 44100
FONT_CAPTION = os.path.join(HERE, "fonts", "Anton-Regular.ttf")
FONT_TITLE = os.path.join(HERE, "fonts", "Baloo2.ttf")
GRADE = "eq=contrast=1.06:brightness=0.012:saturation=1.12:gamma=1.02,unsharp=5:5:0.45:5:5:0.0"

# ---------------------------------------------------------------------------
# Edit decision list.  src = seconds in the raw clip, out = output seconds
# (multiples of 0.25 s = one 8th note at 120 BPM).  pos = caption placement:
# "top" (upper centre) or "low" (over the empty table, used when the product
# is held high).  zoom = (factor, centre_x, centre_y) in normalised raw coords.
# ---------------------------------------------------------------------------
TIMELINE = [
    dict(id="hook",  src=(172.5, 173.1), out=0.50, caption=None, zoom=(1.35, 0.5, 0.52), role="hook: final spread flash"),
    dict(id="P01",   src=(2.6, 6.4),     out=2.25, caption="CLEAR JUNGKOOK BAG", cap_at=1.30, pos="low", role="title + bag reveal"),
    dict(id="P02",   src=(6.6, 9.4),     out=1.25, caption="FLORAL BAG STRAP", pos="low"),
    dict(id="P03",   src=(10.8, 14.4),   out=1.50, caption="PHOTOCARD HOLDER KEYCHAIN", pos="top", zoom=(1.12, 0.45, 0.55)),
    dict(id="P04",   src=(36.4, 40.0),   out=1.25, caption="COMPACT UMBRELLA", pos="low"),
    dict(id="P05",   src=(43.8, 48.4),   out=1.75, caption="JUNGKOOK HAND FAN", pos="low"),
    dict(id="P06",   src=(50.9, 52.2),   out=1.25, caption="DETTOL HAND SANITIZER", pos="low", zoom=(1.2, 0.55, 0.40)),
    dict(id="P07",   src=(55.9, 57.5),   out=1.25, caption="ORANGE MINI CASE", pos="low", zoom=(1.25, 0.45, 0.45)),
    dict(id="P08",   src=(60.4, 62.6),   out=1.25, caption="PINK LIP BALM + HEART KEYCHAIN", pos="low", zoom=(1.25, 0.50, 0.40)),
    dict(id="P09",   src=(66.4, 69.2),   out=1.25, caption="PINK MINI POUCH", pos="low", zoom=(1.2, 0.45, 0.40)),
    dict(id="P10",   src=(73.6, 77.6),   out=1.50, caption="RAINCARE RAIN PONCHO", pos="low"),
    dict(id="P11a",  src=(80.2, 83.0),   out=1.00, caption="ARMY BOMB LIGHT STICK", pos="low"),
    dict(id="P11b",  src=(85.0, 90.4),   out=1.75, caption="ARMY BOMB LIGHT STICK", sub="LIGHT CHECK!", pos="low", continue_caption=True),
    dict(id="P12",   src=(98.9, 100.5),  out=1.25, caption="LIQUID I.V. HYDRATION STICKS", pos="low"),
    dict(id="P13",   src=(104.6, 106.4), out=1.25, caption="WHITE SLIPPERS", pos="low"),
    dict(id="P14",   src=(108.8, 110.9), out=1.25, caption="JUNGKOOK NAME BANNER", pos="low"),
    dict(id="P15",   src=(115.6, 117.6), out=1.25, caption="PINK FACE MASKS", pos="low", zoom=(1.15, 0.50, 0.35)),
    dict(id="P16",   src=(120.8, 121.9), out=1.00, caption="PHONE", pos="low", zoom=(1.15, 0.55, 0.30)),
    dict(id="P17",   src=(132.4, 136.4), out=1.50, caption="FILM-STRIP PHOTO INSERT", pos="low", zoom=(1.12, 0.50, 0.45)),
    dict(id="P18a",  src=(153.0, 156.0), out=1.00, caption="PHOTO-STRIP FREEBIES", sub="A WHOLE BAG FULL", pos="low"),
    dict(id="P18b",  src=(158.4, 160.4), out=1.25, caption="PHOTO-STRIP FREEBIES", sub="A WHOLE BAG FULL", pos="low", continue_caption=True),
    dict(id="end1",  src=(172.2, 173.4), out=1.00, caption=None, zoom=(1.35, 0.5, 0.52), role="final reveal"),
    dict(id="end2",  src=(174.6, 176.2), out=1.25, caption=None, zoom=(1.35, 0.5, 0.52), role="final reveal (thumbs up)"),
]

TITLE = dict(lines=[("what's in", (255, 95, 162)), ("my bag", (255, 222, 89))],
             pill="JUNGKOOK BAG EDITION", start=0.0, end=1.55)
OUTRO = dict(lines=[("that's", (255, 95, 162)), ("everything!", (255, 222, 89))])

# Product inventory (source timestamps in seconds of the raw clip).
# status: confirmed = name/brand legible or unambiguous; review = generic
# description, please check before publishing.
INVENTORY = [
    ("P01", "Clear PVC crossbody bag decorated for Jungkook (BTS)", "", "confirmed", 0.0, 4.5, "0.0-6.0 bag shown & turned", "starting state, fully decorated"),
    ("P02", "Floral bag strap (cream with blue flowers)", "", "confirmed", 0.0, 1.5, "6.5-10.0 strap unclipped", "removed"),
    ("P03", "Photocard holder keychain on pink/purple lanyard", "", "confirmed", 0.0, 11.2, "10.5-17.0 unclipped & shown", "removed; lanyard print not legible"),
    ("P04", "Compact umbrella (navy)", "", "confirmed", 36.0, 38.5, "36.0-41.0 taken out & shown", "removed"),
    ("P05", "Two-sided Jungkook photo hand fan (green bunny side / photo side)", "", "confirmed", 0.0, 44.3, "43.0-48.5 taken out, flipped to show both sides", "visible inside bag from 0.0"),
    ("P06", "Hand sanitizer", "Dettol", "confirmed", 51.0, 51.8, "50.8-52.5 taken out", "brand legible on bottle"),
    ("P07", "Small orange case/bottle with script logo", "", "review", 55.0, 56.6, "54.5-57.6 taken out & shown", "logo not legible; product type not identifiable"),
    ("P08", "Pink lip balm (crayon-style) with gold heart keychain", "", "review", 60.0, 61.8, "60.0-63.0 taken out", "label partly legible ('...lip balm'); brand not legible"),
    ("P09", "Small pink zip pouch", "", "confirmed", 66.0, 68.0, "66.0-70.0 taken out", "contents not shown"),
    ("P10", "Rain poncho / raincoat pack", "raincare", "review", 73.0, 77.0, "73.0-78.0 taken out & shown", "brand legible; item type inferred from pack icons"),
    ("P11", "BTS official light stick (ARMY Bomb)", "BTS / ARMY Bomb", "confirmed", 80.0, 86.5, "80.0-93.0 taken out; 84.5-92.0 switched on, colour modes shown", "version not identifiable"),
    ("P12", "Hydration drink-mix sticks (2)", "Liquid I.V.", "confirmed", 98.0, 99.6, "98.0-101.0 taken out", "brand legible"),
    ("P13", "White slippers in plastic sleeve", "", "confirmed", 104.0, 105.5, "104.0-107.0 taken out & shown", ""),
    ("P14", "JUNGKOOK name banner (insert from front panel)", "", "confirmed", 0.0, 110.0, "108.5-112.0 slid out & shown", "visible on bag front from 0.0"),
    ("P15", "Pink fabric items with loops (appear to be face masks)", "", "review", 115.0, 116.4, "115.0-118.0 taken out", "identity inferred; please confirm"),
    ("P16", "Phone", "", "confirmed", 120.5, 121.3, "120.5-122.0 taken out", "model not identified"),
    ("P17", "Film-strip photo insert (front window display)", "", "confirmed", 0.0, 134.0, "131.5-141.5 pulled out, shown, put back", "visible on bag front from 0.0"),
    ("P18", "Paper bag full of photo-strip packs (likely fan freebies)", "Blinkit x Feeding India (paper bag only)", "review", 150.0, 159.5, "150.0-168.0 bag brought in, opened, one pack shown", "'freebies' inferred from quantity; bag branding is packaging, not the product"),
]
ROLE_EXTRA = {
    "hook": "final spread (opening flash)",
}

# ---------------------------------------------------------------------------
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"command failed: {' '.join(cmd[:6])} ...")
    return r


def plan(timeline):
    """Assign frame-exact output positions (cumulative rounding keeps beat sync)."""
    t = 0.0
    for seg in timeline:
        f0, f1 = round(t * FPS), round((t + seg["out"]) * FPS)
        seg["out_start"], seg["out_end"] = f0 / FPS, f1 / FPS
        seg["frames"] = f1 - f0
        seg["speed"] = round((seg["src"][1] - seg["src"][0]) / (seg["frames"] / FPS), 3)
        t += seg["out"]
    return timeline


def render_segments(raw, timeline, work):
    paths = []
    for i, seg in enumerate(timeline):
        a, b = seg["src"]
        vf = [f"setpts=(PTS-STARTPTS)/{seg['speed']}", f"fps={FPS}"]
        if seg.get("zoom"):
            z, cx, cy = seg["zoom"]
            vf.append(f"crop=iw/{z}:ih/{z}:'min(max(iw*{cx}-iw/{z}/2,0),iw-iw/{z})':'min(max(ih*{cy}-ih/{z}/2,0),ih-ih/{z})'")
        vf += [f"scale={W}:{H}:flags=lanczos", "setsar=1", GRADE, "format=yuv420p"]
        p = os.path.join(work, f"seg_{i:02d}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a + 0.5:.3f}", "-i", raw,
             "-an", "-vf", ",".join(vf), "-frames:v", str(seg["frames"]),
             "-c:v", "libx264", "-preset", "fast", "-crf", "14", p])
        paths.append(p)
    lst = os.path.join(work, "concat.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in paths)
    base = os.path.join(work, "base.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])
    return base

# ----------------------------- graphics ------------------------------------
_font_cache = {}


def font(path, size, variation=None):
    k = (path, size, variation)
    if k not in _font_cache:
        f = ImageFont.truetype(path, size)
        if variation:
            f.set_variation_by_name(variation)
        _font_cache[k] = f
    return _font_cache[k]


def wrap(text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines


def caption_layer(text, nchars, cursor, y_center, sub=None, size=78):
    """White condensed caption with black outline + soft shadow, typed to nchars."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fnt = font(FONT_CAPTION, size)
    full_lines = wrap(text, fnt, 860)
    # reveal characters across the wrapped lines (layout fixed from the full text)
    shown, left = [], nchars
    for ln in full_lines:
        shown.append(ln[:max(0, left)]); left -= len(ln) + 1
    lh = int(size * 1.12)
    block = [(s, full) for s, full in zip(shown, full_lines)]
    sub_f = font(FONT_CAPTION, int(size * 0.62))
    total_h = lh * len(block) + (int(size * 0.8) if sub else 0)
    y = int(y_center - total_h / 2)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd, d = ImageDraw.Draw(shadow), ImageDraw.Draw(img)
    last_xy = None
    for s, full in block:
        x = (W - fnt.getlength(full)) / 2
        if s:
            sd.text((x + 4, y + 6), s, font=fnt, fill=(0, 0, 0, 150))
            d.text((x, y), s, font=fnt, fill="white", stroke_width=5, stroke_fill="black")
            last_xy = (x + fnt.getlength(s), y)
        elif last_xy is None:
            last_xy = (x, y)
        y += lh
    if cursor and last_xy:
        cx, cy = last_xy
        d.rectangle([cx + 6, cy + 8, cx + 12, cy + size + 4], fill="white", outline="black", width=2)
    if sub and nchars >= len(text):
        sx = (W - sub_f.getlength(sub)) / 2
        sd.text((sx + 3, y + 5), sub, font=sub_f, fill=(0, 0, 0, 150))
        d.text((sx, y + 4), sub, font=sub_f, fill=(255, 222, 89), stroke_width=4, stroke_fill="black")
    shadow = shadow.filter(ImageFilter.GaussianBlur(5))
    return Image.alpha_composite(shadow, img)


def heart(d, cx, cy, s, fill, outline="white"):
    pts = []
    for k in range(60):
        t = 2 * math.pi * k / 60
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 17, cy + y * s / 17))
    d.polygon(pts, fill=fill, outline=outline, width=max(3, int(s / 6)))


def sparkle(d, cx, cy, s, fill):
    pts = []
    for k in range(8):
        r = s if k % 2 == 0 else s * 0.28
        a = math.pi / 4 * k - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)


def star(d, cx, cy, s, fill):
    pts = []
    for k in range(10):
        r = s if k % 2 == 0 else s * 0.45
        a = math.pi / 5 * k - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill, outline="white", width=3)


def ease_pop(p):
    """0->1 with a little overshoot."""
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    c1 = 1.70158  # easeOutBack
    return 1 + (c1 + 1) * (p - 1) ** 3 + c1 * (p - 1) ** 2


def title_layer(t, spec, y0=430, pill=True, t0=0.0):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lt = t - t0
    sizes = [150, 160]
    y = y0
    for i, (txt, col) in enumerate(spec["lines"]):
        p = ease_pop((lt - 0.12 * i) / 0.22)
        if p <= 0:
            y += int(sizes[i] * 0.86); continue
        fnt = font(FONT_TITLE, sizes[i], "ExtraBold")
        tw = int(fnt.getlength(txt)) + 60
        th = int(sizes[i] * 1.35)
        layer = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.text((30 + 6, 8), txt, font=fnt, fill=(60, 20, 60, 255), stroke_width=14, stroke_fill=(60, 20, 60, 255))
        ld.text((30, 0), txt, font=fnt, fill=col, stroke_width=9, stroke_fill="white")
        sc = max(0.05, p)
        layer = layer.resize((max(1, int(tw * sc)), max(1, int(th * sc))), Image.LANCZOS)
        rot = -4 if i == 0 else 3
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(layer, (int((W - layer.width) / 2 + (-30 if i == 0 else 40)), int(y + (th - layer.height) / 2)))
        y += int(sizes[i] * 0.86)
    d = ImageDraw.Draw(img)
    # stickers pop in after the words, then twinkle
    sp = ease_pop((lt - 0.30) / 0.2)
    if sp > 0:
        tw_ = 1 + 0.12 * math.sin(lt * 14)
        heart(d, 215, y0 + 10, 46 * sp, (255, 120, 170))
        star(d, 880, y0 + 20, 36 * sp, (255, 210, 80))
        sparkle(d, 160, y0 + 250, 34 * sp * tw_, (255, 255, 255))
        sparkle(d, 930, y0 + 300, 26 * sp / tw_, (255, 240, 150))
        heart(d, 905, y0 + 165, 28 * sp, (183, 156, 255))
        sparkle(d, 330, y0 - 40, 20 * sp * tw_, (127, 224, 196))
    if pill and spec.get("pill"):
        txt = spec["pill"]
        n = int(max(0, (lt - 0.35)) * 45)
        if lt > 0.35:
            pf = font(FONT_TITLE, 54, "ExtraBold")
            pw = int(pf.getlength(txt)) + 70
            px, py = (W - pw) // 2, y + 85
            d.rounded_rectangle([px + 5, py + 7, px + pw + 5, py + 82], radius=40, fill=(60, 20, 60, 200))
            d.rounded_rectangle([px, py, px + pw, py + 76], radius=38, fill=(120, 200, 255), outline="white", width=5)
            shown = txt[:n]
            d.text((px + 35, py + 6), shown, font=pf, fill=(30, 30, 80))
            if n < len(txt):
                cx = px + 35 + pf.getlength(shown)
                d.rectangle([cx + 4, py + 14, cx + 9, py + 62], fill=(30, 30, 80))
    return img


def type_duration(text):
    return min(0.38, 0.06 + 0.016 * len(text))


def build_overlay_schedule(timeline):
    """Per output frame: which caption, how many characters, cursor on/off."""
    total = timeline[-1]["out_end"]
    nfr = round(total * FPS)
    sched = [None] * nfr
    ticks = []  # times (s) of character reveals
    for i, seg in enumerate(timeline):
        if not seg.get("caption"):
            continue
        text = seg["caption"]
        if seg.get("continue_caption"):
            start = None
            for prev in reversed(timeline[:i]):
                if prev.get("caption") == text and "_cap_start" in prev:
                    start = prev["_cap_start"]; break
        else:
            start = seg["out_start"] + seg.get("cap_at", 0.0)
        seg["_cap_start"] = start
        td = type_duration(text)
        seg["caption_in"], seg["caption_typed"], seg["caption_out"] = round(start, 3), round(start + td, 3), seg["out_end"]
        if not seg.get("continue_caption"):
            for k in range(1, len(text) + 1, 2):
                ticks.append(start + td * k / len(text))
        for f in range(round(seg["out_start"] * FPS), round(seg["out_end"] * FPS)):
            t = f / FPS
            if t < start:
                continue
            n = len(text) if t >= start + td else int(len(text) * (t - start) / td) + 1
            sched[f] = (text, n, t < start + td + 0.15 and int(t * 6) % 2 == 0, seg["pos"], seg.get("sub"))
    return sched, ticks

# ------------------------------- audio -------------------------------------

def synth_music(total, ticks, pops):
    n = int(total * SR) + SR
    out = np.zeros(n)
    t_all = np.arange(n) / SR
    beat = 60 / BPM

    def add(sig, at, gain=1.0):
        i = int(at * SR)
        if i >= n:
            return
        j = min(n, i + len(sig))
        out[i:j] += gain * sig[: j - i]

    def note(freq, dur, kind="pluck"):
        tt = np.arange(int(dur * SR)) / SR
        if kind == "pluck":
            env = np.exp(-tt * 7) * np.minimum(1, tt * 400)
            return env * (np.sin(2 * np.pi * freq * tt) + 0.35 * np.sin(4 * np.pi * freq * tt) + 0.12 * np.sin(6 * np.pi * freq * tt))
        if kind == "pad":
            env = np.minimum(1, tt * 3) * np.minimum(1, (dur - tt) * 3)
            return env * (np.sin(2 * np.pi * freq * tt) + 0.5 * np.sin(2 * np.pi * freq * 1.003 * tt) + 0.2 * np.sin(4 * np.pi * freq * tt))
        if kind == "bass":
            env = np.exp(-tt * 3.5) * np.minimum(1, tt * 300)
            return np.tanh(1.6 * env * np.sin(2 * np.pi * freq * tt))
    mid = lambda m: 440 * 2 ** ((m - 69) / 12)
    # F - C - Dm - Bb (one chord per bar = 4 beats)
    chords = [(53, [65, 69, 72, 77]), (48, [64, 67, 72, 76]), (50, [62, 65, 69, 74]), (46, [62, 65, 70, 74])]
    bars = int(total / (4 * beat)) + 2
    rng = np.random.default_rng(7)
    for b in range(bars):
        root, tones = chords[b % 4]
        t0 = b * 4 * beat
        for m in tones[:3]:
            add(note(mid(m), 4 * beat, "pad"), t0, 0.035)
        for k in range(8):  # 8th-note arpeggio
            m = tones[[0, 1, 2, 3, 2, 1, 3, 2][k]] + 12
            add(note(mid(m), 0.45, "pluck"), t0 + k * beat / 2, 0.075 if k % 2 == 0 else 0.05)
        for k in (0, 1.5, 2, 3.5):
            add(note(mid(root - 12), 0.5, "bass"), t0 + k * beat, 0.22)
        for k in range(4):  # kick on every beat
            tt = np.arange(int(0.25 * SR)) / SR
            f = 45 + 90 * np.exp(-tt * 30)
            add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 14), t0 + k * beat, 0.5)
        for k in (1, 3):  # clap
            tt = np.arange(int(0.18 * SR)) / SR
            nz = rng.standard_normal(len(tt))
            nz = np.convolve(nz, [1, -0.9], "same")
            add(nz * np.exp(-tt * 28), t0 + k * beat, 0.09)
        for k in range(8):  # hats on 8ths
            tt = np.arange(int(0.05 * SR)) / SR
            nz = np.diff(rng.standard_normal(len(tt) + 1))
            add(nz * np.exp(-tt * 90), t0 + k * beat / 2 + 0.0, 0.03 if k % 2 else 0.018)
    # gentle intro swell and outro fade
    out *= np.clip(t_all / 0.15, 0, 1)
    fade0 = total - 0.6
    out *= np.where(t_all > fade0, np.clip(1 - (t_all - fade0) / 0.6, 0, 1), 1)
    # SFX: typewriter ticks and title pops
    tt = np.arange(int(0.012 * SR)) / SR
    tick = np.diff(rng.standard_normal(len(tt) + 1)) * np.exp(-tt * 400)
    for t in ticks:
        add(tick, t, 0.05)
    for t in pops:
        tt = np.arange(int(0.09 * SR)) / SR
        f = 700 + 900 * tt / 0.09
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 40), t, 0.12)
    out = out[: int(total * SR)]
    out = out / (np.max(np.abs(out)) + 1e-9) * 10 ** (-1.5 / 20)  # peak -1.5 dBFS
    return out


def write_wav(path, mono):
    st = np.stack([mono, mono], 1)
    data = (np.clip(st, -1, 1) * 32767).astype("<i2").tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data)

# ------------------------------ composite ----------------------------------

def composite(base, wav, out_mp4, timeline, sched, preview_path=None, preview_time=None):
    total_frames = len(sched)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
                            "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k",
                            "-movflags", "+faststart", "-shortest", out_mp4], stdin=subprocess.PIPE)
    cache = {}
    end_seg_start = [s for s in timeline if s["id"].startswith("end")][0]["out_start"]
    fsize = W * H * 3
    for f in range(total_frames):
        buf = dec.stdout.read(fsize)
        if len(buf) < fsize:
            break
        frame = Image.frombuffer("RGB", (W, H), buf).convert("RGBA")
        t = f / FPS
        if TITLE["start"] <= t < TITLE["end"]:
            frame.alpha_composite(title_layer(t, TITLE))
        elif TITLE["end"] <= t < TITLE["end"] + 0.15:  # quick fade out
            lay = title_layer(t, TITLE)
            a = 1 - (t - TITLE["end"]) / 0.15
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
            frame.alpha_composite(lay)
        if t >= end_seg_start:
            frame.alpha_composite(title_layer(t, OUTRO, y0=290, pill=False, t0=end_seg_start))
        s = sched[f]
        if s:
            text, n, cursor, pos, sub = s
            key = (text, n, cursor, pos, sub)
            if key not in cache:
                y = 330 if pos == "top" else 1300
                cache[key] = caption_layer(text, n, cursor, y, sub)
            frame.alpha_composite(cache[key])
        rgb = frame.convert("RGB")
        if preview_path and preview_time is not None and f == round(preview_time * FPS):
            rgb.save(preview_path, quality=92)
        enc.stdin.write(rgb.tobytes())
    enc.stdin.close(); enc.wait(); dec.wait()
    if enc.returncode != 0:
        raise SystemExit("encode failed")

# -------------------------------- main -------------------------------------

def main():
    raw = sys.argv[1]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else HERE
    out_dir = os.path.abspath(out_dir)
    work = os.path.join(out_dir, "_work")
    os.makedirs(work, exist_ok=True)
    final = os.path.join(out_dir, "FINAL_REEL.mp4")
    if os.path.abspath(final) == os.path.abspath(raw):
        raise SystemExit("refusing to overwrite the source video")
    timeline = plan([dict(s) for s in TIMELINE])
    total = timeline[-1]["out_end"]
    print(f"segments={len(timeline)} duration={total:.2f}s")
    base = render_segments(raw, timeline, work)
    sched, ticks = build_overlay_schedule(timeline)
    pops = [TITLE["start"] + 0.0, TITLE["start"] + 0.12, TITLE["start"] + 0.30,
            [s for s in timeline if s["id"].startswith("end")][0]["out_start"]]
    wav = os.path.join(work, "music.wav")
    write_wav(wav, synth_music(total, ticks, pops))
    prev_seg = [s for s in timeline if s["id"] == "P11b"][0]
    composite(base, wav, final, timeline, sched, os.path.join(out_dir, "FINAL_REEL_PREVIEW.jpg"),
              prev_seg["out_start"] + 0.9)
    # timeline JSON
    tl = dict(source=os.path.basename(raw), output="FINAL_REEL.mp4", resolution=f"{W}x{H}", fps=FPS,
              duration_s=round(total, 3), music=dict(type="original synthesised bed", bpm=BPM,
              note="every cut falls on an 8th-note boundary"),
              title=dict(text=" / ".join(l for l, _ in TITLE["lines"]), pill=TITLE["pill"], out=[TITLE["start"], TITLE["end"]]),
              outro=dict(text=" ".join(l for l, _ in OUTRO["lines"])),
              segments=[dict(id=s["id"], src_in=s["src"][0], src_out=s["src"][1],
                             out_in=round(s["out_start"], 3), out_out=round(s["out_end"], 3),
                             frames=s["frames"], speed=s["speed"], zoom=s.get("zoom"),
                             caption=s.get("caption"), sub=s.get("sub"), caption_pos=s.get("pos"),
                             caption_in=s.get("caption_in"), caption_fully_typed=s.get("caption_typed"),
                             caption_out=s.get("caption_out"), role=s.get("role", "product"))
                        for s in timeline])
    with open(os.path.join(out_dir, "EDIT_TIMELINE.json"), "w") as f:
        json.dump(tl, f, indent=2)
    # inventory CSV
    out_times = {}
    for s in timeline:
        pid = s["id"][:3]
        if pid.startswith("P"):
            out_times.setdefault(pid, [s["out_start"], s["out_end"], s.get("caption")])
            out_times[pid][1] = s["out_end"]
    with open(os.path.join(out_dir, "PRODUCT_INVENTORY.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "product", "brand", "identification", "first_appearance_s", "best_visibility_s",
                    "actions_s", "notes", "reel_in_s", "reel_out_s", "caption"])
        for pid, name, brand, status, first, best, actions, notes in INVENTORY:
            o = out_times.get(pid, [None, None, None])
            w.writerow([pid, name, brand or "not identifiable", status, first, best, actions, notes,
                        round(o[0], 2) if o[0] is not None else "", round(o[1], 2) if o[1] is not None else "", o[2]])
    print("done:", final)


if __name__ == "__main__":
    main()
