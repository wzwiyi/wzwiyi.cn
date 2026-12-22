#!/usr/bin/env python3
"""Create logo variants for light and dark backgrounds.

The source logo is a blue round "W" mark plus a blue "wzwiyi" wordmark on a
transparent background. On the dark navigation bar the original blue is too
low-contrast, so a brighter tint of the same hue is produced for dark use.
"""
from PIL import Image
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'assets' / 'img' / 'site' / 'logo.webp'
OUT = ROOT / 'assets' / 'img' / 'site'

# Light backgrounds: keep the original colour untouched.
# Dark backgrounds: lift the blue to a brighter, higher-contrast tint.
DARK_TARGET = (86, 150, 232)


def tint(im, target):
    """Brighten only the blue pixels; keep the white strokes of the mark."""
    out = im.convert('RGBA')
    px = out.load()
    w, h = out.size
    tr, tg, tb = target
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            mx, mn = max(r, g, b), min(r, g, b)
            # blue-ish: blue clearly dominant and not near-white
            if b > r + 25 and b > g + 15 and mx < 235:
                px[x, y] = (tr, tg, tb, a)
            else:
                # white strokes stay white
                px[x, y] = (255, 255, 255, a)
    return out


def main():
    im = Image.open(SRC).convert('RGBA')
    im.save(OUT / 'logo-light.png', 'PNG', optimize=True)

    dark = tint(im, DARK_TARGET)
    # downscale to the display size to keep the file small
    dark.thumbnail((500, 130), Image.LANCZOS)
    dark.save(OUT / 'logo-dark.png', 'PNG', optimize=True)

    print('logo-light.png', (OUT / 'logo-light.png').stat().st_size // 1024, 'KB')
    print('logo-dark.png ', (OUT / 'logo-dark.png').stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
