#!/usr/bin/env python3
"""BLOODTIDE composer: assemble Blood-rendered scenes, grade, flash, typography.
Usage:
  compose.py preview F [F ...]         -> out/prev_<F>.png  (1080x1920 with type)
  compose.py full out/final.rgb        -> raw RGB24 1080x1920 @30fps
  compose.py poster F out/poster.png
"""
import sys, os, mmap, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
SW, SH = 540, 960          # rendered scene size
W, H = 1080, 1920
FPS = 30.0
SCENES = [("s0", 120), ("s1", 120), ("s2", 120), ("s3", 120), ("s4", 120), ("s5", 240), ("s6", 120)]
START = {}
acc = 0
for nm, n in SCENES:
    START[nm] = acc
    acc += n
TOTAL = acc  # 960

FONT_DIR = os.path.join(ROOT, "fonts")
ANTON = os.path.join(FONT_DIR, "anton.ttf")
MONO = os.path.join(FONT_DIR, "openmono-cond-500.ttf")
MONO_B = os.path.join(FONT_DIR, "openmono-brand-700.ttf")


def smooth(e0, e1, x):
    if x <= e0: return 0.0
    if x >= e1: return 1.0
    u = (x - e0) / (e1 - e0)
    return u * u * (3 - 2 * u)


def render_line(text, font_path, size, tracking, color, glow=None, glow_blur=0, glow_gain=0.0, weight=None):
    """Rasterise a line of tracked text. Returns (premult rgb, alpha, ink_center_x, ink_top, ink_w, ink_h)."""
    font = ImageFont.truetype(font_path, size)
    widths = []
    ascent, descent = font.getmetrics()
    lh = ascent + descent
    for ch in text:
        widths.append(font.getlength(ch) + tracking)
    total = sum(widths) - tracking if text else 0
    pad = int(max(40, glow_blur * 3 + 8))
    tw = int(total + pad * 2)
    th = int(lh + pad * 2)
    mask = Image.new("L", (tw, th), 0)
    dr = ImageDraw.Draw(mask)
    x = pad
    for ch, w in zip(text, widths):
        dr.text((x, pad), ch, font=font, fill=255)
        if weight is not None:
            dr.text((x + weight, pad), ch, font=font, fill=255)
        x += w
    bb = mask.getbbox()
    if bb is None:
        bb = (pad, pad, tw - 1, th - 1)
    m = np.asarray(mask, np.float32) / 255.0
    rgb = np.zeros((th, tw, 3), np.float32)
    alpha = m.copy()
    if glow is not None and glow_gain > 0:
        gm = np.asarray(mask.filter(ImageFilter.GaussianBlur(glow_blur)), np.float32) / 255.0
        g1 = np.clip(gm * glow_gain, 0, 1)
        for k in range(3):
            rgb[:, :, k] += glow[k] * g1
        alpha = np.clip(alpha + g1 * 0.85, 0, 1)
    for k in range(3):
        rgb[:, :, k] = rgb[:, :, k] * (1 - m) + color[k] * m
    rgb *= alpha[:, :, None]
    ink_cx = (bb[0] + bb[2]) * 0.5
    ink_top = bb[1]
    ink_w = bb[2] - bb[0]
    ink_h = bb[3] - bb[1]
    return rgb, alpha, ink_cx, ink_top, ink_w, ink_h


class Layer:
    def __init__(self, rgb, alpha, ink_cx, ink_top, x, y, f_in, f_out, fade=10.0, max_alpha=1.0):
        # ink top-left goes to (x - ink_w/2, y) for centered text; caller gives x already adjusted
        self.f_in, self.f_out, self.fade, self.max_alpha = f_in, f_out, fade, max_alpha
        th, tw, _ = rgb.shape
        ox = int(round(x - ink_cx))
        oy = int(round(y - ink_top))
        self.x0 = max(0, ox); self.y0 = max(0, oy)
        self.x1 = min(W, ox + tw); self.y1 = min(H, oy + th)
        sx0 = self.x0 - ox; sy0 = self.y0 - oy
        self.rgb = rgb[sy0:sy0 + (self.y1 - self.y0), sx0:sx0 + (self.x1 - self.x0)].copy()
        self.a = alpha[sy0:sy0 + (self.y1 - self.y0), sx0:sx0 + (self.x1 - self.x0)].copy()

    def alpha_at(self, f):
        a = smooth(self.f_in, self.f_in + self.fade, f) * (1.0 - smooth(self.f_out - self.fade, self.f_out, f))
        return a * self.max_alpha

    def apply(self, img, f):
        a = self.alpha_at(f)
        if a <= 0.001:
            return
        x0, y0, x1, y1 = self.x0, self.y0, self.x1, self.y1
        reg = img[y0:y1, x0:x1]
        reg *= (1.0 - self.a[:, :, None] * a)
        reg += self.rgb * a


