#!/usr/bin/env python3
"""Draw the Cutest Puppy.

A pure Python (standard library only) program that draws one cute puppy
and writes it as a PNG to /output/entry.png.

The picture is a front-facing cartoon puppy: a big golden head with long
floppy ears, huge dark eyes with bright highlights, a cream muzzle, a
little heart-shaped nose, a tiny pink tongue, blush cheeks, a red collar
with a gold tag, and two small front paws. Everything is drawn with code
(circles, ellipses, polygons and arcs) on a 2x supersampled canvas, then
downsampled for smooth edges.

Deterministic: no randomness, no clock, no network, no files read.
The same input always produces the same PNG bytes.
"""

import math
import os
import struct
import zlib

OUT_PATH = "/output/entry.png"

# Logical canvas is 1024 x 1024; drawing happens at 2x and is downsampled
# to 1024 x 1024 for anti-aliased edges.
LOGICAL = 1024
SS = 2
W = LOGICAL * SS

# ---------------------------------------------------------------- palette
BG_TOP = (255, 243, 222)
BG_BOTTOM = (255, 227, 188)
BACKDROP = (255, 219, 165)
BACKDROP_INNER = (255, 208, 145)
SHADOW = (120, 70, 30)
EAR_OUTLINE = (110, 68, 34)
EAR = (138, 90, 51)
EAR_INNER = (178, 126, 80)
HEAD_OUTLINE = (214, 144, 60)
HEAD = (242, 178, 92)
MUZZLE_OUTLINE = (228, 160, 88)
MUZZLE = (255, 243, 220)
CHEST = (255, 243, 220)
EYE = (58, 36, 21)
WHITE = (255, 255, 255)
NOSE = (46, 27, 14)
MOUTH = (96, 58, 30)
TONGUE = (244, 130, 150)
BLUSH = (244, 150, 150)
COLLAR = (214, 69, 65)
TAG = (245, 190, 60)
PAW_LINE = (190, 130, 70)
HEART = (244, 170, 180)
SPARKLE = (255, 220, 120)
PAWPRINT = (150, 100, 55)


def _clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class Canvas:
    """An RGB framebuffer with simple shape rasterizers."""

    def __init__(self):
        self.buf = bytearray(W * W * 3)

    def _hspan(self, y, x0, x1, color):
        """Fill one horizontal run on row y (internal pixels)."""
        if y < 0 or y >= W:
            return
        x0 = _clamp(x0, 0, W - 1)
        x1 = _clamp(x1, 0, W - 1)
        if x1 < x0:
            return
        n = x1 - x0 + 1
        base = (y * W + x0) * 3
        self.buf[base:base + n * 3] = bytes(color) * n

    def fill_rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            self._hspan(yy, x, x + w - 1, color)

    def fill_ellipse(self, cx, cy, rx, ry, color):
        """Filled ellipse, centre/radii in logical coordinates."""
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        if rx <= 0 or ry <= 0:
            return
        for y in range(int(cy - ry), int(cy + ry) + 1):
            dy = (y - cy) / ry
            rest = 1.0 - dy * dy
            if rest < 0:
                continue
            dx = rx * math.sqrt(rest)
            self._hspan(y, int(math.ceil(cx - dx)), int(math.floor(cx + dx)),
                        color)

    def fill_circle(self, cx, cy, r, color):
        self.fill_ellipse(cx, cy, r, r, color)

    def fill_ellipse_alpha(self, cx, cy, rx, ry, color, alpha):
        """Filled ellipse blended over the canvas (alpha 0..1)."""
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        if rx <= 0 or ry <= 0:
            return
        inv = 1.0 - alpha
        for y in range(int(cy - ry), int(cy + ry) + 1):
            if y < 0 or y >= W:
                continue
            dy = (y - cy) / ry
            rest = 1.0 - dy * dy
            if rest < 0:
                continue
            dx = rx * math.sqrt(rest)
            x0 = _clamp(int(math.ceil(cx - dx)), 0, W - 1)
            x1 = _clamp(int(math.floor(cx + dx)), 0, W - 1)
            base = y * W * 3
            for x in range(x0, x1 + 1):
                i = base + x * 3
                self.buf[i] = int(color[0] * alpha + self.buf[i] * inv)
                self.buf[i + 1] = int(color[1] * alpha + self.buf[i + 1] * inv)
                self.buf[i + 2] = int(color[2] * alpha + self.buf[i + 2] * inv)

    def fill_polygon(self, pts, color):
        """Scanline fill of a polygon; points in logical coordinates."""
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        ymin = max(0, int(min(ys)))
        ymax = min(W - 1, int(max(ys)))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._hspan(y, int(math.ceil(xs[i])),
                            int(math.floor(xs[i + 1])), color)

    def stamp(self, cx, cy, r, color):
        """A small filled circle, used to draw thick lines and dots."""
        self.fill_circle(cx, cy, r, color)

    def polyline(self, pts, width, color):
        """Thick polyline drawn by stamping circles along the path."""
        step = max(1.0, width * 0.4)
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            length = math.hypot(x2 - x1, y2 - y1)
            n = max(1, int(length / step))
            for i in range(n + 1):
                t = i / n
                self.stamp(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                           width / 2.0, color)

    def arc(self, cx, cy, r, a0, a1, width, color):
        """Thick arc; angles in degrees, 0 = east, positive = clockwise
        (screen coordinates, y grows downwards)."""
        pts = []
        steps = max(8, int(abs(a1 - a0) / 3))
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.polyline(pts, width, color)

    def vertical_gradient(self, top, bottom):
        for y in range(W):
            t = y / (W - 1)
            c = (int(top[0] + (bottom[0] - top[0]) * t),
                 int(top[1] + (bottom[1] - top[1]) * t),
                 int(top[2] + (bottom[2] - top[2]) * t))
            self._hspan(y, 0, W - 1, c)


