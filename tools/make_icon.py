"""Draws the addon's logo, and the same logo as a short animation for the project pages.

    python tools/make_icon.py [contact-sheet.png]

Writes Icon.tga (128 x 128, for the game's lists), Media/LogoCalm.tga and Media/LogoSpike.tga (the
moving logo in the game), Listing/icon-400.png and Listing/icon-512.png (the project logo), and
Listing/emblem.gif and Listing/emblem.webp (the animation, for the description).

A scope in neutral steel. The trace runs calm, wiped left to right like a heart monitor, then one
frame goes wrong: the trace jumps into a spike and the sweep stalls for a moment, as the game does
in a hitch. A ring goes out from the tip, and a reticle locks on and reads the frame's length. In
the game the trace stays calm, and spikes only when a slow frame has really been logged.

Everything is computed in design units on a 512 square, so one drawing serves every size."""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
LISTING = ROOT / "Listing"
FONT = Path(r"C:\Windows\Fonts\consolab.ttf")

DESIGN = 512.0
BASELINE, TIP = 318.0, (246.0, 104.0)
CALM = [(30, 318), (96, 318), (122, 300), (148, 330), (176, 312), (206, 318), (246, 308), (288, 326),
        (318, 310), (344, 318), (384, 318), (408, 304), (430, 318), (482, 318)]
SPIKE = [(30, 318), (96, 318), (122, 296), (148, 332), (176, 310), (206, 318), TIP, (288, 404),
         (318, 298), (344, 318), (384, 318), (408, 304), (430, 318), (482, 318)]
X0, X1 = 30.0, 482.0

CALM_LIGHT = np.array((150, 214, 255)) / 255
AMBER, RED = np.array((255, 182, 59)) / 255, np.array((255, 72, 56)) / 255
CREAM = np.array((255, 236, 214)) / 255
HOT = np.array((1.0, 0.5, 0.32))

# The loop, in seconds. It starts and ends on the logo itself.
FPS, LENGTH = 25, 5.0
CALM_TIME, SPIKE_START, SPIKE_TIME, HITCH = 1.25, 1.35, 1.45, 0.16
GAP = 26.0  # the blank the sweep keeps ahead of itself
CAP = 8.0  # how far a stroke shows past the sweep, so its round end isn't cut in half
X_START = X0 - GAP - 34  # far enough left that the loop starts on the whole logo
CALM_SPEED = (X1 - X_START) / CALM_TIME
SPIKE_SPEED = (X1 - X_START) / (SPIKE_TIME - HITCH)
T_TIP = SPIKE_START + (TIP[0] - X_START) / SPIKE_SPEED
T_LOCK = T_TIP + 0.30
SPIKE_END = SPIKE_START + SPIKE_TIME
SLOW_MS = 143

# The flipbooks for the game. Logo.lua has the same numbers.
BOOK_SIZE, BOOK_COLUMNS, BOOK_ROWS, BOOK_FRAMES = 64, 8, 4, 32
SPIKE_SECONDS = 3.2


def smooth(a, b, x):
    """0 at a, 1 at b, eased. a may be above b."""
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def head_at(t):
    """Where the sweep is at time t: it keeps going past the right edge, and stalls at the tip."""
    if t < SPIKE_START:
        return X_START + CALM_SPEED * t
    if T_TIP <= t < T_TIP + HITCH:
        return TIP[0]
    moved = t - SPIKE_START - (HITCH if t >= T_TIP else 0)
    return X_START + SPIKE_SPEED * moved


def colour_at(x, y, spike):
    if not spike:
        return CALM_LIGHT
    into = min(smooth(192.0, 210.0, x), smooth(348.0, 326.0, x))
    height = max(0.0, min(1.0, (BASELINE - y) / (BASELINE - TIP[1])))
    return CALM_LIGHT + (AMBER + (RED - AMBER) * height ** 0.8 - CALM_LIGHT) * into