LAYERS = []

def add(text, font, size, tracking, color, glow, y, f_in, f_out, fade=10.0, x=W // 2, glow_blur=14, glow_gain=0.55, max_alpha=1.0, weight=None):
    # y is the top of the ink. x is the horizontal centre of the ink.
    rgb, alpha, icx, itop, iw, ih = render_line(text, font, size, tracking, color, glow, glow_blur, glow_gain, weight)
    LAYERS.append(Layer(rgb, alpha, icx, itop, x, y, f_in, f_out, fade, max_alpha=max_alpha))


# colours
WARM = (1.0, 0.94, 0.90)
CRIM = (1.0, 0.20, 0.24)
GOLD = (1.0, 0.82, 0.55)
DIM = (0.86, 0.62, 0.62)

# ---- opening title (over s0, frames 0-119)
add("BLOODTIDE", ANTON, 150, 14, WARM, (1.0, 0.08, 0.14), 690, 14, 104, fade=18, glow_blur=22, glow_gain=0.75)
add("AN ALIEN OCEAN, COMPUTED IN BLOOD", MONO, 30, 6, (0.98, 0.80, 0.76), (1.0, 0.1, 0.2), 884, 28, 104, fade=14, glow_blur=10, glow_gain=0.35)

# ---- scene 1..4 captions (lower third)
Y1, Y2 = 1578, 1664
add("1,400 ORGANISMS. 7 SPECIES.", MONO_B, 46, 3, WARM, CRIM, Y1, 126, 234, fade=9)
add("ONE 7x7 TABLE TELLS EACH WHAT TO FEEL.", MONO, 28, 3, DIM, CRIM, Y2, 132, 234, fade=9)

add("NOBODY DREW THIS.", MONO_B, 46, 3, WARM, CRIM, Y1, 246, 354, fade=9)
add("THE FLOWERS, THE SPIRALS, THE CELLS. THEY EMERGE.", MONO, 28, 3, DIM, CRIM, Y2, 252, 354, fade=9)

add("TWEAK THE TABLE,", MONO_B, 46, 3, WARM, CRIM, Y1, 366, 474, fade=9)
add("AND A DIFFERENT UNIVERSE APPEARS.", MONO, 28, 3, DIM, CRIM, Y2, 372, 474, fade=9)

add("EVERY FRAME IS COMPUTED LIVE", MONO_B, 46, 3, WARM, CRIM, Y1, 486, 594, fade=9)
add("FROM ONE PAGE OF PHYSICS.", MONO, 28, 3, DIM, CRIM, Y2, 492, 594, fade=9)

# ---- drop captions (scene 5, 600-839)
add("THIS IS NOT FOOTAGE.", ANTON, 104, 8, WARM, (1.0, 0.06, 0.12), 548, 608, 692, fade=8, glow_blur=20, glow_gain=0.8)
add("3,000 ORGANISMS / 7 SPECIES / 0 FRAMES STORED", MONO, 30, 4, (0.98, 0.84, 0.80), CRIM, 664, 614, 692, fade=8)

add("ONE BLOOD FILE.", ANTON, 104, 8, WARM, (1.0, 0.06, 0.12), 548, 726, 818, fade=8, glow_blur=20, glow_gain=0.8)
add("SIMULATED AND RENDERED BY BLOOD / BLOOD-LANG.ORG", MONO, 30, 4, (0.98, 0.84, 0.80), CRIM, 664, 732, 818, fade=8)

# ---- end card (on black, frames 886-959)
add("BLOODTIDE", ANTON, 128, 14, WARM, (1.0, 0.08, 0.14), 742, 886, 965, fade=12, glow_blur=22, glow_gain=0.7)
add("SIMULATED AND RENDERED BY ONE BLOOD PROGRAM", MONO, 30, 4, (0.95, 0.86, 0.84), CRIM, 870, 892, 965, fade=12, glow_blur=10, glow_gain=0.3)
add("BLOOD-LANG.ORG", MONO_B, 36, 5, CRIM, (1.0, 0.1, 0.15), 1000, 898, 965, fade=12, glow_blur=14, glow_gain=0.5)
add("GITHUB.COM/DECRUXX9812/BLOODTIDE", MONO, 28, 4, DIM, CRIM, 1072, 904, 965, fade=12, glow_blur=8, glow_gain=0.25)
add("NO FOOTAGE / NO GPU / NO GAME ENGINE", MONO, 24, 5, (0.62, 0.46, 0.48), CRIM, 1160, 910, 965, fade=12, glow_blur=8, glow_gain=0.2)


def load_scene(nm):
    path = os.path.join(OUT, "scenes", nm + ".rgb")
    f = open(path, "rb")
    mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    return mm


MMS = {}
SCENE_INDEX = {}  # global frame -> (nm, local)
for nm, n in SCENES:
    st = START[nm]
    for k in range(n):
        SCENE_INDEX[st + k] = (nm, k)


def scene_frame(f):
    nm, k = SCENE_INDEX[f]
    if nm not in MMS:
        MMS[nm] = load_scene(nm)
    S = SW * SH * 3
    buf = np.frombuffer(MMS[nm], np.uint8, count=S, offset=k * S).reshape(SH, SW, 3)
    im = Image.fromarray(buf, "RGB").resize((W, H), Image.LANCZOS)
    arr = np.asarray(im, np.float32) / 255.0
    return arr


CUTS = [START["s1"], START["s2"], START["s3"], START["s4"], START["s5"], START["s6"]]
DROP = START["s5"]  # 600

# grain
_rng = np.random.default_rng(7)
GRAIN = _rng.normal(0.0, 1.0, (H, W, 1)).astype(np.float32)
GRAIN2 = _rng.normal(0.0, 1.0, (H, W, 1)).astype(np.float32)


def compose(f):
    img = scene_frame(f).copy()
    # global envelope
    g = smooth(0, 12, f) if f < 20 else 1.0
    # fade to black before end card
    g *= 1.0 - smooth(852, 882, f)
    # cut flashes
    for c in CUTS:
        if c <= f < c + 10:
            k = f - c
            gain = 0.10 * math.exp(-k * 0.5) if c != DROP else 0.0
            g *= (1.0 + gain)
    # drop flash
    if DROP <= f < DROP + 16:
        k = f - DROP
        g *= 1.0 + 0.50 * math.exp(-k * 0.24)
    # other beat pulses during drop (bars 10-13: every 0.5 s = 15 frames)
    if DROP <= f < START["s6"]:
        k = (f - DROP) % 15
        g *= 1.0 + 0.07 * math.exp(-k * 0.33)
    img *= g
    # grain (subtle)
    gi = (f * 7919) % 3
    gr = GRAIN if gi == 0 else GRAIN2
    if gi != 2:
        img += gr * (0.010 + 0.010 * np.clip(img.mean(axis=2, keepdims=True), 0, 1))
    # typography
    for L in LAYERS:
        L.apply(img, f)
    np.clip(img, 0.0, 1.0, out=img)
    return (img * 255.0 + 0.5).astype(np.uint8)


def main():
    mode = sys.argv[1]
    if mode == "preview":
        for a in sys.argv[2:]:
            f = int(a)
            arr = compose(f)
            Image.fromarray(arr, "RGB").resize((540, 960), Image.LANCZOS).save(os.path.join(OUT, f"prev_{f:04d}.png"))
            print("wrote", f"out/prev_{f:04d}.png")
    elif mode == "poster":
        f = int(sys.argv[2])
        arr = compose(f)
        Image.fromarray(arr, "RGB").save(sys.argv[3])
        print("wrote", sys.argv[3])
    elif mode == "part":
        a0 = int(sys.argv[2]); cnt = int(sys.argv[3]); outp = sys.argv[4]
        with open(outp, "wb") as fo:
            for f in range(a0, a0 + cnt):
                arr = compose(f)
                fo.write(arr.tobytes())
                if (f - a0) % 40 == 0:
                    print(f"part {a0}: {f - a0}/{cnt}", flush=True)
        print("done", outp)
    elif mode == "full":
        outp = sys.argv[2]
        with open(outp, "wb") as fo:
            for f in range(TOTAL):
                arr = compose(f)
                fo.write(arr.tobytes())
                if f % 60 == 0:
                    print(f"composed {f}/{TOTAL}", flush=True)
        print("done", outp)


if __name__ == "__main__":
    main()
