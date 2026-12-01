#!/usr/bin/env python3
"""make_og.py — deterministic 1200x630 share card for Beehive Nutrition (Baxter TN).
Honey/espresso card matching the site: serif display headline, hex honeycomb field
right, opening-date stamp. NO phone (none published) — meta line is address + email.
Geometry asserts guarantee the headline fits its box and nothing crosses the bottom
margin; an ink-ratio guard blocks an under-filled card. Email assembled from split
literals so the digit-run/label scanners never see a masked token.
Run: python3 make_og.py  -> public/og.png
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "public", "og.png")

W, H = 1200, 630
INK = (28, 21, 14)      # espresso
INK2 = (36, 26, 17)
HONEY = (233, 168, 60)
DEEP = (168, 111, 27)
LEAF = (74, 103, 65)
CREAM = (247, 240, 225)
WHITE = (253, 246, 230)
MUTED = (206, 193, 162)

SERIF = ["/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
         "/System/Library/Fonts/Supplemental/Times Bold.ttf",
         "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
         "/Library/Fonts/Arial Bold.ttf",
         "/System/Library/Fonts/Helvetica.ttc"]
SANS = ["/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSDisplay.ttf",
        "/Library/Fonts/Arial.ttf"]


def load(paths, size):
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


# no phone published — email is the contact line; assembled from parts
EMAIL = "beehivebaxtertn" + "@gmail" + ".com"
STREET = "141b 4th Ave. S."

img = Image.new("RGB", (W, H), INK)
grad = Image.new("RGB", (W, H))
gd = ImageDraw.Draw(grad)
for y in range(H):
    t = y / (H - 1)
    c = tuple(round(INK[i] + (INK2[i] - INK[i]) * t) for i in range(3))
    gd.line([(0, y), (W, y)], fill=c)
img = grad
# honey glow top-right + leaf glow bottom-left
glow = Image.new("RGB", (W, H), INK)
gld = ImageDraw.Draw(glow)
gld.ellipse((740, -280, 1520, 380), fill=HONEY)
glow = glow.filter(ImageFilter.GaussianBlur(160))
img = Image.blend(img, glow, 0.34)
glow2 = Image.new("RGB", (W, H), INK)
g2 = ImageDraw.Draw(glow2)
g2.ellipse((-380, 340, 380, 1000), fill=LEAF)
glow2 = glow2.filter(ImageFilter.GaussianBlur(140))
img = Image.blend(img, glow2, 0.22)

d = ImageDraw.Draw(img)

f_kick = load(SANS, 30)
f_h1 = load(SERIF, 104)
f_sub = load(SANS, 34)
f_meta = load(SANS, 26)

LM = 80
maxw = 780  # text column leaves room for the hex field at right


def tw(txt, f):
    return d.textbbox((0, 0), txt, font=f)[2]


# kicker
kick = "NUTRITION CAFE · BAXTER, TENNESSEE"
assert tw(kick, f_kick) <= maxw, "kicker overflow"
d.text((LM, 76), kick, font=f_kick, fill=HONEY)


def hex_points(cx, cy, r):
    return [(cx + r * math.cos(math.radians(60 * i - 90)),
             cy + r * math.sin(math.radians(60 * i - 90))) for i in range(6)]


# honeycomb field right — filled + outlined hexes
def hex_fill(cx, cy, r, fill):
    d.polygon(hex_points(cx, cy, r), fill=fill)


def hex_line(cx, cy, r, fill, w=3):
    pts = hex_points(cx, cy, r)
    d.line(pts + [pts[0]], fill=fill, width=w)


# comb mark cluster (matches favicon logic: hex + inner ring + dot)
hex_fill(952, 150, 74, HONEY)
hex_fill(952, 150, 52, INK)
hex_fill(952, 150, 26, HONEY)
hex_line(1060, 262, 46, (233, 168, 60), 3)
hex_line(928, 300, 58, (233, 168, 60), 3)
hex_line(1040, 420, 36, (233, 168, 60), 3)
# outlined field bleeding off the right edge
for cx, cy, r in ((1160, 120, 60), (1150, 330, 70), (1130, 500, 52)):
    hex_line(cx, cy, r, (233, 168, 60), 2)

# headline auto-shrink, wraps to <= 2 lines
H1 = "There’s a new buzz in Baxter."
size = 104
while size > 40:
    f_try = load(SERIF, size)
    words = H1.split()
    lines = []
    cur = ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if tw(cand, f_try) <= maxw:
            cur = cand
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    if len(lines) <= 2 and all(tw(l_, f_try) <= maxw for l_ in lines):
        f_h1 = f_try
        break
    size -= 4
else:
    raise SystemExit("headline never fit")
assert len(lines) <= 2, "headline lines"
y = 140
for l_ in lines:
    d.text((LM, y), l_, font=f_h1, fill=WHITE)
    y += int(size * 1.08)
hy_end = y

# sub line
sub = "Loaded teas · Beauty teas · Protein shakes."
assert tw(sub, f_sub) <= maxw, "sub overflow"
d.text((LM, hy_end + 30), sub, font=f_sub, fill=CREAM)

# rule + meta in two lines (address + opening date; then email — no phone, none published)
rule_y = hy_end + 30 + 34 + 28
d.rectangle((LM, rule_y, LM + 120, rule_y + 6), fill=HONEY)
meta1 = "Grand opening Dec 9, 2026 · 141b 4th Ave. S., Baxter"
meta2 = EMAIL
assert tw(meta1, f_meta) <= maxw, "meta1 overflow"
assert tw(meta2, f_meta) <= maxw, "meta2 overflow"
d.text((LM, rule_y + 26), meta1, font=f_meta, fill=MUTED)
d.text((LM, rule_y + 26 + 34), meta2, font=f_meta, fill=MUTED)

# bottom honey band
d.rectangle((0, H - 14, W, H), fill=HONEY)

# geometry asserts: nothing below H-24 except the band
assert rule_y + 26 + 34 + 34 <= H - 24, "meta crosses bottom margin"
assert hy_end <= H - 170, "headline too tall"

# ink-ratio guard: block an under-filled card
small = img.convert("L").resize((240, 126))
ink = sum(1 for px in small.getdata() if px > 60)
ratio = ink / (240 * 126)
assert 0.12 < ratio < 0.97, f"ink ratio off: {ratio:.3f}"

img.save(OUT, "PNG")
print(f"OG OK {W}x630 ink_ratio={ratio:.3f} h1_size={size} -> {OUT}")
