#!/usr/bin/env python3
"""Prepare background plate images for the dark sections of the site.

The pictures become background "scenery" behind a dark overlay, so they are
cropped to the target ratio, slightly desaturated/darkened and compressed.
Run once; outputs land in assets/img/bg/.
"""
from PIL import Image, ImageEnhance, ImageFilter
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'assets' / 'img' / 'bg'
OUT.mkdir(parents=True, exist_ok=True)

SRC = {
    'hotel-twin':   r'C:\Users\Administrator\.workbuddy\clipboard-images\clipboard-2026-12-22T06-12-03-371Z-eeefc998.jpg',
    'soap-wall':    r'C:\Users\Administrator\Desktop\src=http___img1.cloud.itouchtv.cn_2019_0124_b23dac34177401b193667a1643649638.jpeg&refer=http___img1.cloud.itouchtv.jpg',
    'hair-dryer':   r'C:\Users\Administrator\Desktop\images (1).jpg',
    'sanitizer':    r'C:\Users\Administrator\Desktop\dispenser-sanitizer2-superwide.webp',
    'oxford-dryers': r'C:\Users\Administrator\Desktop\electric-hand_dryers_oxford.jpg',
    'sensor-faucet': r'C:\Users\Administrator\Desktop\Automatic sensor faucet.jpg',
    'black-lounge': r'C:\Users\Administrator\Desktop\598359ab8754331f4009ca0c.jpg',
}

# name -> (target_width, target_height, crop_focus_x, crop_focus_y)
# focus in 0..1: 0 = top/left edge, 0.5 = centre, 1 = bottom/right edge
PLATES = {
    'hero-home':    ('black-lounge', 1600, 900, 0.5, 0.55),
    'hero-inner':   ('hotel-twin',  1600, 760, 0.5, 0.5),
    'strip-wide':   ('oxford-dryers', 2000, 560, 0.5, 0.5),
    'banner-wide':  ('sanitizer',  1800, 520, 0.5, 0.5),
    'about-facility': ('sensor-faucet', 1600, 900, 0.5, 0.5),
    'section-rhythm': ('soap-wall', 1600, 700, 0.5, 0.5),
}


def crop_to(im, tw, th, fx, fy):
    """Cover-crop to the target ratio, biased to the given focal point."""
    target = tw / th
    w, h = im.size
    if w / h > target:                      # too wide -> trim sides
        new_w = int(h * target)
        x = int((w - new_w) * fx)
        x = max(0, min(w - new_w, x))
        im = im.crop((x, 0, x + new_w, h))
    else:                                   # too tall -> trim top/bottom
        new_h = int(w / target)
        y = int((h - new_h) * fy)
        y = max(0, min(h - new_h, y))
        im = im.crop((0, y, w, y + new_h))
    return im.resize((tw, th), Image.LANCZOS)


def treat(im, darken=0.78, sat=0.82):
    """Mute the picture so white text and dark overlays stay readable."""
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Brightness(im).enhance(darken)
    return im


def main():
    made = []
    for plate, (src_key, tw, th, fx, fy) in PLATES.items():
        src = SRC[src_key]
        if not os.path.exists(src):
            print('SKIP (missing source):', plate, src)
            continue
        im = Image.open(src).convert('RGB')
        im = crop_to(im, tw, th, fx, fy)
        im = treat(im)
        # light blur removes the "AI generated" watermark edges and stock-photo noise
        im = im.filter(ImageFilter.GaussianBlur(radius=1.1))
        path = OUT / (plate + '.jpg')
        im.save(path, 'JPEG', quality=78, optimize=True, progressive=True)
        made.append((plate, path.stat().st_size // 1024))

    for plate, kb in made:
        print(f'{plate:18s} {kb:5d} KB')
    print('total', sum(kb for _, kb in made), 'KB')


if __name__ == '__main__':
    main()
