#!/usr/bin/env python3
"""A Cat Secretly Running a Christmas Bakery.

Stdlib-only PNG painter (no Pillow). Paints a 1024x1024 storybook scene and
writes it to /output/entry.png: a ginger cat in a tiny baker's hat and apron,
caught mid-shift running a Christmas bakery while the humans are away --
kneading dough at the counter, gingerbread house and cookies cooling, oven
glowing, flour dust everywhere, and a "CLOSED -- shhh!" sign on the door
while a customer peeks in.
"""
import math
import os
import struct
import zlib

W = 1024
H = 1024

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def blend_px(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, int(x0))
    y0 = max(0, int(y0))
    x1 = min(W, int(x1))
    y1 = min(H, int(y1))
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def disc(cx, cy, r, c):
    r = int(r)
    for y in range(int(cy) - r, int(cy) + r + 1):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        for x in range(int(cx) - dx, int(cx) + dx + 1):
            px(x, y, c)


def disc_blend(cx, cy, r, c, a):
    r = int(r)
    for y in range(int(cy) - r, int(cy) + r + 1):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        for x in range(int(cx) - dx, int(cx) + dx + 1):
            blend_px(x, y, c, a)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy) - int(ry) - 1, int(cy) + int(ry) + 2):
        dy = (y - cy) / max(1.0, ry)
        if abs(dy) > 1:
            continue
        dx = int(rx * math.sqrt(max(0.0, 1 - dy * dy)))
        for x in range(int(cx) - dx, int(cx) + dx + 1):
            px(x, y, c)


def ellipse_blend(cx, cy, rx, ry, c, a):
    for y in range(int(cy) - int(ry) - 1, int(cy) + int(ry) + 2):
        dy = (y - cy) / max(1.0, ry)
        if abs(dy) > 1:
            continue
        dx = int(rx * math.sqrt(max(0.0, 1 - dy * dy)))
        for x in range(int(cx) - dx, int(cx) + dx + 1):
            blend_px(x, y, c, a)


def poly(points, c):
    """Scanline fill of a polygon given as [(x, y), ...]."""
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                t = (y - y1) / (y2 - y1)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                px(x, y, c)


def line(x0, y0, x1, y1, c, w=3):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for s in range(steps + 1):
        t = s / max(1, steps)
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w // 2 + 1, c)


def ring(cx, cy, r, c, w=4):
    for y in range(int(cy) - r - w, int(cy) + r + w + 1):
        for x in range(int(cx) - r - w, int(cx) + r + w + 1):
            d = math.hypot(x - cx, y - cy)
            if abs(d - r) <= w / 2:
                px(x, y, c)


def star(cx, cy, r, c):
    for k in range(5):
        a1 = -math.pi / 2 + k * 2 * math.pi / 5
        a2 = a1 + math.pi / 5
        poly([(cx, cy),
              (cx + r * math.cos(a1), cy + r * math.sin(a1)),
              (cx + r * 0.45 * math.cos(a2), cy + r * 0.45 * math.sin(a2))], c)


