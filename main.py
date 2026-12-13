#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

Draws a single-frame flat illustration with a tiny pure-stdlib rasterizer
(no PIL in the grading image is assumed) and writes /output/entry.png.

The joke, readable at thumbnail size: a smug orange cat sits perfectly
composed, halo-like ears up, eyes looking away -- while a trail of blue
pawprints leads straight from a tipped-over paint can to its one blue paw.
"""

import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def fill(rgb):
    for i in range(0, len(px), 3):
        px[i:i + 3] = bytes(rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def polygon(points, rgb):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                set_px(x, y, rgb)


def thick_line(x1, y1, x2, y2, width, rgb):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, rgb)


def rect(x1, y1, x2, y2, rgb):
    for y in range(int(y1), int(y2) + 1):
        for x in range(int(x1), int(x2) + 1):
            set_px(x, y, rgb)


def pawprint(cx, cy, scale, angle, rgb):
    """One paw: main pad plus four toes, rotated by angle (radians)."""
    def rot(dx, dy):
        return (cx + (dx * math.cos(angle) - dy * math.sin(angle)) * scale,
                cy + (dx * math.sin(angle) + dy * math.cos(angle)) * scale)
    x, y = rot(0, 8)
    ellipse(x, y, 20 * scale, 16 * scale, rgb)
    for dx, dy in [(-24, -10), (-9, -20), (8, -20), (23, -10)]:
        x, y = rot(dx, dy)
        ellipse(x, y, 8 * scale, 11 * scale, rgb)


# Palette
WALL = (246, 238, 222)
FLOOR = (222, 196, 160)
FLOOR_LINE = (205, 176, 138)
ORANGE = (240, 150, 60)
ORANGE_DARK = (214, 116, 38)
CREAM = (255, 243, 224)
PINK = (244, 164, 164)
INK = (52, 44, 40)
BLUE = (38, 96, 214)
BLUE_DARK = (26, 70, 168)
CAN = (150, 158, 168)
CAN_DARK = (110, 118, 130)

# Room: wall, floor, skirting line, a rug.
fill(WALL)
rect(0, 700, W, H, FLOOR)
rect(0, 694, W, 706, FLOOR_LINE)
ellipse(560, 905, 420, 95, (236, 214, 178))
ellipse(560, 905, 350, 74, (242, 226, 196))

# Tipped paint can on its side, mouth open toward the cat, paint spilling out.
polygon([(105, 812), (300, 792), (315, 898), (120, 918)], CAN)
polygon([(105, 812), (300, 792), (304, 828), (110, 848)], CAN_DARK)
ellipse(308, 845, 26, 56, CAN_DARK)        # open mouth, seen edge-on
ellipse(312, 845, 18, 46, BLUE)
ellipse(385, 905, 130, 27, BLUE)           # spill puddle
ellipse(470, 918, 70, 16, BLUE)
circle(128, 940, 32, CAN)                  # lid, rolled away
circle(128, 940, 24, CAN_DARK)
circle(128, 940, 17, BLUE)
thick_line(318, 880, 360, 902, 16, BLUE)   # dribble from mouth to puddle

# The incriminating trail: blue pawprints from the spill to the cat.
trail = [(455, 905, 1.0, 0.5), (545, 872, 1.0, 0.35), (620, 915, 1.05, 0.55),
         (700, 878, 1.05, 0.3)]
for x, y, s, a in trail:
    pawprint(x, y, s, a, BLUE)

# Cat body, sitting upright and composed on the right.
ellipse(800, 760, 165, 185, ORANGE)        # body
ellipse(800, 800, 105, 135, CREAM)         # belly
# Tail curling around, tip twitching (dark stripes).
thick_line(660, 880, 600, 800, 52, ORANGE)
thick_line(600, 800, 615, 720, 48, ORANGE)
thick_line(615, 720, 645, 665, 42, ORANGE_DARK)
# Front legs: left paw clean, right paw BLUE -- the smoking gun.
thick_line(745, 820, 735, 925, 62, ORANGE)
ellipse(735, 938, 48, 26, CREAM)
thick_line(862, 820, 872, 925, 62, ORANGE)
ellipse(872, 938, 48, 26, BLUE)            # guilty paw
for dx in (-26, 0, 26):                    # toe beans on the blue paw
    ellipse(872 + dx, 928, 11, 9, BLUE_DARK)
# Body stripes.
for i, y in enumerate([660, 710, 760]):
    thick_line(668, y, 716, y + 14, 20, ORANGE_DARK)
    thick_line(932, y, 884, y + 14, 20, ORANGE_DARK)

# Head: round, ears up, far too calm.
polygon([(688, 470), (700, 320), (800, 410)], ORANGE)   # left ear
polygon([(912, 470), (900, 320), (800, 410)], ORANGE)   # right ear
polygon([(706, 440), (712, 362), (772, 412)], PINK)
polygon([(894, 440), (888, 362), (828, 412)], PINK)
circle(800, 500, 150, ORANGE)
ellipse(800, 565, 88, 62, CREAM)           # muzzle
# Forehead stripes.
for dx in (-52, 0, 52):
    thick_line(800 + dx, 368, 800 + dx, 412, 17, ORANGE_DARK)
# Eyes looking away to the upper right: the perfect alibi face.
for cx in (738, 862):
    ellipse(cx, 492, 34, 40, (255, 255, 255))
    circle(cx + 15, 478, 17, INK)          # pupils averted
    circle(cx + 20, 472, 6, (255, 255, 255))
# Raised innocent brows.
thick_line(706, 428, 768, 424, 11, ORANGE_DARK)
thick_line(832, 424, 894, 428, 11, ORANGE_DARK)
# Nose and a tiny, blameless mouth.
polygon([(784, 548), (816, 548), (800, 566)], PINK)
thick_line(800, 566, 800, 580, 7, INK)
thick_line(800, 580, 778, 592, 7, INK)
thick_line(800, 580, 822, 592, 7, INK)
# Whiskers.
for dy, tilt in [(-16, -26), (0, 0), (16, 26)]:
    thick_line(716, 556 + dy, 596, 556 + dy + tilt, 6, (190, 170, 150))
    thick_line(884, 556 + dy, 1004, 556 + dy + tilt, 6, (190, 170, 150))
# One blue smudge on the cheek, for anyone still in doubt.
ellipse(905, 585, 17, 11, BLUE)
circle(920, 573, 7, BLUE)


def write_png(path):
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(kind, data):
        c = struct.pack('>I', len(data)) + kind + data
        return c + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)

    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


if __name__ == '__main__':
    out = os.environ.get('ENTRY_PNG', '/output/entry.png')
    size = write_png(out)
    print(f'wrote {out}: {size} bytes, {W}x{H}')
