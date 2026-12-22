"""The Cat Clearly Did Not Knock Over That Mug - make.fun entry.

Draws one square picture with the Python standard library only:
a calm tabby sitting inside a yellow evidence-tape outline, one paw
raised as if taking an oath and the other resting on a book, beside a
freshly knocked-over coffee mug with an evidence marker.  The coffee
paw-prints stop exactly at the tape line.  Deterministic: no network,
no randomness, no clock.  Writes /output/entry.png (1024x1024).
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2                      # supersample factor for smooth edges
W = SIZE * SS

INK = (74, 44, 32)          # warm dark-brown outline
CREAM = (255, 243, 214)
WALL_TOP = (250, 233, 196)
WALL_BOT = (243, 211, 160)
ARCH = (199, 219, 190)
ARCH_EDGE = (150, 178, 143)
TABLE = (176, 116, 72)
TABLE_DARK = (146, 90, 54)
TABLE_LINE = (128, 76, 45)
FUR = (238, 154, 74)        # orange tabby
FUR_DARK = (205, 112, 48)
FUR_LIGHT = (252, 205, 150)
MUZZLE = (255, 238, 210)
PINK = (244, 150, 150)
EYE = (64, 140, 96)
COFFEE = (96, 52, 30)
COFFEE_LIGHT = (146, 88, 50)
MUG = (214, 70, 60)
MUG_DARK = (178, 48, 42)
TEAL = (38, 128, 128)
YELLOW = (250, 201, 40)
NAVY = (46, 58, 104)
WHITE = (255, 252, 244)
SHADOW = (120, 74, 44)

rows = [bytearray(W * 3) for _ in range(W)]


def _span(y, x0, x1, color):
    if y < 0 or y >= W:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    row = rows[y]
    row[x0 * 3:(x1 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x, y, w, h, color):
    for yy in range(int(y * SS), int((y + h) * SS)):
        _span(yy, int(x * SS), int((x + w) * SS) - 1, color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, int(cx - dx), int(cx + dx), color)


def ellipse_o(cx, cy, rx, ry, color, edge=INK, grow=5):
    ellipse(cx, cy, rx + grow, ry + grow, edge)
    ellipse(cx, cy, rx, ry, color)


def polygon(points, color):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        hits = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                hits.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for i in range(0, len(hits) - 1, 2):
            _span(yy, int(hits[i]), int(hits[i + 1]), color)


def line(p1, p2, width, color):
    x1, y1 = p1
    x2, y2 = p2
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS))
    r = width / 2
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color)


def polyline(points, width, color, close=False):
    seq = list(points) + ([points[0]] if close else [])
    for a, b in zip(seq, seq[1:]):
        line(a, b, width, color)


def arc(cx, cy, rx, ry, a0, a1, width, color):
    steps = max(8, int(abs(a1 - a0) * 40))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev is not None:
            line(prev, p, width, color)
        prev = p


def blob(cx, cy, rx, ry, wobbles, color):
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        k = 1 + sum(amp * math.sin(freq * a + phase)
                    for amp, freq, phase in wobbles)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    polygon(pts, color)
    return pts


def paw_print(cx, cy, s, color, angle=0.0):
    ca, sa = math.cos(angle), math.sin(angle)

    def place(dx, dy, rx, ry):
        ellipse(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca, rx, ry, color)

    place(0, 6 * s, 13 * s, 10 * s)
    for dx, dy in ((-16, -6), (-6, -12), (6, -12), (16, -6)):
        place(dx * s, dy * s, 5.5 * s, 7 * s)


def background():
    for y in range(SIZE):
        t = y / SIZE
        color = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                      for i in range(3))
        rect(0, y, SIZE, 1, color)
    # pale arch behind the cat, like a portrait backdrop
    ellipse(400, 400, 330, 350, ARCH_EDGE)
    ellipse(400, 400, 318, 338, ARCH)
    rect(82, 400, 636, 320, ARCH)
    line((82, 400), (82, 720), 10, ARCH_EDGE)
    line((718, 400), (718, 720), 10, ARCH_EDGE)
    # hanging lamp glow dots on the wall, right side
    for cx, cy, r in ((850, 150, 46), (930, 250, 30), (790, 270, 22)):
        ellipse(cx, cy, r, r, (252, 224, 160))
    # tabletop
    polygon([(0, 712), (1024, 712), (1024, 1024), (0, 1024)], TABLE)
    rect(0, 712, 1024, 14, TABLE_DARK)
    for y in (790, 872, 954):
        line((0, y), (1024, y), 5, TABLE_LINE)
    for x in (150, 430, 720, 950):
        line((x, 726), (x - 60, 1024), 4, TABLE_LINE)


def evidence_tape(front=False):
    quad = [(72, 952), (664, 952), (596, 716), (140, 716)]
    edges = [(quad[0], quad[1])] if front else [
        (quad[1], quad[2]), (quad[2], quad[3]), (quad[3], quad[0])]
    for a, b in edges:
        line(a, b, 26, YELLOW)
    # black hazard dashes along the tape
    for a, b in edges:
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        n = int(length // 64)
        for i in range(n):
            t0 = (i * 64 + 10) / length
            t1 = (i * 64 + 34) / length
            line((a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                 (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1),
                 26, INK)


def book():
    # the thick book the witness swears on
    polygon([(96, 868), (300, 848), (318, 922), (114, 942)], INK)
    polygon([(106, 864), (294, 846), (308, 914), (122, 932)], NAVY)
    polygon([(122, 874), (286, 858), (296, 906), (134, 920)], CREAM)
    line((140, 888), (278, 874), 4, (190, 170, 130))
    line((142, 902), (280, 888), 4, (190, 170, 130))


def cat():
    ellipse(392, 908, 238, 30, (150, 98, 62))                 # ground shadow
    # tail curled around the right side, striped
    # haunches and torso
    ellipse_o(272, 788, 104, 116, FUR)
    ellipse_o(512, 788, 104, 116, FUR)
    ellipse_o(392, 660, 178, 216, FUR)
    ellipse(392, 716, 104, 146, MUZZLE)                # chest
    for x, y in ((262, 640), (252, 712), (522, 640), (532, 712)):
        arc(x, y, 44, 20, math.radians(15), math.radians(165), 12, FUR_DARK)
    # tail tip curled out on the right, striped, staying inside the tape
    arc(548, 856, 96, 48, math.radians(-30), math.radians(150), 52, INK)
    arc(548, 856, 96, 48, math.radians(-30), math.radians(150), 40, FUR)
    for a in (10, 55, 100):
        rad = math.radians(a)
        x = 548 + 96 * math.cos(rad)
        y = 856 + 48 * math.sin(rad)
        line((x - 10, y - 14), (x + 10, y + 16), 11, FUR_DARK)
    # front leg resting on the book
    line((322, 700), (262, 838), 66, INK)
    line((322, 700), (262, 838), 54, FUR)
    ellipse_o(258, 848, 46, 30, FUR_LIGHT)
    for dx in (-18, 0, 18):
        line((258 + dx, 834), (258 + dx, 856), 5, INK)
    # raised oath paw beside the head, pad to the viewer
    line((486, 676), (566, 548), 66, INK)
    line((486, 676), (566, 548), 54, FUR)
    ellipse_o(576, 522, 52, 58, FUR_LIGHT)
    ellipse(576, 540, 24, 19, PINK)
    for dx, dy in ((-30, 496), (-10, 484), (12, 484), (32, 498)):
        ellipse(576 + dx, dy, 10, 13, PINK)
    # ears
    polygon([(262, 300), (282, 128), (404, 224)], INK)
    polygon([(522, 300), (502, 128), (380, 224)], INK)
    polygon([(276, 282), (292, 158), (382, 226)], FUR)
    polygon([(508, 282), (492, 158), (402, 226)], FUR)
    polygon([(292, 262), (302, 186), (356, 228)], PINK)
    polygon([(492, 262), (482, 186), (428, 228)], PINK)
    # head
    ellipse_o(392, 372, 188, 164, FUR)
    ellipse(316, 452, 84, 62, FUR_LIGHT)               # cheeks
    ellipse(468, 452, 84, 62, FUR_LIGHT)
    ellipse(392, 466, 92, 66, MUZZLE)
    for x in (330, 366, 402, 438):                     # forehead stripes
        line((x, 228), (x - 6, 282), 14, FUR_DARK)
    for y in (360, 402):                               # cheek stripes
        line((222, y), (282, y + 10), 12, FUR_DARK)
        line((562, y), (502, y + 10), 12, FUR_DARK)
    # wide innocent eyes, pointedly looking away from the mug
    for cx in (318, 466):
        ellipse_o(cx, 382, 46, 54, WHITE, grow=4)
        ellipse(cx - 14, 374, 27, 34, EYE)
        ellipse(cx - 16, 376, 13, 20, INK)
        ellipse(cx - 24, 358, 8, 10, WHITE)
        arc(cx, 316, 52, 26, math.radians(200), math.radians(340), 9, INK)
    # nose and small solemn mouth
    polygon([(372, 448), (412, 448), (392, 470)], PINK)
    polyline([(392, 470), (392, 484), (372, 496)], 6, INK)
    polyline([(392, 484), (412, 496)], 6, INK)
    # whiskers
    for dy, tilt in ((-16, -18), (4, 0), (24, 18)):
        line((300, 458 + dy), (168, 446 + dy + tilt), 5, WHITE)
        line((484, 458 + dy), (616, 446 + dy + tilt), 5, WHITE)
    # formal bowtie: this is a witness, after all
    polygon([(392, 556), (322, 522), (322, 592)], INK)
    polygon([(392, 556), (462, 522), (462, 592)], INK)
    polygon([(390, 556), (332, 532), (332, 582)], TEAL)
    polygon([(394, 556), (452, 532), (452, 582)], TEAL)
    ellipse_o(392, 557, 20, 20, (28, 102, 102), grow=4)


def mug_and_spill():
    ellipse(800, 886, 210, 36, SHADOW)
    # coffee spill spreading from the mug mouth toward the tape
    blob(772, 864, 158, 50,
         [(0.16, 3, 0.7), (0.10, 5, 2.1)], COFFEE)
    blob(748, 852, 112, 32,
         [(0.14, 4, 1.3)], COFFEE_LIGHT)
    ellipse(646, 838, 52, 12, (196, 138, 92))          # glossy highlight
    for cx, cy, r in ((548, 902, 16), (596, 926, 11), (900, 916, 14),
                      (946, 884, 9)):
        ellipse(cx, cy, r, r * 0.55, COFFEE)
    # coffee paw-prints that stop dead at the tape line
    paw_print(648, 798, 0.9, COFFEE, angle=-0.5)
    paw_print(612, 848, 0.85, COFFEE, angle=-0.9)
    # the mug on its side, mouth toward the cat
    polygon([(716, 686), (902, 660), (922, 806), (734, 836)], INK)
    polygon([(726, 694), (894, 670), (912, 798), (742, 826)], MUG)
    polygon([(756, 692), (806, 686), (818, 818), (768, 824)], CREAM)
    paw_print(862, 742, 1.15, CREAM, angle=0.4)        # emblem on the mug
    ellipse_o(728, 762, 40, 76, MUG_DARK)              # rim
    ellipse(728, 762, 28, 62, COFFEE)                  # coffee inside
    ellipse(720, 724, 12, 22, COFFEE_LIGHT)
    # handle flipped up over the body
    arc(852, 692, 52, 36, math.radians(180), math.radians(360), 30, INK)
    arc(852, 692, 52, 36, math.radians(180), math.radians(360), 19, MUG)
    # three droplets still in the air
    for cx, cy, r in ((664, 668, 13), (620, 716, 10), (690, 610, 9)):
        ellipse(cx, cy, r, r * 1.35, COFFEE)
        ellipse(cx - r * 0.3, cy - r * 0.4, r * 0.3, r * 0.4, COFFEE_LIGHT)


def evidence_marker():
    polygon([(856, 958), (972, 958), (946, 862), (882, 862)], INK)
    polygon([(866, 950), (962, 950), (940, 870), (888, 870)], YELLOW)
    line((914, 888), (914, 932), 13, INK)              # the number 1
    line((896, 900), (914, 888), 13, INK)
    line((896, 934), (932, 934), 13, INK)


def draw():
    background()
    evidence_tape()
    cat()
    book()
    ellipse_o(258, 848, 46, 30, FUR_LIGHT)   # paw back on top of the book
    for dx in (-18, 0, 18):
        line((258 + dx, 834), (258 + dx, 856), 5, INK)
    evidence_tape(front=True)
    mug_and_spill()
    evidence_marker()


def downsample():
    out = []
    for y in range(SIZE):
        top, bot = rows[2 * y], rows[2 * y + 1]
        row = bytearray(SIZE * 3)
        for x in range(SIZE):
            i = 6 * x
            j = 3 * x
            row[j] = (top[i] + top[i + 3] + bot[i] + bot[i + 3]) // 4
            row[j + 1] = (top[i + 1] + top[i + 4] + bot[i + 1] + bot[i + 4]) // 4
            row[j + 2] = (top[i + 2] + top[i + 5] + bot[i + 2] + bot[i + 5]) // 4
        out.append(bytes(row))
    return out


def png_bytes(rgb_rows):
    raw = b"".join(b"\x00" + r for r in rgb_rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    os.umask(0o022)
    draw()
    data = png_bytes(downsample())
    written = []
    for path in ("/output/entry.png", "output/entry.png"):
        try:
            folder = os.path.dirname(path)
            if folder:
                os.makedirs(folder, exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)
            os.chmod(path, 0o644)
            written.append(path)
        except OSError:
            continue
    if not written:
        raise SystemExit("no writable output location")
    print("wrote", ", ".join(written), len(data), "bytes")


if __name__ == "__main__":
    main()
