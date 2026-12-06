#!/usr/bin/env python3
"""Today's News in One Image: Sunday 6 December 2026.

Draws a newspaper-style front page summing up the world news of
Sunday 6 December 2026 (UTC). No network at runtime: every story is
embedded below, each with its real news source and the date
6 December 2026. Writes one PNG to /output/entry.png.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (168, 32, 26)
GREY = (90, 86, 78)
RULE = (60, 58, 52)
BLUE = (38, 74, 110)
ORANGE = (214, 110, 30)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, color=INK):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def source_line(draw, x, y, source, fnt):
    draw.text((x, y), "Source: %s  ·  6 December 2026" % source,
              font=fnt, fill=GREY)
    return y + 20


def card(draw, x, y, w, h, kicker, headline, body, source, scene,
         head_size=25, body_size=16, head_font=SERIF):
    draw.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    pad = 12
    cx, cy = x + pad, y + pad
    draw.text((cx, cy), kicker.upper(), font=font(SANS_B, 13), fill=RED)
    cy += 20
    cy = para(draw, cx, cy, headline, font(head_font, head_size),
              w - 2 * pad, head_size + 4)
    cy += 4
    cy = para(draw, cx, cy, body, font(SANS, body_size),
              w - 2 * pad, body_size + 5)
    cy += 6
    sh = y + h - pad - cy - 24
    if sh > 8:
        scene(draw, x + pad, cy, w - 2 * pad, sh)
    source_line(draw, cx, y + h - 22, source, font(SANS, 12))


# ---- small drawn scenes (simple, clean, deterministic) ----
def scene_reko(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(226, 214, 184))
    # desert mountains
    draw.polygon([(x, y + h), (x + w * 0.25, y + h * 0.25),
                  (x + w * 0.5, y + h), (x + w * 0.7, y + h * 0.35),
                  (x + w, y + h)], fill=(178, 148, 108))
    # camp buildings
    for i, bx in enumerate([0.08, 0.30, 0.52]):
        draw.rectangle([x + w * bx, y + h * 0.62, x + w * (bx + 0.16),
                        y + h * 0.92], fill=(120, 96, 66))
        draw.rectangle([x + w * (bx + 0.05), y + h * 0.70,
                        x + w * (bx + 0.11), y + h * 0.80], fill=(247, 243, 232))
    # helicopter
    hx, hy = x + w * 0.60, y + h * 0.18
    draw.ellipse([hx, hy, hx + 52, hy + 24], fill=INK)
    draw.line([hx - 40, hy + 4, hx + 92, hy + 4], fill=INK, width=4)
    draw.line([hx + 52, hy + 12, hx + 86, hy + 12], fill=INK, width=4)
    draw.line([hx + 80, hy + 2, hx + 80, hy + 22], fill=INK, width=3)
    draw.line([hx + 12, hy + 24, hx + 6, hy + 52], fill=INK, width=3)
    draw.line([hx + 40, hy + 24, hx + 46, hy + 52], fill=INK, width=3)
    draw.line([hx + 2, hy + 52, hx + 50, hy + 52], fill=INK, width=3)


def scene_tunnel(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(40, 38, 36))
    # tunnel arch with fire glow
    draw.pieslice([x + w * 0.18, y + h * 0.08, x + w * 0.82, y + h * 1.15],
                  180, 360, fill=(96, 74, 60))
    draw.pieslice([x + w * 0.30, y + h * 0.30, x + w * 0.70, y + h * 1.05],
                  180, 360, fill=ORANGE)
    draw.pieslice([x + w * 0.38, y + h * 0.48, x + w * 0.62, y + h * 0.98],
                  180, 360, fill=(240, 190, 60))
    # road
    draw.polygon([(x + w * 0.30, y + h), (x + w * 0.70, y + h),
                  (x + w * 0.62, y + h * 0.86), (x + w * 0.38, y + h * 0.86)],
                 fill=(70, 68, 64))
    # smoke rising from the tunnel mouth
    for i in range(3):
        sx = x + w * (0.34 + 0.14 * i)
        draw.ellipse([sx, y + h * 0.06, sx + 22, y + h * 0.06 + 14],
                     fill=(120, 118, 112))


def scene_gaza(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(196, 208, 214))
    # rain
    for i in range(14):
        rx = x + 8 + i * (w - 16) / 14
        draw.line([rx, y + 6, rx - 6, y + 26], fill=(90, 120, 140), width=2)
    # tents
    for i, tx in enumerate([0.06, 0.38, 0.68]):
        draw.polygon([(x + w * tx, y + h * 0.78),
                      (x + w * (tx + 0.14), y + h * 0.42),
                      (x + w * (tx + 0.28), y + h * 0.78)],
                     fill=(232, 228, 214) if i % 2 == 0 else (210, 206, 192))
        draw.line([x + w * tx, y + h * 0.78, x + w * (tx + 0.28),
                   y + h * 0.78], fill=INK, width=2)
    # flood water
    draw.rectangle([x, y + h * 0.80, x + w, y + h], fill=(110, 150, 170))
    draw.line([x + 8, y + h * 0.88, x + w * 0.45, y + h * 0.88],
              fill=(230, 240, 244), width=2)
    draw.line([x + w * 0.55, y + h * 0.93, x + w - 8, y + h * 0.93],
              fill=(230, 240, 244), width=2)


def scene_cyprus(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(233, 228, 214))
    # ballot box
    bx, by = x + w * 0.30, y + h * 0.30
    draw.rectangle([bx, by, bx + w * 0.40, by + h * 0.52], fill=BLUE)
    draw.rectangle([bx - 6, by - 10, bx + w * 0.40 + 6, by],
                   fill=(24, 52, 82))
    draw.rectangle([bx + w * 0.16, by - 10, bx + w * 0.24, by - 2],
                   fill=(18, 18, 18))
    # ballot paper going in
    draw.rectangle([bx + w * 0.15, by - 38, bx + w * 0.27, by - 6],
                   fill=(255, 255, 255), outline=INK)
    draw.line([bx + w * 0.18, by - 28, bx + w * 0.24, by - 28],
              fill=INK, width=2)
    draw.line([bx + w * 0.18, by - 20, bx + w * 0.24, by - 20],
              fill=INK, width=2)
    # tick on the box
    draw.line([bx + w * 0.08, by + h * 0.30, bx + w * 0.16, by + h * 0.40,
               bx + w * 0.32, by + h * 0.14], fill=(255, 255, 255), width=4)


def scene_trump(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(226, 220, 204))
    # library columns
    for i in range(4):
        cx0 = x + w * (0.08 + 0.22 * i)
        draw.rectangle([cx0, y + h * 0.18, cx0 + w * 0.10, y + h * 0.82],
                       fill=(250, 246, 236), outline=INK)
    draw.rectangle([x + w * 0.04, y + h * 0.10, x + w * 0.96, y + h * 0.18],
                   fill=(120, 96, 66))
    draw.rectangle([x + w * 0.04, y + h * 0.82, x + w * 0.96, y + h * 0.90],
                   fill=(120, 96, 66))
    # podium
    px = x + w * 0.42
    draw.polygon([(px, y + h * 0.62), (px + w * 0.16, y + h * 0.62),
                  (px + w * 0.12, y + h * 0.98), (px + w * 0.04, y + h * 0.98)],
                 fill=(60, 44, 30))
    draw.ellipse([px + w * 0.05, y + h * 0.50, px + w * 0.11, y + h * 0.62],
                 fill=(232, 200, 160))


def scene_saudi(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(24, 42, 66))
    # stars
    for sx, sy in [(0.12, 0.18), (0.30, 0.10), (0.55, 0.22), (0.78, 0.12),
                   (0.88, 0.30), (0.45, 0.08)]:
        draw.ellipse([x + w * sx, y + h * sy, x + w * sx + 3, y + h * sy + 3],
                     fill=(255, 255, 255))
    # interceptor burst
    cx, cy = x + w * 0.55, y + h * 0.42
    for dx, dy in [(0, -26), (18, -18), (26, 0), (18, 18), (0, 26),
                   (-18, 18), (-26, 0), (-18, -18)]:
        draw.line([cx, cy, cx + dx, cy + dy], fill=(240, 190, 60), width=3)
    draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(255, 220, 120))
    # rising missile trail
    draw.line([x + w * 0.18, y + h * 0.95, cx - 10, cy + 12],
              fill=(200, 200, 200), width=2)
    # city skyline
    for i, bx in enumerate([0.02, 0.16, 0.30, 0.72, 0.86]):
        bh = h * (0.22 + 0.05 * (i % 3))
        draw.rectangle([x + w * bx, y + h - bh, x + w * (bx + 0.10), y + h],
                       fill=(12, 24, 40))


def scene_sarov(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(210, 206, 196))
    # industrial blocks
    draw.rectangle([x + w * 0.06, y + h * 0.45, x + w * 0.42, y + h * 0.92],
                   fill=(120, 118, 110))
    draw.rectangle([x + w * 0.48, y + h * 0.58, x + w * 0.80, y + h * 0.92],
                   fill=(96, 94, 88))
    # chimney with smoke
    draw.rectangle([x + w * 0.84, y + h * 0.20, x + w * 0.92, y + h * 0.92],
                   fill=(80, 78, 72))
    for i in range(3):
        sx = x + w * (0.80 + 0.03 * i)
        draw.ellipse([sx, y + h * (0.08 + 0.06 * i), sx + 22,
                      y + h * (0.08 + 0.06 * i) + 16], fill=(150, 148, 142))
    # windows
    for i in range(3):
        draw.rectangle([x + w * (0.12 + 0.11 * i), y + h * 0.58,
                        x + w * (0.18 + 0.11 * i), y + h * 0.70],
                       fill=(247, 243, 232))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.text((W // 2, 18), "THE WORLD TODAY", font=font(SERIF, 62),
           fill=INK, anchor="ma")
    d.line([28, 96, W - 28, 96], fill=INK, width=3)
    d.line([28, 101, W - 28, 101], fill=INK, width=1)
    d.text((28, 108), "SUNDAY, 6 DECEMBER 2026",
           font=font(SANS_B, 20), fill=RED)
    d.text((W - 28, 108), "ONE PAGE · ONE DAY · WORLD NEWS",
           font=font(SANS_B, 20), fill=INK, anchor="ra")
    d.line([28, 138, W - 28, 138], fill=INK, width=1)

    # ---- lead story: Reko Diq (left, wide) ----
    lx, ly, lw, lh = 28, 150, 606, 300
    d.rectangle([lx, ly, lx + lw, ly + lh], outline=RULE, width=2)
    cy = ly + 12
    d.text((lx + 14, cy), "LEAD STORY — PAKISTAN",
           font=font(SANS_B, 14), fill=RED)
    cy += 24
    cy = para(d, lx + 14, cy,
              "Siege ends at Reko Diq: 1,000 rescued",
              font(SERIF, 36), lw - 28, 42)
    cy += 4
    cy = para(d, lx + 14, cy,
              "Pakistan's army ended a day-long siege at the Reko Diq "
              "copper-and-gold mine in Balochistan, rescuing more than "
              "1,000 workers. All seven attackers were killed; three "
              "foreign staff, five Pakistanis and one soldier died.",
              font(SANS, 17), lw - 28, 23)
    cy += 6
    scene_reko(d, lx + 14, cy, lw - 28, ly + lh - 14 - cy - 24)
    source_line(d, lx + 14, ly + lh - 24, "Dawn / Reuters", font(SANS, 12))

    # ---- China tunnel fire (right column, top) ----
    card(d, 650, 150, 346, 300, "China",
         "Tunnel fire kills 26 in Fujian",
         "A truck caught fire in the Jikeng tunnel on the "
         "Shenyang-Haikou expressway near Ningde, trapping a bus "
         "behind it. Twenty-two people died at the scene and four "
         "later in hospital; five people were detained.",
         "CCTV / Xinhua", scene_tunnel, head_size=26, body_size=16)

    # ---- middle row: Gaza (left) + N. Cyprus (right) ----
    card(d, 28, 466, 478, 236, "Middle East",
         "Gaza floods swamp tent camps",
         "Heavy rain has flooded camps sheltering about 1.4 million "
         "displaced Palestinians. More than 100,000 tents are damaged "
         "and aid groups warn of cold and disease as winter sets in.",
         "Associated Press", scene_gaza, head_size=25, body_size=16)
    card(d, 518, 466, 478, 236, "Europe",
         "Northern Cyprus votes today",
         "Voters elect a new 50-seat parliament and local councils "
         "in the day's only national election. Polls run 08:00–18:00; "
         "the centre-left CTP leads the polls ahead of the UBP.",
         "Cyprus News Agency", scene_cyprus, head_size=25, body_size=16)

    # ---- bottom row: Trump / Saudi / Sarov ----
    card(d, 28, 718, 312, 252, "United States",
         "Trump defends record at Reagan Library",
         "President Trump used his Reagan Library address to defend "
         "his second-term foreign policy and called for $1.5 trillion "
         "in military spending.",
         "Associated Press", scene_trump, head_size=22, body_size=15)
    card(d, 352, 718, 312, 252, "Middle East",
         "Missile bound for Riyadh shot down",
         "The Saudi-led coalition intercepted a missile heading for "
         "the Saudi capital, officials said, as regional tensions "
         "stay high around the war in Iran.",
         "Agence France-Presse", scene_saudi, head_size=22, body_size=15)
    card(d, 676, 718, 320, 252, "Russia",
         "Blast kills five at Sarov nuclear centre",
         "Five workers died when a powder charge detonated at the "
         "Sarov nuclear research centre. Officials say no radiation "
         "leaked from the non-nuclear workshop.",
         "Agence France-Presse", scene_sarov, head_size=22, body_size=15)

    # ---- footer ----
    d.line([28, 988, W - 28, 988], fill=INK, width=1)
    d.text((28, 994),
           "All stories reported 6 December 2026 · Sources named on each story",
           font=font(SANS, 12), fill=GREY)
    d.text((W - 28, 994), "THE WORLD TODAY", font=font(SANS_B, 12),
           fill=GREY, anchor="ra")

    out = "/output/entry.png"
    os.makedirs("/output", exist_ok=True)
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
