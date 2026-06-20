#!/usr/bin/env python3
"""Draw schematic-style sketches for C3L, Xfly8S, and Xfly6S."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTDIR = ROOT / "plots" / "topology_sketches"
PNG = OUTDIR / "c3l_xfly8s_xfly6s_schematic_sketch.png"
SVG = OUTDIR / "c3l_xfly8s_xfly6s_schematic_sketch.svg"

W, H = 1580, 690
BLACK = "#050505"


def font(size: int, *, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/DejaVuSans.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


TITLE_FONT = font(48, bold=True)
LABEL_FONT = font(34, bold=True)


class Svg:
    def __init__(self) -> None:
        self.parts: list[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
            '<rect width="100%" height="100%" fill="white"/>',
            '<g fill="none" stroke="#050505" stroke-linecap="round" stroke-linejoin="round">',
        ]

    def line(self, pts: list[tuple[float, float]], width: int = 4) -> None:
        data = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.parts.append(f'<polyline points="{data}" stroke-width="{width}"/>')

    def circle(self, x: float, y: float, r: float, width: int = 2) -> None:
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" stroke-width="{width}"/>')

    def dot(self, x: float, y: float, r: float = 6) -> None:
        self.parts.append(f'</g><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#050505"/><g fill="none" stroke="#050505" stroke-linecap="round" stroke-linejoin="round">')

    def poly(self, pts: list[tuple[float, float]], width: int = 3) -> None:
        data = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.parts.append(f'<polygon points="{data}" stroke-width="{width}"/>')

    def text(self, text: str, x: float, y: float, size: int, *, anchor: str = "middle", weight: str = "700") -> None:
        self.parts.append("</g>")
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
            f'font-family="Arial, Helvetica, sans-serif" font-size="{size}" '
            f'font-weight="{weight}" fill="#050505">{text}</text>'
        )
        self.parts.append('<g fill="none" stroke="#050505" stroke-linecap="round" stroke-linejoin="round">')

    def save(self, path: Path) -> None:
        self.parts.append("</g></svg>")
        path.write_text("\n".join(self.parts) + "\n")


class Canvas:
    def __init__(self) -> None:
        self.img = Image.new("RGB", (W, H), "white")
        self.draw = ImageDraw.Draw(self.img)
        self.svg = Svg()

    def line(self, pts: list[tuple[float, float]], width: int = 4) -> None:
        self.draw.line(pts, fill=BLACK, width=width, joint="curve")
        self.svg.line(pts, width)

    def circle(self, x: float, y: float, r: float, width: int = 2) -> None:
        self.draw.ellipse((x - r, y - r, x + r, y + r), outline=BLACK, width=width)
        self.svg.circle(x, y, r, width)

    def dot(self, x: float, y: float, r: float = 6) -> None:
        self.draw.ellipse((x - r, y - r, x + r, y + r), fill=BLACK)
        self.svg.dot(x, y, r)

    def poly(self, pts: list[tuple[float, float]], width: int = 3) -> None:
        self.draw.polygon(pts, outline=BLACK)
        self.draw.line(pts + [pts[0]], fill=BLACK, width=width)
        self.svg.poly(pts, width)

    def text(self, text: str, x: float, y: float, size: int, *, anchor: str = "middle", bold: bool = True) -> None:
        fnt = font(size, bold=bold)
        bbox = self.draw.textbbox((0, 0), text, font=fnt)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        if anchor == "middle":
            px = x - tw / 2
        elif anchor == "end":
            px = x - tw
        else:
            px = x
        self.draw.text((px, y - th / 2), text, fill=BLACK, font=fnt)
        svg_anchor = {"middle": "middle", "end": "end", "start": "start"}[anchor]
        self.svg.text(text, x, y + size * 0.35, size, anchor=svg_anchor)

    def label(self, text: str, x: float, y: float, *, bar: bool = False, anchor: str = "middle") -> None:
        self.text(text, x, y, 34, anchor=anchor, bold=True)
        if bar:
            fnt = LABEL_FONT
            bbox = self.draw.textbbox((0, 0), text, font=fnt)
            tw = bbox[2] - bbox[0]
            if anchor == "middle":
                x0, x1 = x - tw / 2, x + tw / 2
            elif anchor == "end":
                x0, x1 = x - tw, x
            else:
                x0, x1 = x, x + tw
            self.line([(x0 - 2, y - 25), (x1 + 2, y - 25)], 3)

    def save(self) -> None:
        OUTDIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PNG)
        self.svg.save(SVG)


def mos(c: Canvas, x: float, y: float, *, mirror: bool = False) -> None:
    r = 34
    c.circle(x, y, r, 1)
    sx = x + (8 if mirror else -8)
    gx = x - (18 if mirror else -18)
    dx = x - (8 if mirror else 8)
    c.line([(sx, y - 24), (sx, y + 24)], 4)
    c.line([(gx, y - 20), (gx, y + 20)], 3)
    c.line([(gx, y - 12), (sx - (7 if mirror else -7), y - 12)], 3)
    c.line([(gx, y + 12), (sx - (7 if mirror else -7), y + 12)], 3)
    tri = [(dx, y - 12), (dx, y + 12), (dx + (-16 if mirror else 16), y)]
    c.poly(tri, 2)
    c.line([(dx + (-18 if mirror else 18), y - 14), (dx + (-18 if mirror else 18), y + 14)], 3)


def capacitor(c: Canvas, x: float, y1: float, y2: float, *, plate: int = 24) -> None:
    mid = (y1 + y2) / 2
    gap = 11
    c.line([(x, y1), (x, mid - gap)], 4)
    c.line([(x - plate, mid - gap), (x + plate, mid - gap)], 4)
    c.line([(x - plate, mid + gap), (x + plate, mid + gap)], 4)
    c.line([(x, mid + gap), (x, y2)], 4)


def ground(c: Canvas, x: float, y: float) -> None:
    c.line([(x, y), (x, y + 18)], 4)
    c.line([(x - 20, y + 18), (x + 20, y + 18)], 4)
    c.line([(x - 14, y + 27), (x + 14, y + 27)], 4)
    c.line([(x - 8, y + 36), (x + 8, y + 36)], 4)


def coupled_inductor(c: Canvas, cx: float, top: float, bottom: float) -> None:
    left_x = cx - 18
    right_x = cx + 18
    c.line([(left_x, top - 22), (left_x, top)], 4)
    c.line([(right_x, top - 22), (right_x, top)], 4)
    for x in (left_x, right_x):
        pts = []
        turns = 4
        for i in range(90):
            t = i / 89
            y = top + t * (bottom - top)
            pts.append((x + 8 * math.sin(t * turns * math.pi), y))
        c.line(pts, 4)
    c.line([(left_x, bottom), (left_x, bottom + 22)], 4)
    c.line([(right_x, bottom), (right_x, bottom + 22)], 4)
    c.line([(cx, bottom + 22), (cx, bottom + 47)], 4)
    c.line([(left_x, bottom + 22), (right_x, bottom + 22)], 4)
    capacitor(c, cx, bottom + 47, bottom + 96, plate=20)
    ground(c, cx, bottom + 96)
    c.dot(left_x - 18, top + 16, 5)
    c.dot(right_x + 18, bottom - 18, 5)


def stack(c: Canvas, x: float, bus_y: float, nodes: list[float], labels: list[tuple[str, bool]], *, left: bool) -> None:
    c.line([(x, bus_y), (x, nodes[-1])], 4)
    for a, b, label in zip(nodes[:-1], nodes[1:], labels):
        mos(c, x, (a + b) / 2, mirror=not left)
        c.dot(x, b, 6)
        lx = x - 75 if left else x + 75
        c.label(label[0], lx, (a + b) / 2, bar=label[1])
    ground(c, x, nodes[-1])


def draw_c3l(c: Canvas, ox: float) -> None:
    x_l, x_r, cx = ox + 95, ox + 335, ox + 215
    bus_y = 118
    nodes = [118, 218, 312, 406, 505]
    c.text("Coupled", cx, 52, 48)
    c.line([(x_l - 25, bus_y), (x_r + 25, bus_y)], 4)
    stack(c, x_l, bus_y, nodes, [("A", False), ("C", False), ("C", True), ("A", True)], left=True)
    stack(c, x_r, bus_y, nodes, [("B", False), ("D", False), ("D", True), ("B", True)], left=False)
    capacitor(c, x_l + 77, nodes[1], nodes[3])
    c.line([(x_l, nodes[1]), (x_l + 77, nodes[1])], 4)
    c.line([(x_l + 77, nodes[3]), (x_l, nodes[3])], 4)
    capacitor(c, x_r - 77, nodes[1], nodes[3])
    c.line([(x_r, nodes[1]), (x_r - 77, nodes[1])], 4)
    c.line([(x_r - 77, nodes[3]), (x_r, nodes[3])], 4)
    c.line([(x_l, nodes[2]), (cx - 42, nodes[2]), (cx - 42, 368)], 4)
    c.line([(x_r, nodes[2]), (cx + 42, nodes[2]), (cx + 42, 368)], 4)
    coupled_inductor(c, cx, 368, 452)


def draw_xfly8s(c: Canvas, ox: float) -> None:
    x_l, x_r, cx = ox + 95, ox + 335, ox + 215
    out_l, out_r = cx - 72, cx + 72
    bus_y = 116
    nodes = [116, 216, 310, 404, 503]
    c.text("Xfly8S", cx, 50, 52)
    c.line([(x_l - 25, bus_y), (x_r + 25, bus_y)], 4)
    stack(c, x_l, bus_y, nodes, [("A", False), ("C", False), ("C", True), ("B", True)], left=True)
    stack(c, x_r, bus_y, nodes, [("B", False), ("D", False), ("D", True), ("A", True)], left=False)
    cap_l, cap_r = cx - 48, cx + 48
    capacitor(c, cap_l, 250, 304)
    capacitor(c, cap_r, 250, 304)
    c.line([(x_l, nodes[1]), (cap_l, nodes[1]), (cap_l, 250)], 4)
    c.line([(x_r, nodes[1]), (cap_r, nodes[1]), (cap_r, 250)], 4)
    c.line([(x_l, nodes[2]), (out_l, nodes[2]), (out_l, 368)], 4)
    c.line([(x_r, nodes[2]), (out_r, nodes[2]), (out_r, 368)], 4)
    # Lower capacitor plates cross to the opposite lower stack nodes.
    c.line([(cap_l, 304), (cx + 32, 337), (x_r, nodes[3])], 4)
    c.line([(cap_r, 304), (cx - 32, 337), (x_l, nodes[3])], 4)
    coupled_inductor(c, cx, 368, 452)


def draw_xfly6s(c: Canvas, ox: float) -> None:
    x_l, x_r, cx = ox + 90, ox + 330, ox + 210
    bus_y = 150
    nodes = [150, 262, 360, 505]
    c.text("Xfly6S", cx + 25, 68, 48)
    c.line([(x_l - 25, bus_y), (x_r + 25, bus_y)], 4)
    stack(c, x_l, bus_y, nodes, [("A", False), ("B", False), ("B", True)], left=True)
    stack(c, x_r, bus_y, nodes, [("B", False), ("A", False), ("A", True)], left=False)
    cap_l, cap_r = cx - 50, cx + 50
    capacitor(c, cap_l, 274, 326)
    capacitor(c, cap_r, 274, 326)
    c.line([(x_r, nodes[1]), (cap_l, 274)], 4)
    c.line([(cap_l, 326), (x_l, nodes[2])], 4)
    c.line([(x_l, nodes[1]), (cap_r, 274)], 4)
    c.line([(cap_r, 326), (x_r, nodes[2])], 4)
    c.line([(x_l, nodes[2]), (cx - 42, nodes[2]), (cx - 42, 394)], 4)
    c.line([(x_r, nodes[2]), (cx + 42, nodes[2]), (cx + 42, 394)], 4)
    coupled_inductor(c, cx, 394, 470)


def main() -> None:
    c = Canvas()
    draw_c3l(c, 45)
    draw_xfly8s(c, 555)
    draw_xfly6s(c, 1070)
    c.save()
    print(PNG)
    print(SVG)


if __name__ == "__main__":
    main()
