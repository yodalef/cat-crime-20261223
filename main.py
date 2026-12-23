#!/usr/bin/env python3
"""Wordless cat crime scene: a proud cat, an overturned flowerpot, pawprints."""
import math
import os
from PIL import Image, ImageDraw

S = 2  # supersampling
W = 1024
OUT = os.environ.get("OUTPUT_DIR", "/output")

INK = (58, 44, 40)
WALL = (246, 231, 205)
WALL2 = (238, 214, 178)
FLOOR = (196, 143, 96)
FLOOR2 = (176, 122, 78)
RUG = (150, 74, 74)
RUG2 = (128, 58, 62)
CAT = (240, 156, 74)
CAT_D = (214, 118, 48)
CREAM = (255, 240, 214)
PINK = (244, 150, 150)
POT = (196, 92, 60)
POT_D = (160, 68, 44)
SOIL = (92, 62, 44)
SOIL_D = (70, 46, 32)
LEAF = (86, 150, 84)
LEAF_D = (60, 118, 62)
FLOWER = (226, 92, 110)
CENTER = (250, 200, 80)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def ellipse(d, b, fill, outline=None, width=1):
    d.ellipse(box(*b), fill=fill, outline=outline, width=sc(width))


def poly(d, pts, fill, outline=None, width=1):
    d.polygon([(sc(x), sc(y)) for x, y in pts], fill=fill)
    if outline:
        d.line([(sc(x), sc(y)) for x, y in pts] + [(sc(pts[0][0]), sc(pts[0][1]))],
               fill=outline, width=sc(width), joint="curve")


def line(d, pts, fill, width=4):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(width), joint="curve")


def arc(d, b, start, end, fill, width=5):
    d.arc(box(*b), start, end, fill=fill, width=sc(width))


def leaf(d, cx, cy, length, angle, color):
    pts = []
    for t in range(21):
        u = t / 20
        wdt = math.sin(u * math.pi) * length * 0.28
        x = cx + math.cos(angle) * length * u - math.sin(angle) * wdt
        y = cy + math.sin(angle) * length * u + math.cos(angle) * wdt
        pts.append((x, y))
    for t in range(20, -1, -1):
        u = t / 20
        wdt = math.sin(u * math.pi) * length * 0.28
        x = cx + math.cos(angle) * length * u + math.sin(angle) * wdt
        y = cy + math.sin(angle) * length * u - math.cos(angle) * wdt
        pts.append((x, y))
    poly(d, pts, color, INK, 3)
    line(d, [(cx, cy), (cx + math.cos(angle) * length * 0.92,
                         cy + math.sin(angle) * length * 0.92)], LEAF_D, 3)


def pawprint(d, cx, cy, size, angle, color):
    # main pad + three toes, rotated
    def rot(x, y):
        return (cx + x * math.cos(angle) - y * math.sin(angle),
                cy + x * math.sin(angle) + y * math.cos(angle))
    px, py = rot(0, size * 0.25)
    ellipse(d, (px - size * 0.55, py - size * 0.42, px + size * 0.55, py + size * 0.42), color)
    for dx, dy, r in [(-0.62, -0.45, 0.30), (0, -0.72, 0.33), (0.62, -0.45, 0.30)]:
        tx, ty = rot(dx * size, dy * size)
        ellipse(d, (tx - r * size, ty - r * size * 1.25, tx + r * size, ty + r * size * 1.25), color)


