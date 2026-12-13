#!/usr/bin/env python3
"""The Cat Is Innocent: one deterministic image, pure stdlib.

A prim white cat sits like a statue, gazing innocently at the ceiling,
while a trail of bright-blue pawprints leads from a toppled paint can
straight to its one raised, bright-blue paw.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor
SW, SH = W * SS, H * SS

# palette
CREAM   = (250, 238, 214)
WALL    = (240, 204, 158)
FLOOR   = (64, 145, 140)
FLOOR_D = (50, 122, 118)
INK     = (38, 34, 48)
WHITE   = (255, 252, 246)
SHADE   = (232, 222, 206)
PINK    = (244, 150, 160)
BLUE    = (30, 110, 235)
BLUE_D  = (18, 78, 190)
BLUE_L  = (96, 165, 255)
METAL   = (198, 205, 214)
METAL_D = (140, 150, 164)
GOLD    = (240, 180, 60)

fb = bytearray(SW * SH * 3)


def put_span(y, x0, x1, col):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0); x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    fb[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    for yy in range(int(y * SS), int((y + h) * SS)):
        put_span(yy, int(x * SS), int((x + w) * SS) - 1, col)


def ellipse(cx, cy, rx, ry, col, rot=0.0):
    """Filled ellipse, optionally rotated (radians)."""
    r = max(rx, ry)
    y0, y1 = int((cy - r) * SS), int((cy + r) * SS)
    c, s = math.cos(rot), math.sin(rot)
    for yy in range(y0, y1 + 1):
        py = (yy + 0.5) / SS - cy
        # solve quadratic for x extent on this scanline
        # ((x c + py s)/rx)^2 + ((-x s + py c)/ry)^2 = 1
        a = (c / rx) ** 2 + (s / ry) ** 2
        b = 2 * py * (c * s / rx ** 2 - s * c / ry ** 2)
        cc = (py * s / rx) ** 2 + (py * c / ry) ** 2 - 1
        disc = b * b - 4 * a * cc
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        xa = cx + (-b - sq) / (2 * a)
        xb = cx + (-b + sq) / (2 * a)
        put_span(yy, int(xa * SS), int(xb * SS), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def polygon(pts, col):
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys) * SS), int(max(ys) * SS)
    n = len(pts)
    for yy in range(y0, y1 + 1):
        py = (yy + 0.5) / SS
        xs = []
        for i in range(n):
            x1, y1e = pts[i]
            x2, y2e = pts[(i + 1) % n]
            if (y1e <= py < y2e) or (y2e <= py < y1e):
                xs.append(x1 + (py - y1e) * (x2 - x1) / (y2e - y1e))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            put_span(yy, int(xs[i] * SS), int(xs[i + 1] * SS), col)


def thick_line(x1, y1, x2, y2, w, col):
    d = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(d / (w * 0.16)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col)


def arc(cx, cy, r, a0, a1, w, col):
    steps = max(8, int(abs(a1 - a0) * r / (w * 0.16)))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), w / 2, col)


def pawprint(cx, cy, size, angle, col):
    """One bold pawprint: main pad + four toes, rotated by angle."""
    c, s = math.cos(angle), math.sin(angle)
    def rot(dx, dy):
        return cx + dx * c - dy * s, cy + dx * s + dy * c
    px, py = rot(0, size * 0.18)
    ellipse(px, py, size * 0.56, size * 0.45, col, angle)
    for dx, dy in ((-0.62, -0.34), (-0.21, -0.62), (0.21, -0.62), (0.62, -0.34)):
        px, py = rot(dx * size, dy * size)
        ellipse(px, py, size * 0.24, size * 0.31, col, angle)


def draw():
    # ---- room: cream wall, teal floor, skirting line
    rect(0, 0, W, H, WALL)
    polygon([(0, 700), (W, 640), (W, H), (0, H)], FLOOR)
    polygon([(0, 700), (W, 640), (W, 662), (0, 722)], FLOOR_D)
    # floor boards
    for i, yy in enumerate(range(770, 1024, 64)):
        thick_line(0, yy + 26, W, yy - 34, 5, FLOOR_D)
    # rug under cat
    ellipse(660, 905, 330, 92, (226, 110, 92))
    ellipse(660, 905, 282, 72, (240, 150, 118))
    ellipse(660, 905, 228, 52, (226, 110, 92))

    # ---- picture frame on wall, with a blue paw-smear across it
    rect(96, 84, 252, 196, GOLD)
    rect(116, 104, 212, 156, (214, 236, 242))
    circle(272, 150, 30, (250, 205, 90))                    # sun in picture
    polygon([(116, 260), (200, 176), (262, 260)], (120, 180, 130))
    polygon([(212, 260), (292, 190), (328, 260)], (96, 158, 112))
    pawprint(196, 196, 44, 0.5, BLUE)                       # smear on the art

    # ---- toppled paint can, lower left, mouth toward the cat
    # spill first (under can)
    ellipse(222, 872, 158, 50, BLUE)
    ellipse(306, 850, 92, 34, BLUE)
    ellipse(150, 902, 110, 34, BLUE_D)
    ellipse(238, 862, 120, 30, BLUE_L)
    # can body: lying on its side, axis pointing right-down
    polygon([(96, 700), (262, 748), (236, 884), (74, 836)], METAL)
    polygon([(92, 744), (258, 790), (248, 842), (82, 796)], BLUE)   # label band
    ellipse(84, 768, 30, 70, METAL_D, rot=0.28)             # closed end
    ellipse(84, 768, 18, 52, METAL, rot=0.28)
    ellipse(250, 816, 34, 72, METAL_D, rot=0.28)            # open rim
    ellipse(252, 816, 26, 60, BLUE_D, rot=0.28)             # paint inside
    ellipse(256, 800, 16, 36, BLUE, rot=0.28)
    # drips running from the mouth
    thick_line(268, 856, 330, 884, 20, BLUE)
    circle(344, 888, 15, BLUE)
    circle(128, 640, 9, BLUE)                               # stray splatter
    circle(70, 668, 6, BLUE)
    circle(392, 790, 8, BLUE)

    # ---- THE CAT: big, white, prim, statue-still, center-right
    cx = 756
    # tail curling around the base, blue tip
    arc(cx, 786, 178, math.radians(18), math.radians(162), 50, INK)
    arc(cx, 786, 178, math.radians(18), math.radians(162), 38, WHITE)
    circle(cx - 170, 840, 24, BLUE)                         # dipped tail tip
    # haunches + body (ink silhouette first, for thumbnail contrast)
    ellipse(cx - 128, 826, 104, 116, INK)
    ellipse(cx + 128, 826, 104, 116, INK)
    ellipse(cx, 726, 176, 224, INK)
    ellipse(cx - 128, 826, 96, 108, WHITE)
    ellipse(cx + 128, 826, 96, 108, WHITE)
    ellipse(cx, 726, 168, 216, WHITE)
    ellipse(cx, 766, 118, 158, SHADE)                       # belly shading
    ellipse(cx, 758, 104, 146, WHITE)
    # planted front leg (clean) + clean paw
    thick_line(cx + 62, 760, cx + 66, 916, 56, WHITE)
    ellipse(cx + 68, 930, 46, 26, WHITE)
    thick_line(cx + 52, 918, cx + 52, 938, 6, SHADE)
    thick_line(cx + 84, 918, cx + 84, 938, 6, SHADE)
    # raised front leg (viewer-left), ending in the BLUE paw
    thick_line(cx - 96, 716, cx - 190, 600, 68, INK)
    thick_line(cx - 96, 716, cx - 190, 600, 54, WHITE)
    circle(cx - 198, 576, 58, INK)
    circle(cx - 198, 576, 52, BLUE)                         # the guilty paw
    for dx, dy in ((-44, -30), (-16, -52), (16, -52), (44, -28)):
        circle(cx - 198 + dx, 576 + dy, 20, INK)
        circle(cx - 198 + dx, 576 + dy, 17, BLUE)           # blue toes
    ellipse(cx - 198, 588, 26, 20, BLUE_L)                  # pad highlight

    # ears
    polygon([(cx - 146, 380), (cx - 162, 206), (cx - 30, 296)], INK)
    polygon([(cx + 146, 380), (cx + 162, 206), (cx + 30, 296)], INK)
    ellipse(cx, 424, 176, 156, INK)
    polygon([(cx - 138, 372), (cx - 152, 218), (cx - 34, 300)], WHITE)
    polygon([(cx + 138, 372), (cx + 152, 218), (cx + 34, 300)], WHITE)
    polygon([(cx - 122, 344), (cx - 130, 254), (cx - 58, 306)], PINK)
    polygon([(cx + 122, 344), (cx + 130, 254), (cx + 58, 306)], PINK)
    # head
    ellipse(cx, 424, 168, 148, WHITE)
    # innocent face: eyes rolled up-left, away from the evidence
    for ex in (cx - 64, cx + 64):
        ellipse(ex, 416, 32, 38, INK)
        ellipse(ex, 416, 27, 33, WHITE)
        circle(ex - 9, 402, 17, INK)          # pupils rolled up-left, away
        circle(ex - 15, 395, 6, WHITE)
    # raised brows of pure innocence
    arc(cx - 64, 372, 40, math.radians(200), math.radians(320), 9, INK)
    arc(cx + 64, 372, 40, math.radians(220), math.radians(340), 9, INK)
    # nose (with one blue dot), tiny 'o' mouth, blush
    polygon([(cx - 16, 466), (cx + 16, 466), (cx, 488)], PINK)
    circle(cx + 9, 472, 6, BLUE)
    circle(cx, 516, 13, INK)
    circle(cx, 516, 7, (150, 70, 80))
    ellipse(cx - 112, 486, 30, 17, PINK)
    ellipse(cx + 112, 486, 30, 17, PINK)
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in ((-14, -16), (2, 0), (18, 16)):
            thick_line(cx + sgn * 52, 486 + dy,
                       cx + sgn * (150 if sgn < 0 else 172), 486 + dy + tilt, 6, INK)
    # a couple of blue speckles on the chest, for good measure
    circle(cx - 40, 640, 8, BLUE)
    circle(cx + 26, 684, 6, BLUE)

    # ---- FOREGROUND: the pawprint trail, can -> cat, huge and unmissable
    trail = [(362, 956, 58, 1.22), (458, 884, 60, 1.00),
             (548, 948, 62, 1.32)]
    for x, y, sz, a in trail:
        pawprint(x, y, sz, a, BLUE)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * SW * 3
        r1 = (2 * y + 1) * SW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j]     = (fb[i0]     + fb[i0 + 3] + fb[i1]     + fb[i1 + 3]) >> 2
            out[j + 1] = (fb[i0 + 1] + fb[i0 + 4] + fb[i1 + 1] + fb[i1 + 4]) >> 2
            out[j + 2] = (fb[i0 + 2] + fb[i0 + 5] + fb[i1 + 2] + fb[i1 + 5]) >> 2
    return bytes(out)


def png_bytes(rgb):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes(downsample())
    for path in ("/output/entry.png",
                 os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "entry.png")):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)
            return
        except OSError:
            continue
    raise SystemExit("could not write entry.png")


if __name__ == "__main__":
    main()
