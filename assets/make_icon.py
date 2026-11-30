"""Generate the SocialClip Sogix app icon (flat, minimal, no gradients).

Run:  python assets/make_icon.py

Produces assets/icon_512.png, a multi-size assets/icon.ico, and the browser
extension icons under extension/icons/.
Deterministic and dependency-light (Pillow only); re-run to regenerate.
"""

import os

from PIL import Image, ImageDraw

# Flat palette: one background, one accent, one foreground. No gradients.
BACKGROUND = (24, 32, 40, 255)      # deep slate
ACCENT = (45, 212, 191, 255)        # teal (kept close to the previous brand)
FOREGROUND = (236, 244, 246, 255)   # near-white

CANVAS = 512


def _rounded_square(size, radius, fill):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=fill)
    return img


def _mark(draw, size):
    """Video frame, play glyph and download badge, legible at 16 px."""
    s = size / CANVAS

    def p(value):
        return round(value * s)

    draw.rounded_rectangle(
        (p(102), p(104), p(410), p(378)),
        radius=p(50), outline=FOREGROUND, width=max(1, p(31)),
    )
    draw.polygon(
        [(p(206), p(170)), (p(206), p(310)), (p(314), p(240))],
        fill=ACCENT,
    )
    draw.ellipse((p(300), p(294), p(440), p(434)), fill=ACCENT)
    draw.line(
        [(p(370), p(318)), (p(370), p(389))],
        fill=BACKGROUND, width=max(1, p(18)),
    )
    draw.polygon(
        [(p(340), p(367)), (p(400), p(367)), (p(370), p(404))],
        fill=BACKGROUND,
    )


def build_icon(size=CANVAS):
    radius = int(size * 0.22)
    icon = _rounded_square(size, radius, BACKGROUND)
    draw = ImageDraw.Draw(icon)
    _mark(draw, size)
    return icon


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    png_path = os.path.join(here, "icon_512.png")
    ico_path = os.path.join(here, "icon.ico")

    master = build_icon(CANVAS)
    master.save(png_path)
    print("wrote", png_path)

    # Windows wants real sizes, not one downscaled bitmap.
    sizes = [16, 24, 32, 48, 64, 128, 256]
    master.save(ico_path, format="ICO", sizes=[(s, s) for s in sizes])
    print("wrote", ico_path, "sizes", sizes)

    # Browsers want PNG, and want the sizes the toolbar actually uses.
    ext_icons = os.path.join(os.path.dirname(here), "extension", "icons")
    os.makedirs(ext_icons, exist_ok=True)
    for size in (16, 32, 48, 128):
        path = os.path.join(ext_icons, "%d.png" % size)
        master.resize((size, size), Image.LANCZOS).save(path)
        print("wrote", path)


if __name__ == "__main__":
    main()
