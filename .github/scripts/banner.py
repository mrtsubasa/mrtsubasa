import math, random, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
W, H = 1200, 400
N = 64            # frames
DUR = 80          # ms / frame
BG = (11, 10, 30)             # deep night navy
DOT = (40, 44, 92)
SILVER_TOP = (238, 248, 247)  # silver hair highlight
SILVER_BOT = (155, 217, 239)  # icy blue
MAGENTA = (232, 93, 159)
CYAN = (80, 220, 240)
INDIGO = (102, 80, 147)
HUD = (112, 141, 194)
FONT = ImageFont.truetype("/usr/share/fonts/TTF/JetBrainsMonoNL-Medium.ttf", 16)
FONT_B = ImageFont.truetype("/usr/share/fonts/TTF/JetBrainsMonoNL-Medium.ttf", 22)

GLYPHS = {
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
}
TEXT = "TSUBASA"
PX = 16                       # pixel size of title font
GW = 6 * PX + PX // 2         # glyph advance
TW = len(TEXT) * GW - PX
TX = (W - TW) // 2
TY = (H - 7 * PX) // 2 - 10

# timeline (frames)
ASSEMBLE = (0, 20)
HOLD = (20, 46)
GLITCH = (46, 52)
SCATTER = (52, N)

random.seed(999)
pixels = []  # target x, y, row, start x, start y, delay
for i, ch in enumerate(TEXT):
    for gy, line in enumerate(GLYPHS[ch]):
        for gx, p in enumerate(line):
            if p == "#":
                tx, ty = TX + i * GW + gx * PX, TY + gy * PX
                a = random.uniform(0, 2 * math.pi)
                r = random.uniform(350, 800)
                pixels.append((tx, ty, gy, tx + r * math.cos(a), ty + r * math.sin(a) * 0.5, random.uniform(0, 0.45)))
particles = [(random.uniform(0, W), random.uniform(0, H), random.choice((3, 4, 6)), random.choice((1, 2, 3))) for _ in range(40)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ease_out(t):
    return 1 - (1 - t) ** 3


def progress(t, span, delay=0.0):
    p = (t - span[0]) / (span[1] - span[0])
    return max(0.0, min(1.0, (p - delay) / (1 - 0.45)))


def brackets(d, x0, y0, x1, y1, l, col):
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y), (x + sx * l, y)], fill=col, width=2)
        d.line([(x, y), (x, y + sy * l)], fill=col, width=2)


frames = []
for t in range(N):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    # dot grid + rising data particles (one full lap per loop -> seamless)
    for y in range(10, H, 20):
        for x in range(10, W, 20):
            d.point((x, y), fill=DOT)
    for px, py, s, laps in particles:
        y = (py - laps * H * t / N) % H
        d.rectangle([px, y, px + s - 1, y + s - 1], fill=lerp(BG, INDIGO, 0.7))

    # title pixels
    sheen = (t - HOLD[0]) / (HOLD[1] - HOLD[0]) * (TW + 400) - 200
    for tx, ty, gy, sx, sy, delay in pixels:
        col = lerp(SILVER_TOP, SILVER_BOT, gy / 6)
        if t < ASSEMBLE[1]:
            k = ease_out(progress(t, ASSEMBLE, delay))
            x, y = sx + (tx - sx) * k, sy + (ty - sy) * k
            col = lerp(INDIGO, col, k)
        elif t >= SCATTER[0]:
            k = progress(t, SCATTER, 0.45 - delay) ** 2
            x, y = tx + (sx - tx) * k, ty + (sy - ty) * k
            col = lerp(col, INDIGO, k)
        else:
            x, y = tx, ty
            if HOLD[0] <= t < HOLD[1] and abs((tx - TX) + (ty - TY) * 0.6 - sheen) < 40:
                col = (255, 255, 255)
        if GLITCH[0] <= t < GLITCH[1]:
            band = (ty - TY) // (PX * 2)
            off = random.Random(t * 10 + band).choice((-24, -12, 0, 14, 28))
            d.rectangle([x + off - 5, y, x + off - 5 + PX - 3, y + PX - 3], fill=MAGENTA)
            d.rectangle([x + off + 5, y, x + off + 5 + PX - 3, y + PX - 3], fill=CYAN)
            x += off
        d.rectangle([x, y, x + PX - 3, y + PX - 3], fill=col)

    # scan line
    if HOLD[0] <= t < HOLD[1]:
        sx = int((t - HOLD[0]) / (HOLD[1] - HOLD[0]) * W)
        d.line([(sx, 40), (sx, H - 40)], fill=lerp(BG, CYAN, 0.55), width=2)

    # HUD
    brackets(d, 24, 24, W - 25, H - 25, 28, HUD)
    d.text((48, 36), "> silverwolf.exe --target mrtsubasa", font=FONT, fill=HUD)
    d.text((W - 150, 32), "LV.999", font=FONT_B, fill=MAGENTA)
    bar_x, bar_y, bar_w = TX, TY + 7 * PX + 44, TW
    fill = 1.0 if t >= ASSEMBLE[1] else progress(t, ASSEMBLE)
    if t >= SCATTER[0]:
        fill = 1 - progress(t, SCATTER)
    d.rectangle([bar_x, bar_y, bar_x + bar_w, bar_y + 8], outline=lerp(BG, HUD, 0.6))
    d.rectangle([bar_x + 2, bar_y + 2, bar_x + 2 + int((bar_w - 4) * fill), bar_y + 6], fill=CYAN if fill >= 1 else INDIGO)
    if ASSEMBLE[1] <= t < SCATTER[0]:
        status, scol = "ACCESS GRANTED · WELCOME, TRAILBLAZER", MAGENTA if (t // 4) % 2 else SILVER_TOP
    elif t >= SCATTER[0]:
        status, scol = "SESSION RESET...", HUD
    else:
        status, scol = f"DECRYPTING PLAYER DATA  {int(fill * 100):3d}%", HUD
    d.text((bar_x, bar_y + 18), status, font=FONT, fill=scol)

    frames.append(im.quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))

frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=DUR, loop=0, optimize=True, disposal=1)
