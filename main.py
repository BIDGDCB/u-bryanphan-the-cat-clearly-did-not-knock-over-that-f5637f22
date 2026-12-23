"""The Cat Clearly Did Not Knock Over That Mug.

A calm orange tabby sits beside a tipped mug and a spreading coffee
spill, halo slightly crooked, coffee paw-prints leading straight to
its paws. Pure standard library; writes a 1024x1024 /output/entry.png.
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024 * S
buf = bytearray(W * H * 3)


def _row(x0, x1, y, c):
    x0, x1 = max(0, x0), min(W, x1)
    if x1 > x0 and 0 <= y < H:
        i = (y * W + x0) * 3
        buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int(y1 * S)):
        _row(int(x0 * S), int(x1 * S), y, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = (yy / S - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _row(int((cx - dx) * S), int((cx + dx) * S), yy, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _row(int(xs[i] * S), int(xs[i + 1] * S), yy, c)


def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    for i in range(n + 1):
        t = i / n
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def curve(p0, p1, p2, w, c):
    for i in range(81):
        t = i / 80
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        circle(x, y, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    n = 90
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        circle(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, c)


def vgrad(y0, y1, top, bot):
    for y in range(int(y0), int(y1)):
        t = (y - y0) / max(1, y1 - y0)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        rect(0, y, 1024, y + 1, c)


def save(path="/output/entry.png"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out = bytearray()
    for y in range(1024):
        out.append(0)
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                i = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    j = i + dx * 3
                    r += buf[j]; g += buf[j + 1]; b += buf[j + 2]
            n = S * S
            out += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(out), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


# palette
WALL_T, WALL_B = (252, 226, 190), (244, 196, 150)
WOOD, WOOD_D = (168, 104, 62), (138, 82, 46)
CAT, CAT_D, CREAM = (242, 150, 62), (214, 112, 38), (255, 240, 220)
INK = (52, 36, 30)
COFFEE, COFFEE_L = (92, 52, 30), (122, 74, 42)
MUG, MUG_D = (44, 140, 160), (32, 108, 126)

vgrad(0, 700, WALL_T, WALL_B)
# crooked picture frame on the wall: something happened here
poly([(742, 92), (946, 128), (922, 300), (718, 264)], (120, 78, 48))
poly([(762, 118), (922, 146), (904, 278), (744, 250)], (190, 220, 228))
circle(850, 180, 34, (250, 204, 92))
poly([(744, 250), (820, 186), (872, 232), (904, 278)], (110, 168, 110))
# window light, left
rrect(56, 84, 300, 400, 18, (255, 248, 226))
rrect(72, 100, 284, 384, 12, (196, 228, 238))
rect(170, 100, 186, 384, (255, 248, 226))
rect(72, 232, 284, 248, (255, 248, 226))
circle(128, 160, 30, (252, 214, 110))
# table
rect(0, 690, 1024, 1024, WOOD)
for yy in (748, 824, 906):
    rect(0, yy, 1024, yy + 5, WOOD_D)
rect(0, 690, 1024, 706, (196, 132, 84))
# soft shadows grounding cat and mug on the tabletop
ellipse(372, 946, 260, 44, (146, 90, 52))
ellipse(770, 920, 190, 36, (146, 90, 52))

# coffee spill (drawn before cat/mug so they sit in it)
ellipse(726, 884, 268, 74, COFFEE)
ellipse(600, 862, 150, 46, COFFEE)
ellipse(836, 848, 120, 38, COFFEE_L)
ellipse(726, 878, 210, 52, COFFEE_L)
for (x, y, r) in ((452, 828, 13), (486, 884, 9), (930, 922, 15), (958, 856, 8), (540, 936, 11)):
    circle(x, y, r, COFFEE)
# paw-print trail from the mug to the cat: the evidence
for (x, y, a) in ((612, 952, -0.4), (520, 976, 0.3), (452, 944, -0.3)):
    ellipse(x, y, 17, 13, COFFEE)
    for dx, dy in ((-20, -14), (-7, -20), (7, -20), (20, -14)):
        circle(x + dx, y + dy, 6, COFFEE)

# tail curled around, tip twitching up
curve((540, 900), (660, 950), (648, 812), 52, CAT)
for t in (0.55, 0.72, 0.88):
    x = (1-t)**2*540 + 2*(1-t)*t*660 + t*t*648
    y = (1-t)**2*900 + 2*(1-t)*t*950 + t*t*812
    circle(x, y, 27, CAT_D)
circle(648, 812, 28, CREAM)

# body: sitting upright, very composed
ellipse(372, 742, 196, 208, CAT)
ellipse(372, 786, 118, 150, CREAM)
# haunches and front legs together
ellipse(222, 872, 92, 76, CAT)
ellipse(522, 872, 92, 76, CAT)
rrect(318, 742, 366, 922, 24, CAT)
rrect(380, 742, 428, 922, 24, CAT)
ellipse(342, 926, 44, 22, CREAM)
ellipse(404, 926, 44, 22, CREAM)
# one front paw is, regrettably, coffee-stained
ellipse(404, 918, 40, 18, COFFEE_L)
for dx in (-24, 0, 24):
    line(404 + dx, 906, 404 + dx, 928, 5, INK)
    line(342 + dx, 906, 342 + dx, 928, 5, INK)
# chest stripes
for yy in (640, 676):
    arc(372, yy, 120, 44, 25, 155, 13, CAT_D)

# head
poly([(244, 392), (222, 238), (352, 316)], CAT)          # left ear
poly([(500, 392), (522, 238), (392, 316)], CAT)          # right ear
poly([(262, 362), (250, 278), (326, 326)], (250, 178, 168))
poly([(482, 362), (494, 278), (418, 326)], (250, 178, 168))
ellipse(372, 452, 188, 168, CAT)
ellipse(372, 520, 104, 78, CREAM)
# forehead stripes
for dx, ln in ((-64, 44), (-22, 56), (22, 56), (64, 44)):
    line(372 + dx, 306, 372 + dx, 306 + ln, 15, CAT_D)
for dx in (-150, 150):
    line(372 + dx, 452, 372 + dx + (26 if dx > 0 else -26), 470, 13, CAT_D)
    line(372 + dx, 496, 372 + dx + (26 if dx > 0 else -26), 506, 13, CAT_D)
# enormous innocent eyes, looking up and away from the mug
for cx in (300, 444):
    ellipse(cx, 446, 46, 54, (255, 255, 255))
    ellipse(cx - 10, 432, 30, 38, (70, 140, 90))
    ellipse(cx - 12, 430, 15, 24, INK)
    circle(cx - 22, 414, 10, (255, 255, 255))
    circle(cx - 2, 448, 5, (255, 255, 255))
    arc(cx, 446, 48, 56, 180, 360, 8, INK)
# raised brows of pure innocence
arc(300, 372, 44, 20, 200, 340, 9, CAT_D)
arc(444, 372, 44, 20, 200, 340, 9, CAT_D)
# nose + tiny flat "who, me?" mouth
poly([(356, 516), (388, 516), (372, 534)], (238, 120, 130))
arc(356, 534, 17, 13, 15, 165, 7, INK)
arc(388, 534, 17, 13, 15, 165, 7, INK)
# whiskers
for sgn in (-1, 1):
    for dy, tilt in ((-16, -22), (2, 0), (20, 22)):
        line(372 + sgn * 78, 522 + dy, 372 + sgn * 196, 522 + dy + tilt, 5, (255, 252, 244))
# blush
ellipse(262, 528, 30, 16, (248, 170, 140))
ellipse(482, 528, 30, 16, (248, 170, 140))
# a slightly crooked halo, because of course
arc(372, 212, 96, 26, 0, 360, 15, (250, 204, 82))
arc(372, 212, 96, 26, 0, 360, 6, (255, 232, 150))

# the tipped mug, lying on its side, coffee still pouring out
ellipse(756, 812, 128, 92, MUG_D)                      # body shadow side
rrect(660, 724, 852, 900, 40, MUG)
ellipse(756, 812, 96, 88, MUG)
ellipse(668, 812, 34, 84, (240, 248, 250))             # open rim
ellipse(668, 812, 24, 70, COFFEE)                      # coffee inside rim
ellipse(660, 812, 12, 44, COFFEE_L)
arc(852, 812, 52, 62, -80, 80, 30, MUG_D)              # handle
arc(852, 812, 52, 62, -80, 80, 16, MUG)
# a heart on the mug, now sideways
circle(742, 786, 24, (255, 240, 220))
circle(786, 786, 24, (255, 240, 220))
poly([(720, 796), (808, 796), (764, 856)], (255, 240, 220))
# last drips from the rim
curve((648, 856), (622, 884), (612, 910), 13, COFFEE)
circle(610, 920, 10, COFFEE)
# steam curls rising off the spill
for x in (700, 790):
    curve((x, 800), (x - 34, 740), (x + 6, 682), 9, (255, 250, 240))
    curve((x + 6, 682), (x + 40, 640), (x + 2, 596), 9, (255, 250, 240))
# innocent sparkles around the halo, plus the fallen spoon as evidence
for (x, y) in ((238, 196), (512, 178), (372, 140)):
    line(x - 18, y, x + 18, y, 7, (255, 226, 130))
    line(x, y - 18, x, y + 18, 7, (255, 226, 130))
ellipse(566, 896, 30, 16, (210, 216, 224))
line(588, 888, 650, 852, 12, (190, 198, 208))

save()
