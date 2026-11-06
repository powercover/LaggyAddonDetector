"""Draws the window's small icons into Media/Icons: white shapes on clear, 64 x 64, tinted in the game
to match the text beside them, so they carry no colour of their own.

    python tools/make_icons.py [preview.png]

Laid out on a 64 grid and drawn at 8x. They show at 13 to 16 pixels, so the lines stay thick and each
one is a single plain idea."""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Media" / "Icons"
SIZE = 64
U = 8
LINE = 6.0


class Pen:
    def __init__(self):
        self.image = Image.new("L", (SIZE * U, SIZE * U), 0)
        self.d = ImageDraw.Draw(self.image)

    def line(self, *points, width=LINE, fill=255):
        scaled = [(x * U, y * U) for x, y in points]
        self.d.line(scaled, fill=fill, width=round(width * U))
        r = width * U / 2
        for x, y in scaled:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

    def ring(self, cx, cy, r, width=LINE):
        outer = (r + width / 2) * U
        self.d.ellipse((cx * U - outer, cy * U - outer, cx * U + outer, cy * U + outer), outline=255,
                       width=round(width * U))

    def dot(self, cx, cy, r, fill=255):
        self.d.ellipse(((cx - r) * U, (cy - r) * U, (cx + r) * U, (cy + r) * U), fill=fill)

    def box(self, x0, y0, x1, y1, radius=4.0, width=LINE):
        half = width / 2
        self.d.rounded_rectangle(((x0 - half) * U, (y0 - half) * U, (x1 + half) * U, (y1 + half) * U),
                                 radius=(radius + half) * U, outline=255, width=round(width * U))

    def solid(self, x0, y0, x1, y1, radius=1.5, fill=255):
        self.d.rounded_rectangle((x0 * U, y0 * U, x1 * U, y1 * U), radius=radius * U, fill=fill)

    def arc(self, cx, cy, r, start, end, width=LINE):
        outer = (r + width / 2) * U
        self.d.arc((cx * U - outer, cy * U - outer, cx * U + outer, cy * U + outer), start, end, fill=255,
                   width=round(width * U))
        for angle in (start, end):
            a = math.radians(angle)
            self.dot(cx + r * math.cos(a), cy + r * math.sin(a), width / 2)

    def polygon(self, points, fill=255):
        self.d.polygon([(x * U, y * U) for x, y in points], fill=fill)


def i_list(p):  # the addons: rows of a table
    for y in (15, 32, 49):
        p.dot(11, y, 4.5)
        p.line((23, y), (56, y))


def i_spike(p):  # a slow frame: the logo's trace
    p.line((5, 40), (19, 40), (28, 9), (39, 56), (46, 40), (59, 40))


def i_gear(p):  # settings
    points = []
    for i in range(8):
        a = 2 * math.pi * i / 8
        for offset, r in ((-0.25, 21), (-0.15, 29), (0.15, 29), (0.25, 21)):
            points.append((32 + r * math.cos(a + offset), 32 + r * math.sin(a + offset)))
    p.polygon(points)
    p.dot(32, 32, 10, fill=0)


def i_search(p):
    p.ring(27, 27, 17)
    p.line((40, 40), (56, 56), width=7)


def i_chat(p):  # puts something in chat
    p.box(8, 11, 56, 44, radius=8)
    p.polygon([(18, 42), (32, 42), (15, 59)])
    for x in (21, 32, 43):
        p.dot(x, 27.5, 3.5)


def i_memory(p):  # a memory stick
    p.box(7, 16, 57, 42, radius=3)
    p.solid(15, 24, 27, 34)
    p.solid(37, 24, 49, 34)
    for x in (16, 27, 37, 48):
        p.line((x, 45), (x, 54), width=5)


def i_timer(p):  # measure from now: a stopwatch
    p.ring(32, 37, 21)
    p.line((25, 6), (39, 6))
    p.line((32, 6), (32, 14))
    p.line((32, 37), (32, 25), width=5.5)
    p.line((50, 15), (54, 19), width=5.5)


def i_trash(p):
    p.line((9, 16), (55, 16))
    p.line((24, 15), (25, 7), (39, 7), (40, 15), width=5)
    p.line((15, 17), (18, 57), (46, 57), (49, 17))
    p.line((27, 28), (27, 46), width=5)
    p.line((37, 28), (37, 46), width=5)