def trace_layers(points, spike, size, width, bloom):
    """A trace as light: its stroke, and that stroke's glow."""
    canvas = size * (2 if size >= 512 else 4)
    k = canvas / DESIGN
    image = Image.new("RGB", (canvas, canvas), (0, 0, 0))
    draw = ImageDraw.Draw(image)
    xs, ys = zip(*points)
    samples = np.arange(X0, X1 + 0.5, 0.5)
    heights = np.interp(samples, xs, ys)

    def stroke(stroke_width, whiten):
        radius = stroke_width * k / 2
        previous = None
        for x, y in zip(samples, heights):
            colour = colour_at(x, y, spike)
            colour = colour + (1 - colour) * whiten
            fill = tuple(int(round(c * 255)) for c in colour)
            at = (x * k, y * k)
            if previous:
                draw.line((previous, at), fill=fill, width=max(1, round(stroke_width * k)))
            draw.ellipse((at[0] - radius, at[1] - radius, at[0] + radius, at[1] + radius), fill=fill)
            previous = at

    stroke(width, 0.0)
    stroke(width * 0.3, 0.5)
    if spike:
        r = width * 0.86 * k
        fill = tuple(int(round(c * 255)) for c in CREAM)
        draw.ellipse((TIP[0] * k - r, TIP[1] * k - r, TIP[0] * k + r, TIP[1] * k + r), fill=fill)
    small = image.resize((size, size), Image.LANCZOS)
    scale = size / DESIGN
    core = np.asarray(small, dtype=np.float32) / 255
    near = np.asarray(small.filter(ImageFilter.GaussianBlur(7 * scale)), dtype=np.float32) / 255
    far = np.asarray(small.filter(ImageFilter.GaussianBlur(24 * scale)), dtype=np.float32) / 255
    # The glow stays off the stroke itself: added on top, it would bleach the stroke's colour to white.
    coverage = core.max(axis=2, keepdims=True)
    glow = (near * 0.55 + far * 0.5) * bloom * (1 - coverage)
    return core, glow


