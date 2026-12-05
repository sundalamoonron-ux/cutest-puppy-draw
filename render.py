#!/usr/bin/env python3
"""Render the Draw the Cutest Puppy entry: 'Biscuit in the Meadow'.

An original storybook illustration drawn from code with Pillow: a
golden-cream puppy sitting in a sunny meadow, head tilted, big
sparkling eyes on the viewer, tongue out, a red bandana round its
neck, and a tiny orange butterfly that has just landed on its nose.
Deterministic: same bytes on every run. Output: entry.png,
1024x1024, PNG, under 1 MiB.

Run: python3 render.py  (writes entry.png next to this file)
"""

import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette: sunny meadow storybook -------------------------------------
SKY_TOP = (205, 232, 248)
SKY_BOT = (255, 244, 220)
MEADOW_TOP = (168, 208, 128)
MEADOW_BOT = (126, 178, 96)
GRASS_DARK = (96, 148, 74)
GOLD = (238, 178, 92)
GOLD_DARK = (206, 138, 54)
GOLD_LIGHT = (248, 203, 132)
CREAM = (253, 238, 206)
BELLY = (255, 244, 220)
EAR = (196, 128, 52)
EAR_DARK = (168, 104, 38)
PINK_EAR = (240, 168, 150)
NOSE = (74, 48, 32)
TONGUE = (240, 128, 128)
TONGUE_DARK = (214, 96, 96)
IRIS = (94, 58, 28)
PUPIL = (28, 16, 8)
OUTLINE = (120, 76, 34)
BANDANA = (214, 68, 52)
BANDANA_DARK = (178, 48, 38)
BUTTERFLY = (240, 140, 40)
BUTTERFLY_DARK = (200, 100, 20)
CAPTION = (96, 66, 30)
SHADOW = (90, 70, 30, 90)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(size, top, bottom):
    """Deterministic vertical gradient as an RGB image."""
    w, h = size
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        px[0, y] = lerp(top, bottom, y / max(h - 1, 1))
    return img.resize((w, h))


def bezier(p0, p1, p2, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def draw_background():
    img = vertical_gradient((W, H), SKY_TOP, SKY_BOT).convert("RGBA")
    # sun glow, top right
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([700, -120, 1120, 300], fill=(255, 244, 190, 110))
    glow = glow.filter(ImageFilter.GaussianBlur(80))
    img.alpha_composite(glow)
    # soft clouds
    clouds = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clouds)
    for (cx, cy, s) in [(180, 150, 90), (260, 130, 70), (120, 170, 60),
                        (820, 230, 80), (890, 210, 60), (750, 250, 55)]:
        cd.ellipse([cx - s, cy - s * 0.45, cx + s, cy + s * 0.45],
                   fill=(255, 255, 255, 205))
    clouds = clouds.filter(ImageFilter.GaussianBlur(12))
    img.alpha_composite(clouds)
    # meadow band with a soft faded top edge (no hard line)
    meadow = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
    md = ImageDraw.Draw(meadow)
    for y in range(280):
        a = min(255, int(255 * y / 60))  # fade in over the top 60 px
        md.line([(0, y), (W, y)], fill=lerp(MEADOW_TOP, MEADOW_BOT,
                                            y / 279) + (a,))
    img.alpha_composite(meadow, (0, H - 280))
    # grass tufts along the meadow
    grass = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd2 = ImageDraw.Draw(grass)
    for (gx, gy, gh) in [(90, 830, 34), (150, 900, 40), (880, 850, 36),
                         (940, 920, 42), (60, 970, 38), (970, 980, 36),
                         (330, 950, 30), (700, 960, 32)]:
        for k in (-14, 0, 14):
            pts = bezier((gx + k, gy), (gx + k * 1.6, gy - gh * 0.6),
                         (gx + k * 2.2, gy - gh))
            gd2.line(pts, fill=GRASS_DARK, width=4, joint="curve")
    img.alpha_composite(grass)
    # daisies scattered on the meadow
    daisy = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(daisy)
    for (dx, dy, r) in [(140, 880, 16), (880, 900, 18), (240, 960, 14),
                        (790, 970, 15), (70, 800, 12), (950, 810, 13)]:
        for k in range(6):
            ang = k * 60
            import math
            px = dx + r * 0.95 * math.cos(math.radians(ang))
            py = dy + r * 0.95 * math.sin(math.radians(ang))
            dd.ellipse([px - r * 0.55, py - r * 0.55,
                        px + r * 0.55, py + r * 0.55],
                       fill=(255, 255, 255, 235))
        dd.ellipse([dx - r * 0.45, dy - r * 0.45,
                    dx + r * 0.45, dy + r * 0.45], fill=(250, 200, 60, 255))
    img.alpha_composite(daisy)
    return img