def i_power(p):  # turn an addon off or on
    p.arc(32, 35, 22, -52, 232)
    p.line((32, 6), (32, 31))


def i_gauge(p):  # frame rate
    p.arc(32, 41, 25, 165, 375)
    p.line((32, 41), (45, 23), width=5.5)
    p.dot(32, 41, 6)


def i_cpu(p):  # a chip
    p.box(15, 15, 49, 49, radius=3)
    p.solid(25, 25, 39, 39)
    for at in (24, 40):
        p.line((at, 5), (at, 11), width=5)
        p.line((at, 53), (at, 59), width=5)
        p.line((5, at), (11, at), width=5)
        p.line((53, at), (59, at), width=5)


def i_screen(p):  # on-screen stats
    p.box(7, 9, 57, 44, radius=3)
    p.line((32, 47), (32, 55))
    p.line((20, 56), (44, 56))


def i_pin(p):  # the minimap button
    p.arc(32, 24, 17, 150, 390)
    for angle in (30, 150):
        a = math.radians(angle)
        p.line((32 + 17 * math.cos(a), 24 + 17 * math.sin(a)), (32, 58))
    p.dot(32, 24, 6)


def i_window(p):
    p.box(7, 10, 57, 54, radius=3)
    p.line((7, 24), (57, 24))
    p.dot(15, 17, 2.4)
    p.dot(23, 17, 2.4)


def i_wrench(p):  # tools
    p.line((13, 51), (39, 25), width=11)
    p.dot(45, 19, 15)
    d = math.sqrt(0.5)
    ax, ay = d, -d  # along the jaw
    bx, by = d, d  # across it
    centre = (45 + ax * 2, 19 + ay * 2)
    half = 6
    far = 22
    p.polygon([(centre[0] - bx * half, centre[1] - by * half), (centre[0] + bx * half, centre[1] + by * half),
               (centre[0] + bx * half + ax * far, centre[1] + by * half + ay * far),
               (centre[0] - bx * half + ax * far, centre[1] - by * half + ay * far)], fill=0)


def i_info(p):
    p.ring(32, 32, 25)
    p.dot(32, 20, 4.2)
    p.line((32, 31), (32, 45), width=6.5)


ICONS = {
    "List": i_list, "Spike": i_spike, "Gear": i_gear, "Search": i_search, "Chat": i_chat, "Memory": i_memory,
    "Timer": i_timer, "Trash": i_trash, "Power": i_power, "Gauge": i_gauge, "Cpu": i_cpu, "Screen": i_screen,
    "Pin": i_pin, "Window": i_window, "Wrench": i_wrench, "Info": i_info,
}


def build(draw):
    pen = Pen()
    draw(pen)
    alpha = pen.image.resize((SIZE, SIZE), Image.LANCZOS)
    icon = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 0))
    icon.putalpha(alpha)
    return icon


def preview(icons, path):
    """Every icon as big as the file, then at the sizes the game shows it, tinted like the UI's text."""
    columns, sizes = 8, (64, 16, 14)
    cell_w, cell_h = 92, 104
    rows = math.ceil(len(icons) / columns)
    sheet = Image.new("RGBA", (cell_w * columns, cell_h * rows), (24, 25, 28, 255))
    tint = Image.new("RGBA", (SIZE, SIZE), (214, 217, 222, 255))
    for index, icon in enumerate(icons):
        x, y = (index % columns) * cell_w + 14, (index // columns) * cell_h + 8
        tinted = tint.copy()
        tinted.putalpha(icon.getchannel("A"))
        sheet.alpha_composite(tinted, (x, y))
        sheet.alpha_composite(tinted.resize((16, 16), Image.LANCZOS), (x + 4, y + 70))
        sheet.alpha_composite(tinted.resize((14, 14), Image.LANCZOS), (x + 30, y + 71))
    sheet.save(path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    built = []
    for name, draw in ICONS.items():
        icon = build(draw)
        icon.save(OUT / f"{name}.tga")
        built.append(icon)
    if len(sys.argv) > 1:
        preview(built, sys.argv[1])
    print(len(built), "icons written to Media/Icons")


if __name__ == "__main__":
    main()