class Scope:
    def __init__(self, size, width=20, bloom=1.0, fine=True):
        self.size = size
        coords = (np.arange(size, dtype=np.float32) + 0.5) * DESIGN / size
        self.x = coords
        self.X, self.Y = np.meshgrid(coords, coords)
        dx, dy = self.X - 256, self.Y - 256
        self.D = np.hypot(dx, dy)
        self.angle = np.arctan2(dy, dx)
        self.aa = DESIGN / size
        self.tip_distance = np.hypot(self.X - TIP[0], self.Y - TIP[1])
        self.alpha = self.inside(255.5)
        self.clip = self.inside(224)[..., None]
        self.base = self.body(fine)
        self.glass = self.highlight()
        core, glow = trace_layers(CALM, False, size, width, bloom)
        self.calm = (core * self.clip, glow * self.clip)
        core, glow = trace_layers(SPIKE, True, size, width, bloom)
        self.spike = (core * self.clip, glow * self.clip)
        self.font = ImageFont.truetype(str(FONT), round(31 * size * 2 / DESIGN))

    def inside(self, radius):
        return np.clip((radius - self.D) / self.aa + 0.5, 0.0, 1.0)

    def body(self, fine):
        """The steel rim and the dark glass, without any light on them."""
        shape = self.D.shape + (3,)
        rgb = np.zeros(shape, dtype=np.float32) + np.array((14, 16, 20), dtype=np.float32) / 255

        def over(mask, colour):
            nonlocal rgb
            rgb = rgb + (colour - rgb) * mask[..., None]

        # Brushed steel: the light turns around the rim instead of sitting in one place.
        shade = 0.5 + 0.2 * np.cos(2 * (self.angle + 0.9)) + 0.05 * np.cos(6 * self.angle + 1.3)
        steel = shade[..., None] * np.array((0.96, 0.99, 1.06), dtype=np.float32)
        over(self.inside(250), steel)
        lit = 0.5 + 0.5 * np.cos(self.angle + 2.2)
        rgb = rgb + (np.exp(-((self.D - 248.5) / 1.6) ** 2) * lit * 0.34)[..., None]
        over(self.inside(235), np.array((13, 15, 19), dtype=np.float32) / 255)
        rgb = rgb + (np.exp(-((self.D - 233) / 1.4) ** 2) * (1 - lit) * 0.2)[..., None]

        t = np.clip(self.D / 228, 0, 1)[..., None] ** 1.6
        inner, outer = np.array((31, 42, 60), dtype=np.float32) / 255, np.array((9, 12, 18), dtype=np.float32) / 255
        over(self.inside(228), inner + (outer - inner) * t)

        # The graticule, faint: it's there to say "measuring", not to be read.
        canvas = self.size * (2 if self.size >= 512 else 4)
        k = canvas / DESIGN
        grid = Image.new("L", (canvas, canvas), 0)
        g = ImageDraw.Draw(grid)
        for at in (104, 180, 332, 408) if fine else (180, 332):
            g.line(((at * k, 20 * k), (at * k, 492 * k)), fill=120, width=max(1, round(3 * k)))
            g.line(((20 * k, at * k), (492 * k, at * k)), fill=120, width=max(1, round(3 * k)))
        g.line(((256 * k, 20 * k), (256 * k, 492 * k)), fill=190, width=max(1, round(4 * k)))
        g.line(((20 * k, 256 * k), (492 * k, 256 * k)), fill=190, width=max(1, round(4 * k)))
        if fine:
            for at in range(28, 492, 19):
                g.line(((at * k, 250 * k), (at * k, 262 * k)), fill=190, width=max(1, round(3 * k)))
                g.line(((250 * k, at * k), (262 * k, at * k)), fill=190, width=max(1, round(3 * k)))
        lines = np.asarray(grid.resize((self.size, self.size), Image.LANCZOS), dtype=np.float32) / 255
        rgb = rgb + (lines * self.inside(226))[..., None] * np.array((62, 82, 110), dtype=np.float32) / 255
        return rgb

    def highlight(self):
        """A soft reflection high on the glass, drawn over the light."""
        ellipse = 1 - ((self.X - 256) / 205) ** 2 - ((self.Y - 120) / 92) ** 2
        return (np.clip(ellipse, 0, 1) ** 1.4 * 0.055)[..., None] * self.clip * np.array((0.85, 0.93, 1.0))

    def render(self, t):
        """One moment of the project pages' loop."""
        calm_phase = t < SPIKE_START
        new, old = (self.calm, self.spike) if calm_phase else (self.spike, self.calm)
        new_level = 0.75 if calm_phase else 0.82 + 0.18 * float(smooth(SPIKE_END, SPIKE_END + 0.5, t))
        old_level = 1.0 if calm_phase else 0.75
        return self.compose(new, old, new_level, old_level, head_at(t), calm_phase, t - T_TIP, self.marks(t))

    def compose(self, new, old, new_level, old_level, head, calm_phase, since, marks=None):
        """The sweep at `head` writing `new` over `old`; `since` is the time since the spike's tip."""
        rgb = self.base.copy()
        behind = np.maximum(head - self.x, 0)
        level = new_level + 0.7 * np.exp(-behind / 70)
        # The stroke wipes on with a sharp edge, its glow with a soft one.
        new_stroke = smooth(head + CAP + 1, head + CAP - 1, self.x) * level
        new_glow = smooth(head + 30, head - 14, self.x) * level
        old_stroke = smooth(head + GAP - 1, head + GAP + 1, self.x) * old_level
        old_glow = smooth(head + GAP - 14, head + GAP + 30, self.x) * old_level
        light = (new[0] * new_stroke[None, :, None] + new[1] * new_glow[None, :, None]
                 + old[0] * old_stroke[None, :, None] + old[1] * old_glow[None, :, None])

        flash = math.exp(-since / 0.28) if since >= 0 else 0.0
        if flash > 0.01:
            light = light + self.spike[1] * smooth(head + 30, head - 14, self.x)[None, :, None] * flash * 1.5
            jolt = int(round(3.5 * flash * math.sin(since * 62) * self.size / DESIGN))
            if jolt:
                light = np.roll(light, jolt, axis=1)
        rgb = rgb + light

        if X0 <= head <= X1:
            points = CALM if calm_phase else SPIKE
            xs, ys = zip(*points)
            y = float(np.interp(head, xs, ys))
            d = np.hypot(self.X - head, self.Y - y)
            spot = np.exp(-(d / 7) ** 2) * 1.2 + np.exp(-(d / 24) ** 2) * 0.42
            colour = colour_at(head, y, not calm_phase)
            rgb = rgb + spot[..., None] * (colour + (1 - colour) * 0.45) * self.clip

        if flash > 0.01:
            flush = np.exp(-(self.tip_distance / 175) ** 2)[..., None]
            rgb = rgb + flush * RED * 0.34 * flash * self.clip
            rim = np.exp(-((self.D - 230) / 7) ** 2)[..., None]
            rgb = rgb + rim * HOT * 0.85 * flash
        if 0 <= since < 0.85:
            u = since / 0.85
            radius = 16 + 285 * (1 - (1 - u) ** 3)
            ring = np.exp(-((self.tip_distance - radius) / (5 + 16 * u)) ** 2) * (1 - u) ** 2
            rgb = rgb + ring[..., None] * HOT * 0.95 * self.clip

        rgb = rgb + self.glass
        rgb = np.clip(rgb, 0, 1)
        if marks is not None:
            a = marks[..., 3:] * self.clip
            rgb = rgb + (marks[..., :3] - rgb) * a
        data = np.dstack((rgb, self.alpha))
        return Image.fromarray((data * 255 + 0.5).astype(np.uint8), "RGBA")

    def marks(self, t):
        """The reticle and the reading, which come once the spike is there."""
        since = t - T_TIP
        if since < 0:
            return None
        fade = float(smooth(LENGTH - 0.08, LENGTH - 0.42, t))
        if fade <= 0:
            return None
        canvas = self.size * 2
        k = canvas / DESIGN
        layer = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)

        ms = 16 + (SLOW_MS - 16) * min(1.0, since / 0.3) ** 0.6
        draw.text((308 * k, 118 * k), f"{ms:3.0f} ms", font=self.font, anchor="lm",
                  fill=(255, 238, 214, int(255 * fade)))

        if t >= T_LOCK:
            run = t - T_LOCK
            u = min(1.0, run / 0.24)
            c = 1.70158  # eases in past the target and back: the reticle snaps on
            eased = 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
            half = 120 + (52 - 120) * eased
            blink = 1.0 if run > 0.6 or int(run / 0.1) % 2 == 0 else 0.3
            fill = (236, 242, 250, int(245 * fade * blink))
            arm, thick = 21 * k, max(1, round(5 * k))
            for sx in (-1, 1):
                for sy in (-1, 1):
                    cx, cy = (TIP[0] + sx * half) * k, (TIP[1] + sy * half) * k
                    draw.line(((cx, cy), (cx - sx * arm, cy)), fill=fill, width=thick)
                    draw.line(((cx, cy), (cx, cy - sy * arm)), fill=fill, width=thick)
        small = layer.resize((self.size, self.size), Image.LANCZOS)
        return np.asarray(small, dtype=np.float32) / 255