def draw_tail(d):
    # tail wags out to the left, curling up; one faint wag arc well
    # clear of the tail so it never reads as stripes on the fur
    pts = bezier((360, 800), (240, 780), (200, 690))
    d.line(pts, fill=GOLD_DARK, width=54, joint="curve")
    pts2 = bezier((362, 792), (248, 772), (210, 686))
    d.line(pts2, fill=GOLD, width=40, joint="curve")
    d.ellipse([182, 656, 238, 712], fill=CREAM)
    d.arc([118, 648, 190, 760], 300, 60, fill=(255, 255, 255, 120), width=4)


def draw_body(d):
    # sitting body, big and round
    d.ellipse([306, 540, 718, 880], fill=GOLD)
    # cream chest / belly
    d.ellipse([396, 620, 628, 868], fill=BELLY)
    # back paws peeking out at the sides
    d.ellipse([296, 800, 396, 872], fill=CREAM)
    d.ellipse([628, 800, 728, 872], fill=CREAM)


def draw_bandana(d):
    # red bandana round the neck, knot on the puppy's right
    d.polygon([(392, 560), (632, 560), (512, 668)], fill=BANDANA)
    d.polygon([(392, 560), (632, 560), (512, 668)], outline=BANDANA_DARK,
              width=4)
    # white polka dots
    for (dx, dy, r) in [(452, 592, 9), (512, 612, 10), (572, 592, 9),
                        (482, 636, 8), (542, 636, 8)]:
        d.ellipse([dx - r, dy - r, dx + r, dy + r],
                  fill=(255, 255, 255, 230))
    # knot
    d.ellipse([618, 548, 664, 592], fill=BANDANA_DARK)
    d.polygon([(656, 560), (700, 540), (692, 586)], fill=BANDANA)
    d.polygon([(656, 576), (700, 596), (688, 548)], fill=BANDANA)


def draw_paws(d):
    # front paws forward, cream, with tiny toes
    for px in (442, 582):
        d.ellipse([px - 58, 806, px + 58, 884], fill=CREAM)
        d.ellipse([px - 58, 806, px + 58, 884], outline=GOLD_DARK, width=3)
        d.arc([px - 26, 844, px - 4, 878], 90, 270, fill=GOLD_DARK, width=3)
        d.arc([px + 4, 844, px + 26, 878], 90, 270, fill=GOLD_DARK, width=3)


