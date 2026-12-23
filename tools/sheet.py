#!/usr/bin/env python3
"""Compose audition strips (out/aud/s<seed>.rgb: 4 frames of WxH) into PNG sheets."""
import sys, glob, os, re
from PIL import Image, ImageDraw

W, H, NF = 162, 288, 4
aud = os.path.join(os.path.dirname(__file__), "..", "out", "aud")

def frames(seed):
    d = open(os.path.join(aud, f"s{seed}.rgb"), "rb").read()
    return [Image.frombytes("RGB", (W, H), d[k*W*H*3:(k+1)*W*H*3]) for k in range(NF)]

def latest_sheet(seeds, out, cols=8):
    rows = (len(seeds) + cols - 1) // cols
    sh = Image.new("RGB", (cols*(W+6)+6, rows*(H+26)+6), (18, 18, 22))
    dr = ImageDraw.Draw(sh)
    for i, sd in enumerate(seeds):
        try:
            im = frames(sd)[-1]
        except Exception:
            continue
        x = 6 + (i % cols)*(W+6)
        y = 6 + (i // cols)*(H+26)
        sh.paste(im, (x, y+18))
        dr.text((x+2, y+3), f"seed {sd}", fill=(240, 230, 230))
    sh.save(out)
    print(out, sh.size)

def strip(seeds, out):
    sh = Image.new("RGB", (NF*(W+4)+4, len(seeds)*(H+24)+4), (18, 18, 22))
    dr = ImageDraw.Draw(sh)
    for r, sd in enumerate(seeds):
        try:
            fs = frames(sd)
        except Exception:
            continue
        y = 4 + r*(H+24)
        dr.text((4, y+3), f"seed {sd}", fill=(240, 230, 230))
        for c, im in enumerate(fs):
            sh.paste(im, (4 + c*(W+4), y+18))
    sh.save(out)
    print(out, sh.size)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "latest":
        seeds = [int(x) for x in sys.argv[3:]]
        latest_sheet(seeds, sys.argv[2])
    else:
        seeds = [int(x) for x in sys.argv[3:]]
        strip(seeds, sys.argv[2])