def draw():
    img = Image.new("RGB", (W * S, W * S), WALL)
    d = ImageDraw.Draw(img)

    # wall with soft arch window light
    d.rectangle(box(0, 0, 1024, 700), fill=WALL)
    ellipse(d, (90, 60, 560, 620), WALL2)
    d.rectangle(box(90, 340, 560, 700), fill=WALL2)
    ellipse(d, (140, 110, 510, 570), (250, 238, 214))
    d.rectangle(box(140, 340, 510, 700), fill=(250, 238, 214))
    # floor
    d.rectangle(box(0, 690, 1024, 1024), fill=FLOOR)
    for i, y in enumerate(range(730, 1024, 62)):
        line(d, [(0, y), (1024, y)], FLOOR2, 4)
    for x in range(60, 1024, 210):
        line(d, [(x, 692), (x - 70, 1024)], FLOOR2, 3)
    line(d, [(0, 690), (1024, 690)], INK, 6)
    # rug
    ellipse(d, (70, 720, 970, 1000), RUG, INK, 5)
    ellipse(d, (130, 752, 910, 972), RUG2)
    ellipse(d, (200, 782, 840, 944), RUG)

    # ---- spilled soil trail from pot (left) toward cat ----
    ellipse(d, (120, 800, 470, 930), SOIL)
    ellipse(d, (200, 770, 430, 890), SOIL_D)
    ellipse(d, (90, 845, 360, 945), SOIL_D)
    for (x, y, r) in [(150, 830, 16), (250, 870, 20), (350, 835, 14), (420, 890, 17),
                      (300, 915, 13), (180, 905, 12), (460, 845, 11), (110, 880, 12)]:
        ellipse(d, (x - r, y - r * 0.6, x + r, y + r * 0.6), SOIL_D)
    # pawprints in soil leading right to the cat
    pawprint(d, 300, 905, 30, 0.5, (58, 38, 26))
    pawprint(d, 410, 935, 30, 0.4, (58, 38, 26))
    pawprint(d, 520, 915, 30, 0.35, (58, 38, 26))

    # ---- overturned flowerpot on its side, mouth facing right ----
    # body: trapezoid lying down
    poly(d, [(150, 700), (330, 735), (330, 845), (150, 880)], POT, INK, 6)
    poly(d, [(150, 700), (205, 712), (205, 868), (150, 880)], POT_D)
    # rim at mouth (right end)
    ellipse(d, (300, 718, 372, 862), POT_D, INK, 6)
    ellipse(d, (318, 738, 358, 842), SOIL_D, INK, 4)
    # base end (left)
    ellipse(d, (122, 692, 182, 888), POT_D, INK, 6)
    ellipse(d, (138, 730, 168, 850), POT)
    # cracks
    line(d, [(230, 760), (262, 795), (248, 828)], INK, 4)
    line(d, [(262, 795), (292, 788)], INK, 3)
    # soil spilling from mouth: irregular overlapping mounds, not one blob
    for (x0, y0, x1, y1, c) in [(320, 815, 470, 905, SOIL), (380, 795, 520, 880, SOIL_D),
                                (300, 845, 430, 925, SOIL_D), (430, 840, 545, 915, SOIL)]:
        ellipse(d, (x0, y0, x1, y1), c)
    # plant flopped out of the pot
    line(d, [(345, 790), (470, 760), (560, 790)], LEAF_D, 9)
    leaf(d, 470, 762, 120, -0.5, LEAF)
    leaf(d, 505, 775, 110, 0.25, LEAF_D)
    leaf(d, 430, 772, 95, -1.15, LEAF_D)
    leaf(d, 545, 790, 90, 0.75, LEAF)
    # one flower, face-down in the soil
    fx, fy = 545, 800
    for a in range(0, 360, 60):
        px = fx + 34 * math.cos(math.radians(a))
        py = fy + 20 * math.sin(math.radians(a))
        ellipse(d, (px - 30, py - 20, px + 30, py + 20), FLOWER, INK, 3)
    ellipse(d, (fx - 22, fy - 16, fx + 22, fy + 16), CENTER, INK, 3)
    # scattered leaves
    leaf(d, 250, 940, 70, 0.3, LEAF)
    leaf(d, 640, 945, 64, -0.4, LEAF_D)

    # ---- the cat: sitting tall and proud, chin up, eyes serenely shut ----
    cx = 745
    # tail curled neatly around front, tip with soil on it
    arc(d, (cx - 215, 700, cx + 215, 985), 15, 200, CAT_D, 52)
    arc(d, (cx - 215, 700, cx + 215, 985), 15, 200, CAT, 38)
    for a in range(35, 195, 32):
        x = cx + 215 * math.cos(math.radians(a))
        y = 842 + 142 * math.sin(math.radians(a))
        line(d, [(x - 14, y - 18), (x + 14, y + 18)], CAT_D, 10)
    # body
    ellipse(d, (cx - 165, 470, cx + 165, 930), CAT, INK, 7)
    ellipse(d, (cx - 95, 590, cx + 95, 915), CREAM)
    # body stripes
    for (x0, y0, x1, y1) in [(cx - 160, 600, cx - 105, 620), (cx - 162, 670, cx - 108, 688),
                             (cx + 160, 600, cx + 105, 620), (cx + 162, 670, cx + 108, 688)]:
        line(d, [(x0, y0), (x1, y1)], CAT_D, 13)
    # front legs straight down, paws together (one paw muddy)
    for dx in (-58, 58):
        d.rounded_rectangle(box(cx + dx - 34, 700, cx + dx + 34, 925), radius=sc(32),
                            fill=CAT, outline=INK, width=sc(6))
        ellipse(d, (cx + dx - 44, 885, cx + dx + 44, 940), CREAM, INK, 6)
        line(d, [(cx + dx - 15, 905), (cx + dx - 15, 930)], INK, 4)
        line(d, [(cx + dx + 15, 905), (cx + dx + 15, 930)], INK, 4)
    # muddy left paw (viewer's left) — the smoking gun
    ellipse(d, (cx - 102, 892, cx - 18, 940), SOIL)
    ellipse(d, (cx - 88, 884, cx - 40, 916), SOIL_D)
    # head held high
    hy = 360
    # ears
    poly(d, [(cx - 150, hy - 60), (cx - 175, hy - 215), (cx - 45, hy - 140)], CAT, INK, 7)
    poly(d, [(cx + 150, hy - 60), (cx + 175, hy - 215), (cx + 45, hy - 140)], CAT, INK, 7)
    poly(d, [(cx - 138, hy - 88), (cx - 152, hy - 180), (cx - 72, hy - 128)], PINK)
    poly(d, [(cx + 138, hy - 88), (cx + 152, hy - 180), (cx + 72, hy - 128)], PINK)
    ellipse(d, (cx - 175, hy - 165, cx + 175, hy + 165), CAT, INK, 7)
    # forehead stripes
    for dx in (-62, 0, 62):
        line(d, [(cx + dx, hy - 158), (cx + dx, hy - 108)], CAT_D, 13)
    # muzzle
    ellipse(d, (cx - 92, hy + 38, cx + 92, hy + 152), CREAM)
    # eyes: closed, serene, utterly unbothered (proud arcs)
    arc(d, (cx - 128, hy - 62, cx - 38, hy + 8), 200, 340, INK, 10)
    arc(d, (cx + 38, hy - 62, cx + 128, hy + 8), 200, 340, INK, 10)
    # nose + smug little mouth
    poly(d, [(cx - 17, hy + 52), (cx + 17, hy + 52), (cx, hy + 74)], PINK, INK, 4)
    arc(d, (cx - 44, hy + 62, cx, hy + 104), 15, 150, INK, 7)
    arc(d, (cx, hy + 62, cx + 44, hy + 104), 30, 165, INK, 7)
    # whiskers, perfectly tidy
    for sgn in (-1, 1):
        for dy, tilt in [(-6, -14), (16, 0), (38, 14)]:
            line(d, [(cx + sgn * 78, hy + 62 + dy),
                     (cx + sgn * 225, hy + 62 + dy + tilt)], INK, 5)
    # blush of innocence
    ellipse(d, (cx - 168, hy + 30, cx - 104, hy + 72), (248, 183, 160))
    ellipse(d, (cx + 104, hy + 30, cx + 168, hy + 72), (248, 183, 160))
    # a single leaf stuck on the cat's head, unnoticed
    leaf(d, cx + 88, hy - 150, 78, -0.9, LEAF)

    return img.resize((W, W), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    img = draw()
    path = os.path.join(OUT, "entry.png")
    img.save(path, optimize=True)
    print(f"wrote {path}: {img.size[0]}x{img.size[1]}, {os.path.getsize(path)} bytes")


if __name__ == "__main__":
    main()
