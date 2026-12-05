#!/usr/bin/env python3
"""Builds the 1200x630 social share card served as /og-cover.jpg.

Usage: python3 scripts/make_og_image.py _site/og-cover.jpg
Requires Pillow (pip install pillow). Fonts: Inter is downloaded, with
system DejaVu/Liberation as a fallback if the network is unavailable.
"""
import os
import sys
import tempfile
import urllib.request

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1200, 630
BG = (11, 13, 18)
TEXT = (238, 241, 248)
MUTED = (140, 148, 170)
ACCENT = (124, 92, 255)
ACCENT2 = (56, 225, 176)
GOLD = (255, 198, 89)

INTER_BOLD = ("https://fonts.gstatic.com/s/inter/v20/"
              "UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuLyfAZ9hjQ.ttf")
INTER_REG = ("https://fonts.gstatic.com/s/inter/v20/"
             "UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuFuYAZ9hjQ.ttf")


def _fetch(url, path):
    try:
        urllib.request.urlretrieve(url, path)
        return path
    except Exception:
        return None


def find_fonts():
    """Prefer the Inter files we designed against, then any system sans."""
    tmp = tempfile.mkdtemp()
    bold = _fetch(INTER_BOLD, os.path.join(tmp, "bold.ttf"))
    regular = _fetch(INTER_REG, os.path.join(tmp, "reg.ttf"))
    if bold and regular:
        return bold, regular

    pairs = (
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    )
    for b, r in pairs:
        if os.path.exists(b) and os.path.exists(r):
            return b, r
    return bold, regular


BOLD, REG = find_fonts()


def font(path, size):
    try:
        return ImageFont.truetype(path or "", size)
    except Exception:
        try:
            return ImageFont.load_default(size=size)
        except Exception:
            return ImageFont.load_default()


def fit(draw, text, path, size, max_width):
    """Shrink the type size until the text fits inside max_width."""
    while size > 12:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_width:
            return f
        size -= 2
    return font(path, 12)


def build(out_path):
    base = Image.new("RGB", (W, H), BG)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse([-260, -320, 560, 340], fill=ACCENT + (95,))
    g.ellipse([760, -380, 1420, 260], fill=ACCENT2 + (55,))
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    base = Image.alpha_composite(base.convert("RGBA"), glow).convert("RGB")

    d = ImageDraw.Draw(base)

    # logo tile
    tx, ty, ts = 80, 92, 86
    tile = Image.new("RGB", (ts, ts), ACCENT)
    td = ImageDraw.Draw(tile)
    for i in range(ts):
        t = i / (ts - 1)
        r = int(124 + (56 - 124) * t * 0.85)
        gg = int(92 + (225 - 92) * t * 0.6)
        b = int(255 + (176 - 255) * t * 0.5)
        td.line([(i, 0), (i, ts)], fill=(r, gg, b))
    mask = Image.new("L", (ts, ts), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, ts - 1, ts - 1], radius=22, fill=255)
    base.paste(tile, (tx, ty), mask)
    d.text((tx + ts / 2, ty + ts / 2 - 4), "R", font=font(BOLD, 46),
           fill=(255, 255, 255), anchor="mm")

    # wordmark
    d.text((tx + ts + 26, ty + 6), "RateKeep", font=font(BOLD, 54), fill=TEXT)
    d.text((tx + ts + 28, ty + 62), "Game ratings, kept simple",
           font=font(REG, 22), fill=MUTED)

    # headline
    d.text((80, 248), "The games that earned", font=fit(d, "The games that earned", BOLD, 62, 1040), fill=TEXT)
    d.text((80, 320), "their scores.", font=font(BOLD, 62), fill=ACCENT2)

    # subtitle
    sub = "60 titles · Metacritic critic and player scores · official cover art"
    d.text((80, 412), sub, font=fit(d, sub, REG, 25, 1040), fill=MUTED)

    # score chips
    for i, (score, col) in enumerate([(97, ACCENT2), (96, ACCENT2), (95, ACCENT2),
                                      (93, GOLD), (90, ACCENT2)]):
        x, cy, cw, ch, gap = 80 + i * 150, 470, 132, 78, 18
        d.rounded_rectangle([x, cy, x + cw, cy + ch], radius=16,
                            fill=(21, 25, 37), outline=(36, 42, 58), width=2)
        d.text((x + cw / 2, cy + ch / 2 - 2), str(score), font=font(BOLD, 34),
               fill=col, anchor="mm")

    # footer url
    d.text((80, 572), "nakulhr92-collab.github.io/ratekeep",
           font=fit(d, "nakulhr92-collab.github.io/ratekeep", REG, 21, 1040),
           fill=(111, 119, 137))

    d_out = os.path.dirname(os.path.abspath(out_path))
    if d_out:
        os.makedirs(d_out, exist_ok=True)
    base.save(out_path, "JPEG", quality=70, optimize=True)
    print("wrote", out_path, os.path.getsize(out_path), "bytes")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "og-cover.jpg")