def draw_head():
    """Head on its own layer so it can be tilted a few degrees."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy, r = 512, 400, 188
    # floppy ears: long, drooping, darker gold, drawn BEHIND the head
    # and hanging clearly OUTSIDE the head circle on both sides
    d.polygon([(368, 288), (296, 380), (288, 520), (352, 566),
               (404, 470), (412, 360)], fill=EAR_DARK)
    d.polygon([(656, 288), (728, 380), (736, 520), (672, 566),
               (620, 470), (612, 360)], fill=EAR_DARK)
    d.polygon([(364, 310), (316, 392), (310, 508), (356, 540),
               (392, 460), (398, 372)], fill=EAR)
    d.polygon([(660, 310), (708, 392), (714, 508), (668, 540),
               (632, 460), (626, 372)], fill=EAR)
    # head
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
    # forehead tuft
    for (x0, y0, x1, y1, s, e) in [
            (478, 196, 546, 268, 200, 340),
            (452, 210, 512, 280, 200, 330),
            (512, 210, 572, 280, 210, 340)]:
        d.arc([x0, y0, x1, y1], s, e, fill=GOLD_DARK, width=9)
    # muzzle
    d.ellipse([416, 448, 608, 566], fill=CREAM)
    # eyes: very big, dark, sparkling, looking at the viewer
    for ex in (432, 592):
        d.ellipse([ex - 46, 330, ex + 46, 422], fill=(255, 255, 255))
        d.ellipse([ex - 41, 335, ex + 41, 417], fill=IRIS)
        d.ellipse([ex - 41, 335, ex + 41, 417], outline=(60, 36, 16), width=4)
        d.ellipse([ex - 15, 344, ex + 15, 408], fill=PUPIL)
        d.ellipse([ex - 24, 344, ex - 4, 366], fill=(255, 255, 255))
        d.ellipse([ex + 14, 394, ex + 24, 404], fill=(255, 255, 255))
        # upper lid line
        d.arc([ex - 48, 324, ex + 48, 414], 200, 340, fill=OUTLINE, width=5)
    # nose: soft rounded triangle
    d.polygon([(486, 462), (538, 462), (512, 490)], fill=NOSE)
    d.ellipse([484, 456, 540, 476], fill=NOSE)
    d.ellipse([494, 458, 512, 470], fill=(255, 255, 255, 90))
    # happy open mouth + tongue hanging out
    d.pieslice([470, 486, 554, 560], 0, 180, fill=(122, 52, 40))
    d.rounded_rectangle([496, 516, 528, 566], radius=14, fill=TONGUE)
    d.line([(512, 522), (512, 560)], fill=TONGUE_DARK, width=3)
    # blush
    d.ellipse([356, 470, 406, 500], fill=(240, 150, 120, 90))
    d.ellipse([618, 470, 668, 500], fill=(240, 150, 120, 90))
    # whiskers: short and subtle, close to the muzzle (a puppy, not a cat)
    for side in (-1, 1):
        bx = cx + side * 104
        for k, (dy, bend) in enumerate([(-4, -10), (10, 6)]):
            y0 = 498 + dy
            pts = bezier((bx, y0), (bx + side * 22, y0 + bend),
                         (bx + side * 44, y0 + bend * 2))
            d.line(pts, fill=(110, 70, 32), width=2, joint="curve")
    # butterfly hovering beside the right ear tip, small and clearly a
    # butterfly (angled wings, dark body, antennae)
    bx, by = 716, 316
    d.polygon([(bx, by), (bx - 30, by - 22), (bx - 26, by + 10)],
              fill=BUTTERFLY)
    d.polygon([(bx, by), (bx + 30, by - 22), (bx + 26, by + 10)],
              fill=BUTTERFLY)
    d.polygon([(bx, by), (bx - 30, by - 22), (bx - 26, by + 10)],
              outline=BUTTERFLY_DARK, width=2)
    d.polygon([(bx, by), (bx + 30, by - 22), (bx + 26, by + 10)],
              outline=BUTTERFLY_DARK, width=2)
    d.ellipse([bx - 20, by - 16, bx - 12, by - 8],
              fill=(255, 255, 255, 200))
    d.ellipse([bx + 12, by - 16, bx + 20, by - 8],
              fill=(255, 255, 255, 200))
    d.line([(bx, by - 4), (bx, by + 12)], fill=BUTTERFLY_DARK, width=4)
    d.arc([bx - 10, by - 26, bx, by - 12], 180, 300, fill=BUTTERFLY_DARK,
          width=2)
    d.arc([bx, by - 26, bx + 10, by - 12], 240, 360, fill=BUTTERFLY_DARK,
          width=2)
    return layer.rotate(-3, center=(cx, cy), resample=Image.BICUBIC)


def draw_caption(img):
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", 30)
    except OSError:
        font = ImageFont.load_default()
    d.text((512, 968), "Biscuit, 9 weeks old — still learning how to sit still.",
           font=font, fill=CAPTION, anchor="mm")


def render():
    img = draw_background()
    # soft shadow under the puppy
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse([300, 846, 724, 912], fill=SHADOW)
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(shadow)

    pup = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pup)
    draw_tail(pd)
    draw_body(pd)
    draw_bandana(pd)
    draw_paws(pd)
    img.alpha_composite(pup)
    img.alpha_composite(draw_head())

    # gentle vignette to keep the eye on the puppy (kept very light)
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-260, -260, 340, 340], fill=(90, 60, 10, 14))
    vd.ellipse([684, -260, 1284, 340], fill=(90, 60, 10, 14))
    vd.ellipse([-260, 684, 340, 1284], fill=(90, 60, 10, 14))
    vd.ellipse([684, 684, 1284, 1284], fill=(90, 60, 10, 14))
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    img.alpha_composite(vig)

    draw_caption(img)
    out = img.convert("RGB")
    out.save(OUT, format="PNG")
    return OUT


if __name__ == "__main__":
    path = render()
    size = os.path.getsize(path)
    print(f"wrote {path} ({size} bytes, {W}x{H})")
    assert size <= 1_048_576, "over the 1 MiB gate"
