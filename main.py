#!/usr/bin/env python3
"""Today's News in One Image: Sunday 6 December 2026.

Draws a newspaper-style front page summing up the world news of
Sunday 6 December 2026 (UTC). No network at runtime: every story is
embedded below, each with its real news source and the date
6 December 2026. Writes one PNG to /output/entry.png.

Pure Python standard library only (os, zlib, struct): the grader
runs this in a bare python:3.13-slim image with no Pillow and no
system fonts, so the PNG encoder, the rasteriser and the bitmap font
are all implemented here.
"""
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (168, 32, 26)
GREY = (90, 86, 78)
RULE = (60, 58, 52)
BLUE = (38, 74, 110)
ORANGE = (214, 110, 30)

# ---- 5x7 bitmap font: char -> 7 rows of 5 ('#' on, '.' off) ----
FONT = {
' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
'!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
'"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
'#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
'$': ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
'%': ("##..#", "##.#.", "....#", "...#.", "..#..", ".#.#.", "#.##."),
'&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
"'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
'(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
'*': (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
'+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
',': (".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
'-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
'.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
'/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
'0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
'1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
'2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
'3': ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
'4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
'5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
'6': ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
'7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
'8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
'9': (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
';': (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
'<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
'=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
'>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
'?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
'@': (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
'C': (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
'G': (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"),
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
'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
'c': (".....", ".....", ".###.", "#....", "#....", "#...#", ".###."),
'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
'g': (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
'j': ("...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."),
'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
'u': (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"),
'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
'w': (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
'y': (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
}

# Normalise fancy punctuation to the ASCII the font covers.
_CLEAN = {
    "\u2014": "-", "\u2013": "-", "\u00b7": "-",
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
}


def clean(s):
    return "".join(_CLEAN.get(ch, ch) for ch in s)


# ---- framebuffer ----
px = bytearray(bytes(PAPER) * (W * H))


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = c[0]
        px[i + 1] = c[1]
        px[i + 2] = c[2]


def fill_rect(x, y, w, h, c):
    x0 = max(0, int(x))
    y0 = max(0, int(y))
    x1 = min(W, int(x + w))
    y1 = min(H, int(y + h))
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        px[i:i + len(row)] = row


def rect_outline(x, y, w, h, c, t=1):
    fill_rect(x, y, w, t, c)
    fill_rect(x, y + h - t, w, t, c)
    fill_rect(x, y, t, h, c)
    fill_rect(x + w - t, y, t, h, c)


def line(x0, y0, x1, y1, c, t=1):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    r = t // 2
    while True:
        fill_rect(x0 - r, y0 - r, t, t, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse(cx, cy, rx, ry, c, y_hi=None):
    cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
    if rx <= 0 or ry <= 0:
        return
    for yy in range(cy - ry, cy + ry + 1):
        if y_hi is not None and yy > y_hi:
            continue
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * (1 - t * t) ** 0.5)
        fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)


def fill_polygon(pts, c):
    pts = [(int(a), int(b)) for a, b in pts]
    ys = [p[1] for p in pts]
    y0, y1 = min(ys), max(ys)
    n = len(pts)
    for yy in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= yy < y2p) or (y2p <= yy < y1p):
                t = (yy - y1p) / (y2p - y1p) if y2p != y1p else 0
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(int(xs[i]), yy, int(xs[i + 1]) - int(xs[i]) + 1, 1, c)


# ---- text ----
def text_width(s, scale):
    return len(clean(s)) * 6 * scale


def draw_text(x, y, s, scale, c):
    x = int(x)
    y = int(y)
    for ch in clean(s):
        g = FONT.get(ch)
        if g is None:
            x += 6 * scale
            continue
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '#':
                    fill_rect(x + col * scale, y + row * scale,
                              scale, scale, c)
        x += 6 * scale
    return x


def draw_text_centred(cx, y, s, scale, c):
    draw_text(cx - text_width(s, scale) // 2, y, s, scale, c)


def draw_text_right(x, y, s, scale, c):
    draw_text(x - text_width(s, scale), y, s, scale, c)


def wrap_text(s, scale, max_w):
    words = clean(s).split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, scale, max_w, leading, c=INK):
    for ln in wrap_text(s, scale, max_w):
        draw_text(x, y, ln, scale, c)
        y += leading
    return y


# ---- card ----
def card(x, y, w, h, kicker, headline, body, source, scene,
         head_scale=3, body_scale=2):
    rect_outline(x, y, w, h, RULE, 1)
    pad = 12
    cx, cy = x + pad, y + pad
    draw_text(cx, cy, kicker.upper(), 2, RED)
    cy += 20
    cy = para(cx, cy, headline, head_scale, w - 2 * pad, head_scale * 7 + 6)
    cy += 4
    cy = para(cx, cy, body, body_scale, w - 2 * pad, body_scale * 7 + 5)
    cy += 6
    sh = y + h - pad - cy - 24
    if sh > 8:
        scene(x + pad, cy, w - 2 * pad, sh)
    draw_text(cx, y + h - 22, source + " - 6 Dec 2026", 2, GREY)


# ---- small drawn scenes (simple, clean, deterministic) ----
def scene_reko(x, y, w, h):
    fill_rect(x, y, w, h, (226, 214, 184))
    fill_polygon([(x, y + h), (x + w * 0.25, y + h * 0.25),
                  (x + w * 0.5, y + h), (x + w * 0.7, y + h * 0.35),
                  (x + w, y + h)], (178, 148, 108))
    for bx in (0.08, 0.30, 0.52):
        fill_rect(x + w * bx, y + h * 0.62, w * 0.16, h * 0.30, (120, 96, 66))
        fill_rect(x + w * (bx + 0.05), y + h * 0.70, w * 0.06, h * 0.10,
                  (247, 243, 232))
    hx, hy = x + w * 0.60, y + h * 0.18
    fill_ellipse(hx + 26, hy + 12, 26, 12, INK)
    line(hx - 40, hy + 4, hx + 92, hy + 4, INK, 4)
    line(hx + 52, hy + 12, hx + 86, hy + 12, INK, 4)
    line(hx + 80, hy + 2, hx + 80, hy + 22, INK, 3)
    line(hx + 12, hy + 24, hx + 6, hy + 52, INK, 3)
    line(hx + 40, hy + 24, hx + 46, hy + 52, INK, 3)
    line(hx + 2, hy + 52, hx + 50, hy + 52, INK, 3)


def scene_tunnel(x, y, w, h):
    fill_rect(x, y, w, h, (40, 38, 36))
    # tunnel arch: top half of three nested ellipses
    fill_ellipse(x + w * 0.5, y + h * 0.615, w * 0.32, h * 0.535,
                 (96, 74, 60), y_hi=int(y + h * 0.615))
    fill_ellipse(x + w * 0.5, y + h * 0.675, w * 0.20, h * 0.375,
                 ORANGE, y_hi=int(y + h * 0.675))
    fill_ellipse(x + w * 0.5, y + h * 0.73, w * 0.12, h * 0.25,
                 (240, 190, 60), y_hi=int(y + h * 0.73))
    fill_polygon([(x + w * 0.30, y + h), (x + w * 0.70, y + h),
                  (x + w * 0.62, y + h * 0.86), (x + w * 0.38, y + h * 0.86)],
                 (70, 68, 64))
    for i in range(3):
        sx = x + w * (0.34 + 0.14 * i)
        fill_ellipse(sx + 11, y + h * 0.06 + 7, 11, 7, (120, 118, 112))


def scene_gaza(x, y, w, h):
    fill_rect(x, y, w, h, (196, 208, 214))
    for i in range(14):
        rx = x + 8 + i * (w - 16) / 14
        line(rx, y + 6, rx - 6, y + 26, (90, 120, 140), 2)
    for i, tx in enumerate((0.06, 0.38, 0.68)):
        fill_polygon([(x + w * tx, y + h * 0.78),
                      (x + w * (tx + 0.14), y + h * 0.42),
                      (x + w * (tx + 0.28), y + h * 0.78)],
                     (232, 228, 214) if i % 2 == 0 else (210, 206, 192))
        line(x + w * tx, y + h * 0.78, x + w * (tx + 0.28), y + h * 0.78,
             INK, 2)
    fill_rect(x, y + h * 0.80, w, h * 0.20, (110, 150, 170))
    line(x + 8, y + h * 0.88, x + w * 0.45, y + h * 0.88, (230, 240, 244), 2)
    line(x + w * 0.55, y + h * 0.93, x + w - 8, y + h * 0.93,
         (230, 240, 244), 2)


def scene_cyprus(x, y, w, h):
    fill_rect(x, y, w, h, (233, 228, 214))
    bx = x + w * 0.30
    by = y + h * 0.42
    bh = h * 0.50
    # ballot paper: a short white slip kept inside the scene, above the box
    pt = y + 2
    ph = max(0, by - 8 - pt)
    if ph >= 4:
        fill_rect(bx + w * 0.15, pt, w * 0.12, ph, (255, 255, 255))
        rect_outline(bx + w * 0.15, pt, w * 0.12, ph, INK, 1)
    # ballot box with lid and slot
    fill_rect(bx, by, w * 0.40, bh, BLUE)
    fill_rect(bx - 6, by - 8, w * 0.40 + 12, 8, (24, 52, 82))
    fill_rect(bx + w * 0.16, by - 8, w * 0.08, 6, INK)
    # white tick on the box
    line(bx + w * 0.08, by + bh * 0.45, bx + w * 0.16, by + bh * 0.65,
         (255, 255, 255), 3)
    line(bx + w * 0.16, by + bh * 0.65, bx + w * 0.32, by + bh * 0.25,
         (255, 255, 255), 3)


def scene_trump(x, y, w, h):
    fill_rect(x, y, w, h, (226, 220, 204))
    for i in range(4):
        cx0 = x + w * (0.08 + 0.22 * i)
        fill_rect(cx0, y + h * 0.18, w * 0.10, h * 0.64, (250, 246, 236))
        rect_outline(cx0, y + h * 0.18, w * 0.10, h * 0.64, INK, 1)
    fill_rect(x + w * 0.04, y + h * 0.10, w * 0.92, h * 0.08, (120, 96, 66))
    fill_rect(x + w * 0.04, y + h * 0.82, w * 0.92, h * 0.08, (120, 96, 66))
    px0 = x + w * 0.42
    fill_polygon([(px0, y + h * 0.62), (px0 + w * 0.16, y + h * 0.62),
                  (px0 + w * 0.12, y + h * 0.98), (px0 + w * 0.04, y + h * 0.98)],
                 (60, 44, 30))
    fill_ellipse(px0 + w * 0.08, y + h * 0.56, w * 0.03, h * 0.06,
                 (232, 200, 160))


def scene_saudi(x, y, w, h):
    fill_rect(x, y, w, h, (24, 42, 66))
    for sx, sy in ((0.12, 0.18), (0.30, 0.10), (0.55, 0.22), (0.78, 0.12),
                   (0.88, 0.30), (0.45, 0.08)):
        fill_ellipse(x + w * sx + 1, y + h * sy + 1, 2, 2, (255, 255, 255))
    cx, cy = x + w * 0.55, y + h * 0.42
    for dx, dy in ((0, -26), (18, -18), (26, 0), (18, 18), (0, 26),
                   (-18, 18), (-26, 0), (-18, -18)):
        line(cx, cy, cx + dx, cy + dy, (240, 190, 60), 3)
    fill_ellipse(cx, cy, 12, 12, (255, 220, 120))
    line(x + w * 0.18, y + h * 0.95, cx - 10, cy + 12, (200, 200, 200), 2)
    for i, bx in enumerate((0.02, 0.16, 0.30, 0.72, 0.86)):
        bh = h * (0.22 + 0.05 * (i % 3))
        fill_rect(x + w * bx, y + h - bh, w * 0.10, bh, (12, 24, 40))


def scene_sarov(x, y, w, h):
    fill_rect(x, y, w, h, (210, 206, 196))
    fill_rect(x + w * 0.06, y + h * 0.45, w * 0.36, h * 0.47, (120, 118, 110))
    fill_rect(x + w * 0.48, y + h * 0.58, w * 0.32, h * 0.34, (96, 94, 88))
    fill_rect(x + w * 0.84, y + h * 0.20, w * 0.08, h * 0.72, (80, 78, 72))
    for i in range(3):
        sx = x + w * (0.80 + 0.03 * i)
        fill_ellipse(sx + 11, y + h * (0.08 + 0.06 * i) + 8, 11, 8,
                     (150, 148, 142))
    for i in range(3):
        fill_rect(x + w * (0.12 + 0.11 * i), y + h * 0.58,
                  w * 0.06, h * 0.12, (247, 243, 232))


# ---- PNG encoder (stdlib only) ----
def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)
    return out


def write_png(path, w, h, buf):
    raw = bytearray()
    for yy in range(h):
        raw.append(0)
        raw += buf[yy * w * 3:(yy + 1) * w * 3]
    comp = zlib.compress(bytes(raw), 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", comp)
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    # ---- masthead ----
    draw_text_centred(W // 2, 18, "THE WORLD TODAY", 8, INK)
    fill_rect(28, 96, W - 56, 3, INK)
    fill_rect(28, 101, W - 56, 1, INK)
    draw_text(28, 108, "SUNDAY, 6 DECEMBER 2026", 2, RED)
    draw_text_right(W - 28, 108, "ONE PAGE - ONE DAY - WORLD NEWS", 2, INK)
    fill_rect(28, 138, W - 56, 1, INK)

    # ---- lead story: Reko Diq (left, wide) ----
    lx, ly, lw, lh = 28, 150, 606, 300
    rect_outline(lx, ly, lw, lh, RULE, 2)
    cy = ly + 12
    draw_text(lx + 14, cy, "LEAD STORY - PAKISTAN", 2, RED)
    cy += 24
    cy = para(lx + 14, cy, "Siege ends at Reko Diq: 1,000 rescued",
              4, lw - 28, 4 * 7 + 6)
    cy += 4
    cy = para(lx + 14, cy,
              "Pakistan's army ended a day-long siege at the Reko Diq "
              "copper-and-gold mine in Balochistan, rescuing more than "
              "1,000 workers. All seven attackers were killed; three "
              "foreign staff, five Pakistanis and one soldier died.",
              2, lw - 28, 2 * 7 + 5)
    cy += 6
    sh = ly + lh - 14 - cy - 24
    if sh > 8:
        scene_reko(lx + 14, cy, lw - 28, sh)
    draw_text(lx + 14, ly + lh - 24, "Dawn / Reuters - 6 Dec 2026", 2, GREY)

    # ---- China tunnel fire (right column, top) ----
    card(650, 150, 346, 300, "China",
         "Tunnel fire kills 26 in Fujian",
         "A truck caught fire in the Jikeng tunnel near Ningde, "
         "trapping a bus behind it. Twenty-two died at the scene "
         "and four later in hospital; five people were detained.",
         "CCTV / Xinhua", scene_tunnel, head_scale=3, body_scale=2)

    # ---- middle row: Gaza (left) + N. Cyprus (right) ----
    card(28, 466, 478, 236, "Middle East",
         "Gaza floods swamp tent camps",
         "Heavy rain flooded camps sheltering about 1.4 million "
         "displaced Palestinians. More than 100,000 tents are "
         "damaged as winter sets in.",
         "Associated Press", scene_gaza, head_scale=3, body_scale=2)
    card(518, 466, 478, 236, "Europe",
         "Northern Cyprus votes today",
         "Voters elect a new 50-seat parliament and local councils "
         "today. Polls run 08:00-18:00; the centre-left CTP leads "
         "the polls ahead of the UBP.",
         "Cyprus News Agency", scene_cyprus, head_scale=3, body_scale=2)

    # ---- bottom row: Trump / Saudi / Sarov ----
    card(28, 718, 312, 252, "United States",
         "Trump at Reagan Library",
         "President Trump defended his foreign policy and called "
         "for $1.5 trillion in military spending.",
         "AP", scene_trump, head_scale=3, body_scale=2)
    card(352, 718, 312, 252, "Middle East",
         "Missile bound for Riyadh shot down",
         "The Saudi-led coalition intercepted a missile heading "
         "for the Saudi capital, officials said.",
         "AFP", scene_saudi, head_scale=3, body_scale=2)
    card(676, 718, 320, 252, "Russia",
         "Blast kills five at Sarov nuclear centre",
         "Five workers died when a powder charge detonated at the "
         "Sarov nuclear research centre. Officials say no "
         "radiation leaked.",
         "AFP", scene_sarov, head_scale=3, body_scale=2)

    # ---- footer ----
    fill_rect(28, 988, W - 56, 1, INK)
    draw_text(28, 994,
              "All stories reported 6 December 2026 - Sources named above",
              2, GREY)
    draw_text_right(W - 28, 994, "THE WORLD TODAY", 2, GREY)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = os.path.join(outdir, "entry.png")
    os.makedirs(outdir, exist_ok=True)
    n = write_png(out, W, H, px)
    print("wrote", out, (W, H), n, "bytes")


if __name__ == "__main__":
    main()
