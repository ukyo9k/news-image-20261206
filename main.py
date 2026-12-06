#!/usr/bin/env python3
"""Draw the front page of Sunday 6 December 2026 in one image.

A pure-stdlib Python program: it rasterises a 1024x1024 newspaper poster
with its own hand-drawn 5x7 bitmap font and writes a PNG with zlib, so it
runs with no network and no third-party packages. Run it and it writes
entry.png into $MAKEFUN_OUTPUT_DIR (default /output).

The six stories on the page all happened, or were first reported, on
Sunday 6 December 2026 in some time zone:
  1. Fort Hood: Nidal Hasan executed by firing squad (BBC)
  2. Strait of Hormuz: IRGC says five tankers caught fire (Al Jazeera)
  3. F-16: US investigates whether friendly fire brought it down (WSJ)
  4. Pentagon: Hegseth seeks a $1.5 trillion budget (Reuters)
  5. Reko Diq: mine siege ends, eight hostages dead (SCMP / AP)
  6. The Ashes: day four in Brisbane, England 134-6 (Sky Sports)
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 231)
INK = (24, 26, 34)
NAVY = (18, 30, 58)
NAVY_LT = (36, 56, 92)
GOLD = (198, 158, 38)
GOLD_LT = (232, 196, 94)
CARD = (255, 253, 247)
GREY = (96, 96, 100)
RULE = (178, 170, 148)
RED = (176, 42, 34)
RED_LT = (216, 92, 78)
BLUE = (28, 68, 148)
SKY = (112, 164, 210)
SEA = (24, 92, 110)
TEAL = (18, 110, 110)
GREEN = (34, 122, 72)
GREEN_LT = (120, 178, 120)
ORANGE = (224, 122, 32)
YELLOW = (240, 196, 64)
BROWN = (122, 84, 52)
SAND = (214, 186, 140)
WHITE = (255, 255, 255)
BLACK = (12, 12, 14)
FLAME = (238, 118, 34)

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def fill(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = c


def rect(x, y, w, h, c, t=1):
    fill(x, y, w, t, c)
    fill(x, y + h - t, w, t, c)
    fill(x, y, t, h, c)
    fill(x + w - t, y, t, h, c)


def hline(x, y, w, c, t=1):
    fill(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    fill(x, y, t, h, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(xx, yy, c)


def ring(cx, cy, r, c, t=2):
    for yy in range(cy - r - t, cy + r + t + 1):
        for xx in range(cx - r - t, cx + r + t + 1):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if (r - t) ** 2 <= d2 <= (r + t) ** 2:
                set_px(xx, yy, c)


def triangle(x0, y0, x1, y1, x2, y2, c):
    ymin = min(y0, y1, y2)
    ymax = max(y0, y1, y2)
    for yy in range(ymin, ymax + 1):
        xs = []
        for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2),
                                (x2, y2, x0, y0)):
            if ay == by:
                continue
            if (yy - ay) * (yy - by) <= 0 and ay != by:
                t = (yy - ay) / (by - ay)
                xs.append(ax + t * (bx - ax))
        if len(xs) >= 2:
            a, b = int(min(xs)), int(max(xs))
            for xx in range(a, b + 1):
                set_px(xx, yy, c)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 pixels, "#" on, "." off. Drawn by hand here.
# Lowercase letters sit on the same baseline; descenders use rows 5-6.
GLYPHS = {
    'A': ("..#..", ".#.#.", "#...#", "#...#", "#####", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    'j': (".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#..#", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".#...", "#...."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".#...", "#...."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '&': (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '$': ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    cx = x
    for ch in s:
        g = GLYPHS.get(ch, GLYPHS['?'])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == '#':
                    fill(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def draw_text_centred(cx, y, s, scale, c):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, width_chars):
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        nxt = (cur + ' ' + w).strip()
        if len(nxt) <= width_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_para(x, y, s, scale, c, width_chars, leading=3):
    for i, ln in enumerate(wrap(s, width_chars)):
        draw_text(x, y + i * (7 * scale + leading), ln, scale, c)
    return y + len(wrap(s, width_chars)) * (7 * scale + leading)

# ---------------------------------------------------------------- icons
def icon_tanker(x, y):
    fill(x, y, 110, 110, SKY)
    fill(x, y + 78, 110, 32, SEA)
    # hull
    triangle(x + 8, y + 78, x + 102, y + 78, x + 92, y + 96, BROWN)
    fill(x + 12, y + 78, 86, 18, BROWN)
    # deck containers
    fill(x + 22, y + 62, 18, 16, RED)
    fill(x + 44, y + 62, 18, 16, GOLD)
    fill(x + 66, y + 62, 18, 16, NAVY_LT)
    # funnel
    fill(x + 82, y + 52, 10, 26, INK)
    # flames above the deck
    circle(x + 31, y + 52, 9, FLAME)
    circle(x + 31, y + 44, 6, YELLOW)
    circle(x + 53, y + 56, 7, FLAME)
    circle(x + 53, y + 50, 4, YELLOW)
    # smoke
    circle(x + 86, y + 40, 7, GREY)
    circle(x + 94, y + 30, 9, GREY)
    # waves
    line(x + 4, y + 100, x + 30, y + 100, WHITE)
    line(x + 60, y + 104, x + 92, y + 104, WHITE)


def icon_jet(x, y):
    fill(x, y, 110, 110, SKY)
    circle(x + 78, y + 26, 22, WHITE)
    # fuselage, nose up-right
    triangle(x + 22, y + 84, x + 30, y + 88, x + 88, y + 30, NAVY)
    triangle(x + 22, y + 84, x + 88, y + 30, x + 80, y + 22, NAVY_LT)
    # wings
    triangle(x + 46, y + 66, x + 58, y + 72, x + 40, y + 96, NAVY_LT)
    triangle(x + 62, y + 52, x + 72, y + 58, x + 92, y + 34, NAVY_LT)
    # tail
    triangle(x + 26, y + 80, x + 34, y + 84, x + 18, y + 96, RED)
    # burst at the tail
    circle(x + 18, y + 98, 7, ORANGE)
    circle(x + 12, y + 102, 5, YELLOW)
    # question mark
    draw_text(x + 74, y + 66, "?", 4, RED)


def icon_budget(x, y):
    fill(x, y, 110, 110, CARD)
    # rising bars
    fill(x + 14, y + 70, 20, 28, NAVY_LT)
    fill(x + 42, y + 52, 20, 46, NAVY)
    fill(x + 70, y + 30, 20, 68, GOLD)
    hline(x + 8, y + 98, 94, INK, 3)
    draw_text(x + 72, y + 6, "$", 4, RED)
    draw_text(x + 12, y + 8, "1.5T", 2, INK)


def icon_mine(x, y):
    fill(x, y, 110, 110, SKY)
    # mountain
    triangle(x + 5, y + 100, x + 55, y + 18, x + 105, y + 100, BROWN)
    triangle(x + 55, y + 18, x + 72, y + 52, x + 40, y + 52, WHITE)
    # tunnel mouth
    fill(x + 42, y + 78, 26, 22, BLACK)
    circle(x + 55, y + 78, 13, BLACK)
    # lamp dots
    circle(x + 48, y + 72, 2, YELLOW)
    circle(x + 62, y + 72, 2, YELLOW)
    # ground
    fill(x, y + 100, 110, 10, GREEN_LT)


def icon_cricket(x, y):
    fill(x, y, 56, 56, GREEN)
    fill(x, y + 40, 56, 16, GREEN_LT)
    # bat
    fill(x + 22, y + 8, 6, 30, SAND)
    fill(x + 20, y + 36, 10, 14, SAND)
    rect(x + 20, y + 36, 10, 14, BROWN, 1)
    # ball
    circle(x + 42, y + 42, 6, RED)
    ring(x + 42, y + 42, 6, WHITE, 1)


def draw_flag(x, y, w, h):
    sh = h // 13
    for i in range(13):
        fill(x, y + i * sh, w, sh, RED if i % 2 == 0 else WHITE)
    cw, ch = w * 2 // 5, sh * 7
    fill(x, y, cw, ch, BLUE)
    for r in range(9):
        for c in range(6):
            sx = x + 8 + c * 19 + (9 if r % 2 else 0)
            sy = y + 6 + r * 10
            if sx + 3 <= x + cw - 4:
                fill(sx, sy, 3, 3, WHITE)


# ---------------------------------------------------------------- layout
def card(x, y, w, h, accent):
    fill(x, y, w, h, CARD)
    fill(x, y, w, 5, accent)
    rect(x, y, w, h, INK, 2)


def story_card(x, y, kicker, headline, body, icon, accent):
    card(x, y, 497, 200, accent)
    icon(x + 14, y + 14)
    tx = x + 140
    draw_text(tx, y + 16, kicker, 2, RED)
    draw_para(tx, y + 40, headline, 3, INK, 19, leading=3)
    draw_para(tx, y + 96, body, 2, INK, 28, leading=3)


def build():
    fill(0, 0, W, H, PAPER)
    # nameplate
    fill(0, 0, W, 8, GOLD)
    fill(0, 8, W, 150, NAVY)
    draw_text_centred(W // 2, 30, "THE WORLD IN ONE DAY", 5, WHITE)
    hline(282, 100, 460, GOLD, 3)
    draw_text_centred(W // 2, 114, "SUNDAY 6 DECEMBER 2026", 3, GOLD_LT)

    # ---- lead story: Fort Hood execution
    ly = 170
    fill(10, ly, 1004, 300, CARD)
    rect(10, ly, 1004, 300, INK, 2)
    fill(10, ly, 1004, 5, RED)
    draw_text(30, ly + 22, "FIRING SQUAD", 4, INK)
    draw_text(30, ly + 59, "AT FORT HOOD", 4, INK)
    hline(30, ly + 106, 630, GOLD, 3)
    draw_para(30, ly + 124,
              "The Army executes Nidal Hasan, the major who shot dead "
              "13 soldiers at the same Texas base in 2009. The first "
              "U.S. military execution since 1961.", 2, INK, 55)
    draw_para(30, ly + 208,
              "The execution took place on Saturday in Texas - Sunday "
              "in Asia, where the news broke today.", 2, GREY, 55)
    draw_text(30, ly + 262, "SOURCE: BBC", 2, GREY)
    draw_flag(700, ly + 22, 290, 182)

    # ---- four more stories
    story_card(10, 484, "MIDDLE EAST",
               "FIVE TANKERS ON FIRE IN HORMUZ",
               "Iran's Guard says five oil tankers caught fire in the "
               "Strait of Hormuz. Britain's maritime agency reported "
               "four incidents off the UAE coast.",
               icon_tanker, SEA)
    story_card(517, 484, "THE IRAN WAR",
               "F-16: WAS IT FRIENDLY FIRE?",
               "The U.S. is investigating whether its own fire brought "
               "down the F-16 that crashed near Iran on Friday. The "
               "pilot was rescued by a drone boat.",
               icon_jet, NAVY)
    story_card(10, 698, "WASHINGTON",
               "A $1.5 TRILLION PENTAGON ASK",
               "Defense Secretary Pete Hegseth asked Congress for a "
               "$1.5 trillion military budget, saying missile stocks "
               "are drained by the Iran war.",
               icon_budget, GOLD)
    story_card(517, 698, "PAKISTAN",
               "MINE SIEGE ENDS: 8 HOSTAGES DEAD",
               "Pakistani forces killed all seven gunmen who stormed "
               "Barrick's Reko Diq mine. Eight hostages died, among "
               "them one Australian and two South Africans.",
               icon_mine, BROWN)

    # ---- sport strip: the Ashes, day four, later today
    sy = 912
    fill(10, sy, 1004, 70, CARD)
    rect(10, sy, 1004, 70, INK, 2)
    fill(10, sy, 1004, 5, GREEN)
    icon_cricket(26, sy + 7)
    draw_text(96, sy + 10, "ASHES, DAY FOUR: ENGLAND 134-6, TRAILING BY 43", 3, INK)
    draw_text(96, sy + 42,
              "Australia close on a 2-0 lead as the Test resumes in Brisbane today.",
              2, GREY)

    # ---- footer
    draw_text_centred(W // 2, 988,
                      "All six stories happened, or were first reported, on 6 December 2026.",
                      2, GREY)
    draw_text_centred(W // 2, 1006,
                      "Sources: BBC - Al Jazeera - Wall Street Journal - Reuters - SCMP - Sky Sports",
                      2, GREY)


# ---------------------------------------------------------------- PNG out
def chunk(typ, data):
    return (struct.pack('>I', len(data)) + typ + data +
            struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff))


def write_png(path):
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    png = (b'\x89PNG\r\n\x1a\n' +
           chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) +
           chunk(b'IDAT', zlib.compress(raw, 9)) +
           chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)


def main():
    build()
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(outdir, exist_ok=True)
    write_png(os.path.join(outdir, 'entry.png'))


if __name__ == '__main__':
    main()
