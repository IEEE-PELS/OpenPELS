#!/usr/bin/env python3
"""Shortcut launcher for the Xfly6S / Xfly8S / C3L comparison GUI."""

from __future__ import annotations

import runpy
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent
GUI_SCRIPT = (
    REPO_ROOT
    / "library"
    / "ngspice"
    / "studies"
    / "xfly6s_xfly8s_c3l_scaled_comparison"
    / "gui"
    / "xfly_compare_gui.py"
)


def main() -> None:
    default_args = ["--auto-port", "--open"]
    sys.argv = [str(GUI_SCRIPT), *default_args, *sys.argv[1:]]
    runpy.run_path(str(GUI_SCRIPT), run_name="__main__")


if __name__ == "__main__":
    main()