def game_flipbooks(path):
    """The logo in the game: two flipbooks the engine plays (Logo.lua must agree on their shape).

    A calm loop, and one spike that starts and ends on the calm trace, so either can follow the
    other. No reticle or reading here: at 20 to 32 pixels they couldn't be read."""
    scope = Scope(512, width=30, bloom=0.55, fine=False)
    calm, spike = scope.calm, scope.spike

    def calm_frame(i):
        head = X_START + (X1 + 220 - X_START) * i / BOOK_FRAMES  # past the edge: the pause between beats
        return scope.compose(calm, calm, 1.0, 1.0, head, True, -1.0)

    speed = (X1 - X_START) / 1.15
    hitch = 0.16
    tip_at = (TIP[0] - X_START) / speed
    wipe_at = tip_at + hitch + 1.0
    wipe_speed = (X1 + 200 - X_START) / (SPIKE_SECONDS - wipe_at)

    def spike_frame(i):
        t = i / BOOK_FRAMES * SPIKE_SECONDS
        if t >= wipe_at:
            return scope.compose(calm, spike, 1.0, 1.0, X_START + wipe_speed * (t - wipe_at), True, t - tip_at)
        if tip_at <= t < tip_at + hitch:
            head = TIP[0]
        else:
            head = X_START + speed * (t - (hitch if t >= tip_at else 0))
        return scope.compose(spike, calm, 1.0, 1.0, head, False, t - tip_at)

    for name, draw in (("LogoCalm", calm_frame), ("LogoSpike", spike_frame)):
        sheet = Image.new("RGBA", (BOOK_COLUMNS * BOOK_SIZE, BOOK_ROWS * BOOK_SIZE), (0, 0, 0, 0))
        for i in range(BOOK_FRAMES):
            frame = draw(i).resize((BOOK_SIZE, BOOK_SIZE), Image.LANCZOS)
            sheet.paste(frame, ((i % BOOK_COLUMNS) * BOOK_SIZE, (i // BOOK_COLUMNS) * BOOK_SIZE))
        sheet.save(path / f"{name}.tga")


def write_gif(frames, path, step=1):
    """One palette for the whole loop, so nothing flickers, and index 255 for clear. `step`: the
    frames are every step-th one of the loop."""
    tip = int(T_TIP * FPS / step)
    picks = frames[::6] + frames[tip:tip + 12 // step:2 // step]  # the flash has the colours the rest of the loop lacks
    size = frames[0].width
    sheet = Image.new("RGB", (size, size * len(picks)))
    for i, frame in enumerate(picks):
        sheet.paste(frame.convert("RGB"), (0, i * size))
    palette = sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    colours = palette.getpalette()[:765]
    colours += [0] * (768 - len(colours))
    out = []
    for frame in frames:
        indexed = frame.convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE)
        pixels = np.array(indexed)
        pixels[np.asarray(frame)[..., 3] < 128] = 255
        image = Image.fromarray(pixels, "P")
        image.putpalette(colours)
        image.info["transparency"] = 255
        out.append(image)
    out[0].save(path, save_all=True, append_images=out[1:], duration=round(1000 * step / FPS), loop=0,
                transparency=255, disposal=1, optimize=False)


def contact_sheet(frames, path):
    times = [0.0, 0.7, 1.7, T_TIP - 0.04, T_TIP + 0.04, T_TIP + 0.2, T_TIP + 0.45, T_LOCK + 0.1,
             T_LOCK + 0.3, 3.4, 4.75, 4.96]
    size = 260
    sheet = Image.new("RGBA", (size * 6, size * 2), (46, 48, 54, 255))
    for i, t in enumerate(times):
        frame = frames[min(len(frames) - 1, int(round(t * FPS)))].resize((size, size), Image.LANCZOS)
        sheet.alpha_composite(frame, ((i % 6) * size, (i // 6) * size))
    sheet.save(path)


def main():
    LISTING.mkdir(exist_ok=True)
    # The game shows this at 20 to 32 pixels, where a thin line would vanish: a thicker stroke, less glow.
    small = Scope(512, width=30, bloom=0.55, fine=False).render(0.0)
    small.resize((128, 128), Image.LANCZOS).save(ROOT / "Icon.tga")
    media = ROOT / "Media"
    media.mkdir(exist_ok=True)
    game_flipbooks(media)
    still = Scope(1024, width=20).render(0.0)
    for size in (400, 512):
        still.resize((size, size), Image.LANCZOS).save(LISTING / f"icon-{size}.png", optimize=True)

    scope = Scope(400, width=20)
    frames = [scope.render(i / FPS) for i in range(int(round(LENGTH * FPS)))]
    write_gif(frames, LISTING / "emblem.gif")
    frames[0].save(LISTING / "emblem.webp", save_all=True, append_images=frames[1:],
                   duration=round(1000 / FPS), loop=0, quality=82, method=4)
    if len(sys.argv) > 1:
        contact_sheet(frames, sys.argv[1])

    # For a logo field with a size limit (one site's thumbnail takes 1024 KB): smaller, half the frames.
    thumb = Scope(256, width=24)
    write_gif([thumb.render(i * 2 / FPS) for i in range(len(frames) // 2)], LISTING / "emblem-thumb.gif", step=2)
    for name in ("emblem.gif", "emblem.webp", "emblem-thumb.gif"):
        print(name, (LISTING / name).stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