def ellipse_poly(cx, cy, rx, ry, rot_deg, n=56):
    """Outline points of a rotated ellipse (logical coordinates)."""
    rot = math.radians(rot_deg)
    cr, sr = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        x = rx * math.cos(t)
        y = ry * math.sin(t)
        pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return pts


def scale_poly(pts, cx, cy, factor):
    return [(cx + (x - cx) * factor, cy + (y - cy) * factor)
            for x, y in pts]


def heart_poly(cx, cy, size):
    """A simple heart shape centred at (cx, cy)."""
    pts = []
    for i in range(48):
        t = 2.0 * math.pi * i / 48
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 16.0, cy - y * size / 16.0))
    return pts


def draw_puppy(c):
    # ---- background: warm cream gradient and a soft peach sun disc
    c.vertical_gradient(BG_TOP, BG_BOTTOM)
    c.fill_circle(512, 470, 410, BACKDROP)
    c.fill_circle(512, 470, 360, BACKDROP_INNER)

    # ---- floating hearts and sparkles for charm
    for hx, hy, hs in ((150, 150, 30), (884, 128, 36), (912, 330, 24)):
        c.fill_polygon(heart_poly(hx, hy, hs), HEART)
    for sx, sy, sr in ((176, 318, 20), (856, 268, 16), (908, 560, 18)):
        c.fill_polygon([(sx, sy - sr), (sx + sr * 0.32, sy - sr * 0.32),
                        (sx + sr, sy), (sx + sr * 0.32, sy + sr * 0.32),
                        (sx, sy + sr), (sx - sr * 0.32, sy + sr * 0.32),
                        (sx - sr, sy), (sx - sr * 0.32, sy - sr * 0.32)],
                       SPARKLE)

    # ---- soft ground shadow
    for k in range(5, 0, -1):
        c.fill_ellipse_alpha(512, 908, 250 + k * 8, 38 + k * 2,
                             SHADOW, 0.035)

    # ---- floppy ears (behind the head)
    for cx, rot in ((252, 20), (772, -20)):
        ear = ellipse_poly(cx, 480, 102, 205, rot)
        c.fill_polygon(scale_poly(ear, cx, 480, 1.07), EAR_OUTLINE)
        c.fill_polygon(ear, EAR)
        c.fill_polygon(scale_poly(ear, cx, 500, 0.55), EAR_INNER)

    # ---- sitting body and cream chest
    c.fill_ellipse(512, 905, 250, 182, HEAD_OUTLINE)
    c.fill_ellipse(512, 905, 242, 174, HEAD)
    c.fill_ellipse(512, 880, 150, 122, CHEST)

    # ---- big head with a little tuft of hair
    c.fill_circle(512, 460, 308, HEAD_OUTLINE)
    c.fill_circle(512, 460, 300, HEAD)
    for tx, ty, tr in ((468, 168, 26), (512, 152, 30), (556, 168, 26)):
        c.fill_circle(tx, ty, tr + 6, HEAD_OUTLINE)
        c.fill_circle(tx, ty, tr, HEAD)

    # ---- cream muzzle
    c.fill_ellipse(512, 592, 184, 122, MUZZLE_OUTLINE)
    c.fill_ellipse(512, 592, 176, 114, MUZZLE)

    # ---- red collar with a gold heart tag (neck band, below the chin)
    c.arc(512, 470, 278, 38, 142, 36, COLLAR)
    c.fill_circle(512, 770, 26, TAG)
    c.fill_circle(512, 770, 20, COLLAR)
    c.fill_polygon(heart_poly(512, 768, 13), TAG)

    # ---- big round eyes with bright highlights
    for ex in (398, 626):
        c.fill_circle(ex, 430, 66, EYE)
        c.fill_circle(ex - 20, 408, 20, WHITE)
        c.fill_circle(ex + 18, 452, 9, WHITE)
    # gentle raised brows
    c.arc(398, 428, 78, 205, 335, 8, MOUTH)
    c.arc(626, 428, 78, 205, 335, 8, MOUTH)

    # ---- blush cheeks
    c.fill_ellipse_alpha(322, 548, 38, 25, BLUSH, 0.5)
    c.fill_ellipse_alpha(702, 548, 38, 25, BLUSH, 0.5)

    # ---- little heart-shaped nose
    c.fill_circle(492, 550, 23, NOSE)
    c.fill_circle(532, 550, 23, NOSE)
    c.fill_polygon([(470, 550), (554, 550), (512, 594)], NOSE)
    c.fill_ellipse(498, 544, 10, 6, (120, 90, 70))

    # ---- tiny pink tongue peeking out
    c.fill_ellipse(512, 656, 32, 26, TONGUE)
    c.polyline([(512, 640), (512, 676)], 5, (200, 90, 110))

    # ---- mouth: a small line down from the nose, then a soft "w"
    c.polyline([(512, 594), (512, 614)], 7, MOUTH)
    c.arc(482, 614, 30, 0, 180, 7, MOUTH)
    c.arc(542, 614, 30, 0, 180, 7, MOUTH)

    # ---- front paws with toe lines
    for px in (390, 634):
        c.fill_ellipse(px, 942, 84, 60, HEAD_OUTLINE)
        c.fill_ellipse(px, 942, 78, 54, HEAD)
        c.arc(px, 930, 34, 250, 290, 6, PAW_LINE)
        c.arc(px, 930, 34, 250, 290, 6, PAW_LINE)
    c.polyline([(372, 918), (372, 952)], 6, PAW_LINE)
    c.polyline([(408, 918), (408, 952)], 6, PAW_LINE)
    c.polyline([(616, 918), (616, 952)], 6, PAW_LINE)
    c.polyline([(652, 918), (652, 952)], 6, PAW_LINE)

    # ---- small paw print in the corner
    c.fill_ellipse_alpha(150, 906, 26, 20, PAWPRINT, 0.4)
    for dx, dy in ((-24, -22), (0, -28), (24, -22)):
        c.fill_circle(150 + dx, 906 + dy, 10, PAWPRINT)


