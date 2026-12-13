"""Draw one flat picture: a haloed cat, a tipped pot, and its pawprints.

Pure stdlib: shapes are rasterised into a bytearray and encoded as a PNG
with zlib. Writes /output/entry.png (1024x1024, deterministic).
"""

import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = (y * W + max(0, x0)) * 3
        px[row:row + (min(W, x1) - max(0, x0)) * 3] = bytes(c) * (min(W, x1) - max(0, x0))


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(cy - R, cy + R + 1):
        for x in range(cx - R, cx + R + 1):
            dx, dy = x - cx, y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                put(x, y, c)


def ring(cx, cy, rx, ry, thick, c):
    R = int(max(rx, ry)) + thick + 2
    for y in range(cy - R, cy + R + 1):
        for x in range(cx - R, cx + R + 1):
            d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
            if abs(d - 1.0) * min(rx, ry) <= thick:
                put(x, y, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            rect(int(a), y, int(b) + 1, y + 1, c)


def line(x0, y0, x1, y1, thick, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        ellipse(int(x0 + (x1 - x0) * s / steps), int(y0 + (y1 - y0) * s / steps),
                thick, thick, c)


def arc(cx, cy, r, a0, a1, thick, c):
    for s in range(61):
        a = a0 + (a1 - a0) * s / 60
        ellipse(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), thick, thick, c)


def paw(cx, cy, s, c, rot=0.0):
    ellipse(cx, cy, int(26 * s), int(20 * s), c, rot)
    for dx, dy in ((-30, -22), (-10, -32), (12, -32), (32, -20)):
        ca, sa = math.cos(rot), math.sin(rot)
        ellipse(int(cx + (dx * ca - dy * sa) * s), int(cy + (dx * sa + dy * ca) * s),
                int(11 * s), int(14 * s), c, rot)


CREAM = (252, 240, 214)
WALL = (250, 226, 190)
FLOOR = (196, 138, 92)
RUG = (94, 150, 160)
RUG2 = (70, 122, 134)
ORANGE = (244, 150, 62)
DARK = (196, 102, 34)
CREAMCAT = (255, 236, 205)
INK = (52, 38, 32)
PINK = (240, 130, 140)
GOLD = (250, 196, 60)
TERRA = (190, 84, 52)
TERRA2 = (160, 64, 40)
SOIL = (92, 60, 38)
GREEN = (74, 160, 92)
RED = (226, 72, 84)

# Room: wall, floor, rug, a calm window of light behind the cat.
rect(0, 0, W, 700, WALL)
rect(0, 700, W, H, FLOOR)
for x in range(0, W, 128):
    line(x, 700, x - 60, H, 3, (172, 116, 74))
ellipse(512, 872, 470, 128, RUG)
ellipse(512, 872, 410, 102, RUG2)
ellipse(512, 872, 350, 80, RUG)
ellipse(668, 400, 300, 330, (255, 244, 205))

# The crime, left: a flower pot knocked on its side, soil spilled out.
ellipse(238, 838, 190, 42, SOIL)
ellipse(150, 822, 90, 30, (112, 76, 46))
for x, y, r in ((120, 846, 14), (210, 858, 18), (300, 844, 13), (360, 862, 15), (84, 828, 10)):
    ellipse(x, y, r, r // 2 + 3, SOIL)
poly([(150, 700), (330, 648), (392, 770), (226, 838)], TERRA)          # pot body, tipped
poly([(330, 648), (392, 770), (430, 748), (372, 622)], TERRA2)        # pot rim
ellipse(401, 685, 30, 68, (120, 46, 28), 0.48)                        # dark opening
line(196, 724, 268, 820, 7, TERRA2)
line(248, 688, 322, 792, 7, TERRA2)
line(150, 800, 66, 872, 9, GREEN)                                      # fallen stem
line(120, 838, 58, 812, 7, GREEN)
ellipse(58, 878, 34, 20, GREEN, -0.6)                                  # leaf
for a in range(6):                                                     # squashed flower
    ellipse(int(52 + 34 * math.cos(a * 1.047)), int(902 + 22 * math.sin(a * 1.047)), 26, 17, RED, a)
ellipse(52, 902, 20, 15, GOLD)

# The giveaway: muddy pawprints walk straight from the pot to the cat.
paw(420, 896, 0.9, SOIL, 0.5)
paw(492, 846, 0.9, SOIL, 0.5)
paw(548, 902, 0.95, SOIL, 0.4)
paw(606, 850, 0.95, SOIL, 0.4)

# The suspect, right: sitting bolt upright, halo on, eyes shut in prayer.
line(884, 806, 962, 700, 34, ORANGE)                                   # tail
line(962, 700, 936, 592, 30, ORANGE)
line(936, 592, 884, 548, 26, DARK)
ellipse(688, 690, 196, 226, ORANGE)                                    # body
ellipse(688, 742, 118, 158, CREAMCAT)                                  # belly
ellipse(560, 884, 96, 44, ORANGE)                                      # haunches
ellipse(820, 884, 96, 44, ORANGE)
ellipse(612, 916, 66, 30, CREAMCAT)                                    # feet
ellipse(768, 916, 66, 30, CREAMCAT)
for x in (592, 612, 632, 748, 768, 788):
    line(x, 902, x, 928, 4, INK)                                       # toe beans lines
line(612, 640, 612, 856, 30, ORANGE)                                   # front legs, together
line(764, 640, 764, 856, 30, ORANGE)
ellipse(612, 872, 40, 30, CREAMCAT)
ellipse(764, 872, 40, 30, CREAMCAT)
paw(764, 868, 0.62, SOIL, 0.2)                                         # one muddy paw!
for y, x0, x1 in ((560, 540, 610), (620, 522, 600), (560, 766, 836), (620, 776, 854)):
    line(x0, y, x1, y + 18, 13, DARK)                                  # stripes
poly([(548, 330), (566, 168), (672, 262)], ORANGE)                     # ears
poly([(828, 330), (810, 168), (704, 262)], ORANGE)
poly([(572, 300), (582, 214), (638, 268)], PINK)
poly([(804, 300), (794, 214), (738, 268)], PINK)
ellipse(688, 398, 196, 176, ORANGE)                                    # head
ellipse(688, 470, 118, 82, CREAMCAT)                                   # muzzle
for x in (640, 688, 736):
    line(x, 238, x, 292, 13, DARK)                                     # forehead stripes
arc(606, 396, 42, 0.25, 2.9, 9, INK)                                   # closed, saintly eyes
arc(770, 396, 42, 0.25, 2.9, 9, INK)
line(566, 330, 626, 318, 10, DARK)                                     # raised innocent brows
line(810, 330, 750, 318, 10, DARK)
poly([(668, 452), (708, 452), (688, 478)], PINK)                       # nose
arc(662, 478, 27, 0.2, 2.6, 7, INK)                                    # tiny smug mouth
arc(714, 478, 27, 0.55, 2.95, 7, INK)
ellipse(548, 462, 40, 24, (250, 178, 160))                              # blush
ellipse(828, 462, 40, 24, (250, 178, 160))
for dy in (-26, 0, 26):                                                # whiskers
    line(586, 466 + dy, 448, 446 + dy * 2, 5, INK)
    line(790, 466 + dy, 928, 446 + dy * 2, 5, INK)
ring(688, 168, 128, 34, 9, GOLD)                                       # the halo
ring(688, 168, 128, 34, 3, (255, 226, 130))
for x, y in ((452, 210), (924, 250), (884, 120), (500, 96)):           # sparkles of innocence
    line(x - 22, y, x + 22, y, 7, GOLD)
    line(x, y - 22, x, y + 22, 7, GOLD)


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(
        ">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
assert png[:8] == b"\x89PNG\r\n\x1a\n" and len(png) <= 1048576, len(png)
os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
print(len(png))