# ------------------------------------------------------------- tiny 5x7 font
FONT = {
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    's': ["00000", "00000", "01110", "10000", "01110", "00001", "11110"],
    'h': ["10000", "10000", "10000", "11110", "10001", "10001", "10001"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def draw_text(text, x, y, c, scale=2):
    cx = x
    for ch in text:
        g = FONT.get(ch, FONT[' '])
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == '1':
                    fill_rect(cx + col * scale, y + r * scale,
                              cx + (col + 1) * scale, y + (r + 1) * scale, c)
        cx += 6 * scale


def text_width(text, scale=2):
    return len(text) * 6 * scale - scale


# ------------------------------------------------------------- palette
CREAM_TOP = (253, 238, 205)
CREAM_BOT = (238, 205, 158)
WALL_DARK = (214, 172, 120)
FLOOR = (146, 96, 52)
FLOOR_DARK = (122, 78, 40)
WOOD = (176, 120, 66)
WOOD_DARK = (138, 88, 44)
COUNTER_TOP = (206, 150, 88)
COUNTER_FRONT = (158, 104, 54)
BRICK = (168, 82, 58)
BRICK_DARK = (140, 64, 46)
OVEN_GLOW = (255, 150, 50)
FIRE_Y = (255, 214, 90)
NIGHT = (32, 48, 88)
SNOW = (240, 244, 252)
CAT = (232, 138, 54)
CAT_DARK = (198, 106, 38)
CAT_LIGHT = (250, 196, 130)
WHITE = (255, 252, 246)
RED = (178, 34, 34)
GREEN = (34, 120, 62)
GOLD = (232, 178, 60)


def vgrad_fill(y0, y1, top, bottom):
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        fill_rect(0, y, W, y + 1, c)


# ------------------------------------------------------------- scene
# 1. walls + floor
vgrad_fill(0, 830, CREAM_TOP, CREAM_BOT)
fill_rect(0, 830, W, H, FLOOR)
for i in range(6):
    y = 852 + i * 28
    fill_rect(0, y, W, y + 3, FLOOR_DARK)
# wainscot line
fill_rect(0, 824, W, 832, WOOD_DARK)

# 2. snowy window, top right
wx0, wy0, wx1, wy1 = 742, 70, 972, 330
fill_rect(wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14, WOOD_DARK)
fill_rect(wx0, wy0, wx1, wy1, NIGHT)
disc(920, 118, 34, (235, 232, 200))          # moon
disc(908, 110, 30, NIGHT)                    # moon shadow bite
for (sx, sy, sr) in [(770, 130, 5), (830, 90, 4), (880, 170, 6), (790, 230, 5),
                     (850, 260, 4), (930, 230, 5), (770, 290, 4), (900, 300, 4),
                     (810, 180, 3), (950, 150, 3), (860, 120, 3), (940, 270, 3)]:
    disc(sx, sy, sr, SNOW)
# snow drift at window bottom
ellipse(857, 335, 120, 26, SNOW)
fill_rect(wx0, wy0 + 118, wx1, wy0 + 126, WOOD)   # cross bar h
fill_rect(wx0 + 112, wy0, wx0 + 120, wy1, WOOD)   # cross bar v
# icicles on the window top
for ix in (760, 800, 860, 920, 955):
    poly([(ix, wy0), (ix + 14, wy0), (ix + 7, wy0 + 34)], (214, 232, 248))

# 3. wreath on the wall, top left
ring(150, 150, 62, GREEN, 26)
ring(150, 150, 62, (46, 140, 74), 12)
for (bx, by) in [(110, 110), (196, 108), (104, 190), (200, 192), (150, 92), (150, 210)]:
    disc(bx, by, 9, RED)
    disc(bx - 3, by - 3, 3, (255, 120, 120))
# bow under wreath
poly([(150, 208), (118, 232), (150, 226)], RED)
poly([(150, 208), (182, 232), (150, 226)], RED)
disc(150, 212, 9, (200, 50, 50))

# 4. string lights across the top
for t in range(0, 101, 2):
    x = int(40 + t / 100 * 944)
    y = int(28 + 46 * math.sin(math.pi * t / 100))
    if t % 10 == 0:
        disc(x, y, 4, WOOD_DARK)
bulb_cols = [(255, 80, 80), (255, 200, 60), (90, 200, 110), (90, 160, 255)]
for i, bx in enumerate(range(90, 980, 62)):
    by = int(28 + 46 * math.sin(math.pi * (bx - 40) / 944))
    line(bx, by, bx, by + 12, WOOD_DARK, 2)
    disc(bx, by + 20, 8, bulb_cols[i % 4])
    disc(bx - 2, by + 18, 3, (255, 255, 255))

# 5. brick oven, left, with warm glow
fill_rect(30, 420, 300, 830, BRICK)
for ry in range(440, 820, 42):
    fill_rect(30, ry, 300, ry + 4, BRICK_DARK)
for rx in range(60, 300, 58):
    fill_rect(rx, 420, rx + 4, 830, BRICK_DARK)
# oven mouth (arched)
poly([(70, 620), (70, 560), (110, 510), (220, 510), (260, 560), (260, 620)], (40, 22, 16))
disc_blend(165, 565, 95, OVEN_GLOW, 0.28)
disc_blend(165, 565, 60, OVEN_GLOW, 0.20)
ellipse(165, 580, 82, 52, (58, 26, 14))
# fire tongues
for (fx, fh) in [(120, 46), (150, 62), (185, 54), (215, 40)]:
    poly([(fx - 14, 620), (fx, 620 - fh), (fx + 14, 620)], FIRE_Y)
    poly([(fx - 7, 620), (fx, 620 - fh + 16), (fx + 7, 620)], OVEN_GLOW)
# tray of cookies sliding out of the oven
fill_rect(96, 618, 234, 630, (90, 60, 30))
for cx in range(112, 228, 28):
    disc(cx, 614, 10, (214, 164, 104))
    disc(cx - 3, 612, 2, (90, 50, 20))
    disc(cx + 3, 616, 2, (90, 50, 20))
# glow spill on the floor
ellipse_blend(165, 700, 150, 60, OVEN_GLOW, 0.25)
ellipse_blend(165, 660, 110, 44, OVEN_GLOW, 0.30)

# 6. door, right edge, ajar with the sign + peeking customer
fill_rect(930, 380, 1024, 830, WOOD_DARK)
fill_rect(946, 396, 1008, 814, (96, 60, 34))
disc(962, 610, 6, GOLD)
# gap of light + a peeking eye and nose
fill_rect(918, 396, 946, 814, (255, 214, 130))
ellipse(932, 560, 9, 13, WHITE)
disc(932, 560, 5, (40, 30, 20))
disc(930, 562, 2, WHITE)
ellipse(936, 596, 8, 11, (232, 178, 140))
# hanging sign on the door
line(975, 420, 975, 448, WOOD_DARK, 3)
fill_rect(918, 448, 1012, 522, (250, 240, 200))
fill_rect(918, 448, 1012, 456, RED)
draw_text("CLOSED", 928, 466, (122, 20, 20), scale=2)
draw_text("shhh!", 948, 496, (90, 60, 40), scale=2)

# 7. counter across the lower middle
fill_rect(300, 640, 930, 700, COUNTER_TOP)
fill_rect(300, 700, 930, 830, COUNTER_FRONT)
for px0 in range(330, 930, 90):
    fill_rect(px0, 700, px0 + 4, 830, WOOD_DARK)
fill_rect(300, 640, 930, 648, (226, 176, 110))
# flour dust on the counter
for (fx, fy, fr) in [(330, 652, 6), (360, 648, 4), (410, 656, 5), (470, 650, 4),
                     (560, 654, 6), (640, 650, 4), (700, 656, 5), (780, 650, 4),
                     (860, 654, 6), (900, 648, 4), (520, 658, 3), (740, 658, 3)]:
    disc(fx, fy, fr, (255, 250, 240))

# 8. gingerbread house on the counter (right of the cat)
gh_x, gh_y = 700, 560
fill_rect(gh_x, gh_y, gh_x + 130, gh_y + 80, (122, 74, 32))
poly([(gh_x - 12, gh_y), (gh_x + 65, gh_y - 52), (gh_x + 142, gh_y)], (96, 56, 24))
# icing on the roof edges
line(gh_x - 12, gh_y, gh_x + 65, gh_y - 52, WHITE, 6)
line(gh_x + 142, gh_y, gh_x + 65, gh_y - 52, WHITE, 6)
fill_rect(gh_x + 55, gh_y + 34, gh_x + 75, gh_y + 80, (70, 40, 18))  # door
disc(gh_x + 28, gh_y + 30, 9, (255, 220, 90))   # window
disc(gh_x + 102, gh_y + 30, 9, (255, 220, 90))
for (cx, cy, cc) in [(gh_x + 12, gh_y + 8, RED), (gh_x + 118, gh_y + 8, GREEN),
                     (gh_x + 65, gh_y - 30, RED), (gh_x + 40, gh_y + 60, GOLD),
                     (gh_x + 90, gh_y + 60, GOLD)]:
    disc(cx, cy, 5, cc)
# candy cane beside the house
line(852, 640, 852, 580, RED, 7)
disc(852, 576, 8, RED)
disc(848, 574, 4, WHITE)

# 9. cookie cooling rack (left of the cat)
fill_rect(330, 600, 470, 606, (120, 120, 120))
fill_rect(330, 624, 470, 630, (120, 120, 120))
for rx in (340, 400, 460):
    fill_rect(rx, 600, rx + 3, 640, (120, 120, 120))
for (cx, cy) in [(352, 592), (388, 592), (424, 592), (452, 592)]:
    disc(cx, cy, 12, (214, 164, 104))
    disc(cx - 4, cy - 3, 2, (90, 50, 20))
    disc(cx + 4, cy + 3, 2, (90, 50, 20))
    disc(cx, cy - 5, 2, (90, 50, 20))
# star cookie
star(408, 566, 13, (232, 178, 60))

# 10. rolling pin + dough blob + bowl on the counter
line(500, 628, 590, 616, WOOD, 10)
disc(498, 628, 9, WOOD_DARK)
disc(592, 616, 9, WOOD_DARK)
ellipse(540, 636, 52, 14, (246, 232, 204))   # flattened dough
ellipse(540, 630, 52, 12, (250, 240, 214))
# mixing bowl
poly([(600, 640), (610, 606), (668, 606), (678, 640)], (60, 90, 160))
ellipse(639, 606, 34, 8, (90, 130, 200))

# 11. THE CAT -- ginger tabby standing at the counter, baker hat + apron
# tail curling up on the right side -- one smooth thick curve
tail_pts = []
for t in range(0, 26):
    ang = t / 25.0
    tx = 618 + int(150 * ang)
    ty = 690 - int(190 * math.sin(ang * math.pi * 0.62)) - int(40 * ang)
    tail_pts.append((tx, ty))
for i in range(len(tail_pts) - 1):
    line(tail_pts[i][0], tail_pts[i][1], tail_pts[i + 1][0], tail_pts[i + 1][1], CAT, 24)
for i in range(0, len(tail_pts) - 1, 4):
    line(tail_pts[i][0], tail_pts[i][1], tail_pts[i + 1][0], tail_pts[i + 1][1], CAT_DARK, 26)
disc(tail_pts[-1][0], tail_pts[-1][1], 13, CAT_LIGHT)
# body (behind counter, chest up)
ellipse(512, 640, 108, 130, CAT)
ellipse(512, 668, 74, 96, CAT_LIGHT)   # belly / chest
# apron
poly([(452, 560), (572, 560), (596, 700), (428, 700)], WHITE)
poly([(452, 560), (572, 560), (560, 600), (464, 600)], (226, 226, 226))
disc(512, 640, 10, RED)                # paw-print-ish bow on apron
disc(504, 632, 4, RED)
disc(520, 632, 4, RED)
# stripes on the body
for sx in (452, 478, 546, 572):
    line(sx, 560, sx + 8, 640, CAT_DARK, 5)
# head
disc(512, 470, 92, CAT)
# ears
poly([(448, 420), (436, 330), (500, 392)], CAT)
poly([(576, 420), (588, 330), (524, 392)], CAT)
poly([(458, 408), (452, 352), (488, 388)], (248, 150, 150))
poly([(566, 408), (572, 352), (536, 388)], (248, 150, 150))
# head stripes
for sx in (470, 512, 554):
    line(sx, 392, sx + 4, 424, CAT_DARK, 5)
# baker's hat
ellipse(512, 396, 96, 34, WHITE)
disc(470, 372, 30, WHITE)
disc(512, 358, 34, WHITE)
disc(554, 372, 30, WHITE)
ellipse(512, 400, 96, 16, (238, 238, 238))
# face: eyes glancing sideways (caught in the act!)
ellipse(478, 470, 17, 20, WHITE)
ellipse(546, 470, 17, 20, WHITE)
disc(484, 472, 8, (30, 90, 40))
disc(540, 472, 8, (30, 90, 40))
disc(487, 469, 3, WHITE)
disc(543, 469, 3, WHITE)
# nose + mouth + whiskers
poly([(504, 500), (520, 500), (512, 512)], (232, 110, 130))
line(512, 512, 512, 528, (120, 70, 50), 3)
line(512, 528, 496, 538, (120, 70, 50), 3)
line(512, 528, 528, 538, (120, 70, 50), 3)
for (wx0, wy0, wx1, wy1) in [(440, 500, 380, 488), (440, 512, 382, 512),
                             (440, 524, 384, 536), (584, 500, 644, 488),
                             (584, 512, 642, 512), (584, 524, 640, 536)]:
    line(wx0, wy0, wx1, wy1, (240, 230, 220), 2)
# flour smudge on the nose + cheek
disc(512, 500, 5, (255, 250, 240))
disc(468, 516, 6, (255, 250, 240))
# front paws on the dough, mid-knead
ellipse(468, 636, 30, 18, CAT)
ellipse(556, 636, 30, 18, CAT)
disc(468, 634, 8, (255, 250, 240))
disc(556, 634, 8, (255, 250, 240))
for toe in (-8, 0, 8):
    line(468 + toe, 648, 468 + toe, 654, CAT_DARK, 2)
    line(556 + toe, 648, 556 + toe, 654, CAT_DARK, 2)

# 12. mince pies + scattered flour on the floor
for (mx, my) in [(120, 880), (180, 900), (240, 884)]:
    disc(mx, my, 16, (160, 110, 60))
    disc(mx, my, 10, (220, 170, 110))
    disc(mx, my, 4, RED)
for (fx, fy, fr) in [(80, 950, 5), (300, 960, 4), (700, 950, 5), (900, 960, 4),
                     (500, 980, 4), (180, 1000, 5), (820, 1000, 4)]:
    disc(fx, fy, fr, (255, 250, 240))
# a fallen cookie near the oven
disc(330, 940, 14, (214, 164, 104))
disc(326, 937, 2, (90, 50, 20))
disc(334, 943, 2, (90, 50, 20))

# 13. warm light wash + soft vignette
for r in range(0, 160, 5):
    disc_blend(165, 580, 160 - r, OVEN_GLOW, 0.010)
# soft vignette: dark translucent frame bands
for k in range(46):
    a = 0.16 * (1 - k / 46)
    for x in range(k, W - k):
        blend_px(x, k, (40, 20, 10), a * 0.35)
        blend_px(x, H - 1 - k, (40, 20, 10), a * 0.35)
    for y in range(k, H - k):
        blend_px(k, y, (40, 20, 10), a * 0.35)
        blend_px(W - 1 - k, y, (40, 20, 10), a * 0.35)


# ------------------------------------------------------------- PNG writer
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    size = write_png(out)
    print("wrote", out, size, "bytes")