def downsample(src, w2, w1):
    """Box-average a 2x supersampled buffer down to w1 x w1."""
    out = bytearray(w1 * w1 * 3)
    for y in range(w1):
        r0 = (2 * y) * w2 * 3
        r1 = (2 * y + 1) * w2 * 3
        for x in range(w1):
            i0 = r0 + (2 * x) * 3
            j0 = r1 + (2 * x) * 3
            o = (y * w1 + x) * 3
            out[o] = (src[i0] + src[i0 + 3] + src[j0] + src[j0 + 3] + 2) // 4
            out[o + 1] = (src[i0 + 1] + src[i0 + 4] + src[j0 + 1]
                          + src[j0 + 4] + 2) // 4
            out[o + 2] = (src[i0 + 2] + src[i0 + 5] + src[j0 + 2]
                          + src[j0 + 5] + 2) // 4
    return out


def _png_chunk(tag, data):
    chunk = struct.pack(">I", len(data)) + tag + data
    chunk += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return chunk


def write_png(path, buf, w, h):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _png_chunk(b"IHDR",
                       struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    canvas = Canvas()
    draw_puppy(canvas)
    image = downsample(canvas.buf, W, LOGICAL)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    write_png(OUT_PATH, image, LOGICAL, LOGICAL)
    print("wrote %s (%d bytes)" % (OUT_PATH, os.path.getsize(OUT_PATH)))


if __name__ == "__main__":
    main()
