#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
APP_DIR = REPO / "catalog" / "app"
sys.path.insert(0, str(APP_DIR))

from netlist_reference import main  # noqa: E402


if __name__ == "__main__":
    main()
