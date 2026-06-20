#!/usr/bin/env python3
"""Generate the Xfly6S/Xfly8S/C3L topology-comparison workflow figure."""

from __future__ import annotations

import os
import textwrap
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("tmp/matplotlib").resolve()))
os.environ.setdefault("XDG_CACHE_HOME", str(Path("tmp").resolve()))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


ROOT = Path(__file__).resolve().parents[1]
OUTDIR = ROOT / "plots" / "workflow"

COLORS = {
    "bg": "#f8fafc",
    "ink": "#0f172a",
    "muted": "#475569",
    "line": "#64748b",
    "source": "#dbeafe",
    "model": "#dcfce7",
    "op": "#fef3c7",
    "evidence": "#fce7f3",
    "xfly6s": "#e0f2fe",
    "xfly8s": "#ede9fe",
    "c3l": "#dcfce7",
    "run": "#e2e8f0",
    "nominal": "#fef9c3",
    "mismatch": "#fee2e2",
}


def wrapped(line: str, width: int) -> list[str]:
    return textwrap.wrap(line, width=width, break_long_words=False, break_on_hyphens=False)


def box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    lines: list[str],
    *,
    face: str,
    edge: str = "#94a3b8",
    title_size: float = 13.0,
    body_size: float = 8.8,
    wrap_width: int = 32,
    radius: float = 0.02,
) -> None:
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.010,rounding_size={radius}",
        linewidth=1.4,
        edgecolor=edge,
        facecolor=face,
        mutation_aspect=1,
    )
    ax.add_patch(patch)
    ax.text(
        x + 0.018,
        y + h - 0.038,
        title,
        ha="left",
        va="top",
        fontsize=title_size,
        fontweight="bold",
        color=COLORS["ink"],
    )

    text_lines: list[str] = []
    for line in lines:
        text_lines.extend(wrapped(line, wrap_width))
    if text_lines:
        body = "\n".join(text_lines)
        ax.text(
            x + 0.018,
            y + h - 0.078,
            body,
            ha="left",
            va="top",
            fontsize=body_size,
            color=COLORS["muted"],
            linespacing=1.27,
        )


def arrow(ax: plt.Axes, start: tuple[float, float], end: tuple[float, float], *, rad: float = 0.0) -> None:
    patch = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>",
        mutation_scale=13,
        linewidth=1.6,
        color=COLORS["line"],
        connectionstyle=f"arc3,rad={rad}",
    )
    ax.add_patch(patch)


def add_label(ax: plt.Axes, x: float, y: float, text: str, *, size: float = 9.0) -> None:
    ax.text(
        x,
        y,
        text,
        ha="center",
        va="center",
        fontsize=size,
        fontweight="bold",
        color=COLORS["line"],
        bbox={
            "boxstyle": "round,pad=0.20,rounding_size=0.08",
            "facecolor": "#ffffff",
            "edgecolor": "#cbd5e1",
            "linewidth": 0.9,
        },
    )


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(14, 6.4), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.945,
        "Xfly6S / Xfly8S / C3L Comparison Flow",
        ha="center",
        va="top",
        fontsize=22,
        fontweight="bold",
        color=COLORS["ink"],
    )
    ax.text(
        0.5,
        0.855,
        "Topology evidence is normalized, simulated, measured, and compared.",
        ha="center",
        va="top",
        fontsize=11.0,
        color=COLORS["muted"],
    )

    steps = [
        (
            0.055,
            "Evidence",
            ["source figures", "timing evidence"],
            COLORS["source"],
        ),
        (
            0.295,
            "Shared Setup",
            ["common targets", "common probes"],
            COLORS["op"],
        ),
        (
            0.535,
            "Run Cases",
            ["nominal", "mismatch"],
            COLORS["run"],
        ),
        (
            0.775,
            "Compare",
            ["summary plots", "measurement files"],
            COLORS["evidence"],
        ),
    ]
    step_w = 0.170
    step_h = 0.190
    step_y = 0.605
    for x, title, lines, color in steps:
        box(
            ax,
            x,
            step_y,
            step_w,
            step_h,
            title,
            lines,
            face=color,
            title_size=13.2,
            body_size=10.0,
            wrap_width=22,
            radius=0.018,
        )
    for idx in range(len(steps) - 1):
        x0 = steps[idx][0] + step_w + 0.010
        x1 = steps[idx + 1][0] - 0.010
        y = step_y + step_h / 2
        arrow(ax, (x0, y), (x1, y))

    ax.text(
        0.5,
        0.515,
        "Topology decks",
        ha="center",
        va="center",
        fontsize=12.5,
        fontweight="bold",
        color=COLORS["line"],
    )

    chips = [
        (0.210, "Xfly6S", [], COLORS["xfly6s"]),
        (0.420, "Xfly8S", [], COLORS["xfly8s"]),
        (0.630, "C3L", [], COLORS["c3l"]),
    ]
    chip_w = 0.155
    chip_h = 0.100
    chip_y = 0.365
    for x, title, lines, color in chips:
        box(
            ax,
            x,
            chip_y,
            chip_w,
            chip_h,
            title,
            lines,
            face=color,
            title_size=13.0,
            body_size=9.8,
            wrap_width=18,
            radius=0.016,
        )

    box(
        ax,
        0.055,
        0.105,
        0.420,
        0.180,
        "Nominal Output",
        [
            "matched case",
            "waveform plots",
            "measurement summary",
        ],
        face=COLORS["nominal"],
        title_size=13.2,
        body_size=9.2,
        wrap_width=48,
        radius=0.018,
    )
    box(
        ax,
        0.525,
        0.105,
        0.400,
        0.180,
        "Mismatch Output",
        [
            "stress case",
            "sharing and drift plots",
            "measurement summary",
        ],
        face=COLORS["mismatch"],
        title_size=13.2,
        body_size=9.2,
        wrap_width=48,
        radius=0.018,
    )

    ax.text(
        0.5,
        0.045,
        "Fixed comparison basis: same targets, load, filter, capacitors, duty, probes, and measurement windows.",
        ha="center",
        va="center",
        fontsize=10.0,
        color=COLORS["muted"],
    )

    svg_path = OUTDIR / "topology_comparison_workflow.svg"
    png_path = OUTDIR / "topology_comparison_workflow.png"
    fig.savefig(svg_path, bbox_inches="tight", facecolor=fig.get_facecolor())
    fig.savefig(png_path, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(svg_path)
    print(png_path)


if __name__ == "__main__":
    main()
