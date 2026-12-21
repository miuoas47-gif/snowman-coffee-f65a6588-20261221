#!/usr/bin/env python3
"""One image: a snowman patiently queuing for the hot coffee that could melt him.

Pure-stdlib procedural illustration, rendered deterministically to a
1024x1024 PNG. No arguments; writes $MAKEFUN_OUTPUT_DIR/entry.png when
that variable is set, otherwise /output/entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H and alpha > 0:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            buf[i:i + 3] = bytes(color)
        else:
            for c in range(3):
                buf[i + c] = int(buf[i + c] * (1 - alpha) + color[c] * alpha + 0.5)


def lerp(a, b, t):
    return tuple(int(a[c] + (b[c] - a[c]) * t + 0.5) for c in range(3))


def background():
    top, mid, floor_top, floor_bot = (23, 62, 74), (38, 96, 104), (122, 78, 52), (74, 44, 30)
    for y in range(H):
        if y < 760:
            col = lerp(top, mid, y / 760)
        else:
            col = lerp(floor_top, floor_bot, (y - 760) / 264)
        row = bytes(col) * W
        buf[y * W * 3:(y + 1) * W * 3] = row
    # floor boards
    for y in range(792, H, 46):
        rect(0, y, W, y + 3, (58, 34, 22), 0.45)
    rect(0, 756, W, 764, (16, 40, 48), 0.8)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        for x in range(max(0, int(cx - rx)), min(W, int(cx + rx) + 1)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                a = alpha if d < 0.94 else alpha * max(0.0, (1 - d) / 0.06)
                blend(x, y, color, a)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color, alpha=1.0):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                blend(x, y, color, alpha)


def rounded_rect(x0, y0, x1, y1, r, color, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, alpha)
    rect(x0, y0 + r, x1, y1 - r, color, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color, alpha)


def line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


def polyline(points, width, color, alpha=1.0):
    for i in range(len(points) - 1):
        line(*points[i], *points[i + 1], width, color, alpha)


def arc(cx, cy, r, a0, a1, width, color, alpha=1.0):
    steps = 90
    prev = None
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            line(*prev, *p, width, color, alpha)
        prev = p


# Palette
INK = (24, 30, 38)
SNOW = (250, 252, 255)
SNOW_SH = (198, 220, 238)
RED = (205, 45, 52)
RED_D = (150, 28, 38)
ORANGE = (240, 120, 28)
BROWN = (96, 58, 34)
WOOD = (146, 92, 54)
CREAM = (250, 238, 214)
GOLD = (244, 183, 64)


def cafe_backdrop():
    # One warm lamp over the queue; the rest of the wall stays clean so
    # the white snowman pops against the teal.
    x = 168
    line(x, 0, x, 84, 6, INK, 0.85)
    polygon([(x - 54, 134), (x + 54, 134), (x + 27, 82), (x - 27, 82)], GOLD)
    circle(x, 142, 17, (255, 236, 175))
    ellipse(x, 154, 92, 30, (255, 214, 130), 0.13)
    # Wall clock: he has been waiting a while. Hands near the hour.
    circle(512, 178, 62, CREAM)
    arc(512, 178, 62, 0, math.tau, 10, BROWN)
    for k in range(12):
        a = k * math.tau / 12
        line(512 + 46 * math.cos(a), 178 + 46 * math.sin(a),
             512 + 54 * math.cos(a), 178 + 54 * math.sin(a), 5, INK, 0.75)
    line(512, 178, 512, 134, 8, INK)
    line(512, 178, 542, 192, 8, INK)
    circle(512, 178, 7, RED)
    # Menu board, top right: chalk lines and price dots, no words needed.
    rounded_rect(700, 84, 982, 300, 18, (30, 42, 46))
    rounded_rect(716, 100, 966, 284, 12, (44, 62, 64))
    for i, wd in enumerate((132, 172, 104)):
        y = 134 + i * 52
        rounded_rect(742, y, 742 + wd, y + 15, 7, CREAM, 0.85)
        circle(928, y + 7, 8, GOLD, 0.9)


def draw_cup(cx, cy, scale=1.0, steam=True):
    """Takeaway coffee cup centred at (cx, cy); cy is the lid line."""
    w, h = 92 * scale, 128 * scale
    # steam curls
    if steam:
        # Gentle parallel S-curls rising off the lid, never crossing.
        for dx, ph in ((-28, 0.0), (2, 1.1), (30, 2.2)):
            pts = []
            for s in range(31):
                t = s / 30
                pts.append((cx + (dx + 11 * math.sin(ph + t * 4.4)) * scale,
                            cy - 30 * scale - t * 96 * scale))
            polyline(pts, 8 * scale, (255, 255, 255), 0.62)
    polygon([(cx - w / 2, cy), (cx + w / 2, cy),
             (cx + w * 0.36, cy + h), (cx - w * 0.36, cy + h)], CREAM)
    polygon([(cx + w * 0.14, cy), (cx + w / 2, cy),
             (cx + w * 0.36, cy + h), (cx + w * 0.10, cy + h)], (232, 214, 184))
    # sleeve with a bean
    polygon([(cx - w * 0.465, cy + h * 0.34), (cx + w * 0.465, cy + h * 0.34),
             (cx + w * 0.425, cy + h * 0.72), (cx - w * 0.425, cy + h * 0.72)], (168, 104, 58))
    ellipse(cx, cy + h * 0.53, 15 * scale, 20 * scale, (92, 52, 28))
    arc(cx, cy + h * 0.53, 13 * scale, -1.2, 1.2, 4 * scale, CREAM, 0.9)
    rounded_rect(cx - w * 0.56, cy - 20 * scale, cx + w * 0.56, cy + 4 * scale,
                 9 * scale, BROWN)


def counter():
    ellipse(850, 918, 230, 30, (0, 0, 0), 0.28)
    rounded_rect(688, 586, 1024, 912, 10, WOOD)
    for x in range(724, 1010, 72):
        rect(x, 640, x + 6, 884, BROWN, 0.55)
    rounded_rect(664, 556, 1024, 606, 14, (196, 138, 86))
    rect(664, 594, 1024, 606, BROWN, 0.7)
    # The prize: a big steaming cup waiting on the counter.
    ellipse(856, 566, 76, 13, (0, 0, 0), 0.22)
    draw_cup(856, 428, 1.05, steam=True)


def person(cx, ground, scale, coat, skin, hair, holding_cup=False):
    """Simple side-on customer facing right, waiting in the queue."""
    s = scale
    ellipse(cx, ground + 8, 62 * s, 13 * s, (0, 0, 0), 0.28)
    # legs + shoes
    line(cx - 16 * s, ground - 118 * s, cx - 20 * s, ground - 6 * s, 26 * s, (44, 48, 64))
    line(cx + 18 * s, ground - 118 * s, cx + 26 * s, ground - 6 * s, 26 * s, (56, 60, 78))
    ellipse(cx - 14 * s, ground - 4 * s, 24 * s, 9 * s, INK)
    ellipse(cx + 34 * s, ground - 4 * s, 24 * s, 9 * s, INK)
    # coat
    polygon([(cx - 52 * s, ground - 128 * s), (cx + 52 * s, ground - 128 * s),
             (cx + 40 * s, ground - 300 * s), (cx - 38 * s, ground - 300 * s)], coat)
    rounded_rect(cx - 52 * s, ground - 150 * s, cx + 52 * s, ground - 122 * s, 12 * s, coat)
    # arm reaching forward, a shade darker than the coat so it reads
    sleeve = lerp(coat, (0, 0, 0), 0.28)
    if holding_cup:
        line(cx + 28 * s, ground - 274 * s, cx + 74 * s, ground - 222 * s, 25 * s, sleeve)
        circle(cx + 78 * s, ground - 218 * s, 14 * s, skin)
        draw_cup(cx + 92 * s, ground - 270 * s, 0.52 * s, steam=True)
    else:
        line(cx + 28 * s, ground - 274 * s, cx + 62 * s, ground - 200 * s, 25 * s, sleeve)
        circle(cx + 64 * s, ground - 194 * s, 14 * s, skin)
    # head, hair, one patient eye looking right
    circle(cx + 4 * s, ground - 356 * s, 46 * s, skin)
    arc(cx + 2 * s, ground - 362 * s, 45 * s, math.pi * 0.95, math.pi * 2.05, 26 * s, hair)
    circle(cx + 30 * s, ground - 356 * s, 6 * s, INK)
    arc(cx + 26 * s, ground - 336 * s, 13 * s, 0.25, 1.65, 5 * s, INK, 0.8)


def snowman():
    cx, ground = 252, 918
    # melt puddle + drip trail: he is already losing the fight
    ellipse(cx + 6, ground + 16, 168, 34, (150, 205, 235), 0.85)
    ellipse(cx - 20, ground + 10, 110, 22, (196, 232, 250), 0.9)
    ellipse(cx + 150, ground + 24, 52, 13, (150, 205, 235), 0.7)
    ellipse(cx + 218, ground + 30, 30, 9, (150, 205, 235), 0.55)
    ellipse(cx - 196, ground + 26, 44, 11, (150, 205, 235), 0.55)
    ellipse(cx - 238, ground + 38, 26, 8, (150, 205, 235), 0.4)
    # body: three spheres, shaded on the right
    for cy, r in ((800, 128), (622, 102), (462, 80)):
        circle(cx, cy, r, SNOW)
        ellipse(cx + r * 0.72, cy + r * 0.24, r * 0.46, r * 0.78, SNOW_SH, 0.26)
        circle(cx - r * 0.30, cy - r * 0.34, r * 0.52, (255, 255, 255), 0.9)
    # coal buttons
    for cy in (600, 658, 772, 834):
        circle(cx + 8, cy, 11, INK)
    # stick arms: left arm politely raised, right arm clutching his coin
    # close to his belly so it never pokes the customer ahead
    line(cx - 88, 612, cx - 196, 520, 15, BROWN)
    line(cx - 196, 520, cx - 228, 472, 10, BROWN)
    line(cx - 196, 520, cx - 150, 478, 10, BROWN)
    line(cx + 90, 620, cx + 136, 672, 15, BROWN)
    line(cx + 136, 672, cx + 164, 644, 10, BROWN)
    line(cx + 136, 672, cx + 170, 696, 10, BROWN)
    circle(cx + 156, 670, 23, GOLD)
    circle(cx + 156, 670, 15, (255, 214, 110))
    # scarf: a hanging tail down his left side, then the wrap
    polygon([(cx - 84, 552), (cx - 138, 572), (cx - 128, 724),
             (cx - 72, 706), (cx - 66, 580)], RED)
    polygon([(cx - 84, 552), (cx - 108, 566), (cx - 102, 714),
             (cx - 72, 706), (cx - 66, 580)], RED_D, 0.55)
    for i in range(3):
        line(cx - 122 + i * 22, 718 - i * 5, cx - 124 + i * 22, 750 - i * 5, 8, RED)
    ellipse(cx, 556, 94, 30, RED_D)
    ellipse(cx, 547, 94, 28, RED)
    ellipse(cx - 18, 538, 62, 16, (226, 64, 70), 0.8)
    # tilted top hat, drawn before the face so brows stay visible
    polygon([(cx - 64, 394), (cx + 56, 372), (cx + 42, 260), (cx - 48, 280)], INK)
    polygon([(cx - 62, 374), (cx + 52, 353), (cx + 54, 378), (cx - 60, 399)], RED)
    ellipse(cx - 4, 392, 106, 19, INK)
    # face: white eyes with pupils slid hard right toward the coffee,
    # raised worried brows, tiny "o" mouth
    for ex in (cx + 24, cx + 64):
        ellipse(ex, 452, 17, 20, (255, 255, 255))
        arc(ex, 452, 18, 0, math.tau, 4, SNOW_SH, 0.9)
        circle(ex + 8, 452, 8, INK)
        circle(ex + 11, 448, 3, (255, 255, 255))
    line(cx + 4, 424, cx + 40, 412, 9, INK)
    line(cx + 50, 412, cx + 86, 424, 9, INK)
    # carrot nose pointing at the prize
    polygon([(cx + 34, 468), (cx + 170, 492), (cx + 30, 496)], ORANGE)
    line(cx + 76, 476, cx + 80, 490, 5, (196, 88, 18), 0.8)
    line(cx + 114, 483, cx + 116, 494, 5, (196, 88, 18), 0.8)
    ellipse(cx + 14, 510, 10, 13, INK)
    ellipse(cx - 54, 494, 22, 13, (250, 160, 160), 0.75)
    # melt drips sliding off the right side of his head, toward the heat
    ellipse(cx + 76, 506, 9, 18, (170, 218, 245))
    circle(cx + 76, 532, 7, (170, 218, 245))
    ellipse(cx + 58, 528, 7, 13, (170, 218, 245), 0.85)


def queue_marks():
    # dotted path on the floor showing the line's route to the counter
    for i in range(9):
        x = 120 + i * 74
        ellipse(x, 962 - i * 4, 20, 7, CREAM, 0.35)


def render():
    background()
    cafe_backdrop()
    queue_marks()
    counter()
    # the line ahead of him: two ordinary customers, nearer the counter
    person(596, 884, 0.94, (70, 110, 170), (244, 196, 160), (52, 36, 26), holding_cup=True)
    person(468, 900, 1.0, (150, 84, 140), (214, 152, 112), (24, 22, 26))
    snowman()


def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    render()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
