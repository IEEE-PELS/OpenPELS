#!/usr/bin/env python3
"""Create zero-flying-cap startup variants of the validated transient decks."""

from __future__ import annotations

from pathlib import Path


OUTDIR = Path("library/ngspice/studies/c3l_xfly6s_zero_start_compare")
RAWDIR = Path("output/c3l_xfly6s_zero_start_compare")


DECKS = [
    {
        "source": Path("library/ngspice/studies/xfly6s_transient/xfly6s_transient.cir"),
        "dest": OUTDIR / "xfly6s_zero_start.cir",
        "title_from": "* Standalone Xfly6S transient simulation from the screenshot schematic.",
        "title_to": "* Xfly6S zero-start transient: Cfly=0 V, L=0 A, Cout=0 V.",
        "raw_from": "output/xfly6s_transient/xfly6s_transient.raw",
        "raw_to": "output/c3l_xfly6s_zero_start_compare/xfly6s_zero_start.raw",
        "csv_from": "output/xfly6s_transient/xfly6s_transient_timeseries.csv",
        "csv_to": "output/c3l_xfly6s_zero_start_compare/xfly6s_zero_start_timeseries.csv",
        "ic_replacements": [
            ("Cfly1 cfly1_p l_sw {CFLY} IC={VHIGH}", "Cfly1 cfly1_p l_sw {CFLY} IC=0"),
            ("Cfly2 cfly2_p r_sw {CFLY} IC={VHIGH}", "Cfly2 cfly2_p r_sw {CFLY} IC=0"),
        ],
    },
    {
        "source": Path("library/ngspice/studies/c3l_transient/c3l_transient.cir"),
        "dest": OUTDIR / "c3l_zero_start.cir",
        "title_from": "* Standalone C3L transient simulation from the screenshot schematic.",
        "title_to": "* C3L zero-start transient: Cfly=0 V, L=0 A, Cout=0 V.",
        "raw_from": "output/c3l_transient/c3l_transient.raw",
        "raw_to": "output/c3l_xfly6s_zero_start_compare/c3l_zero_start.raw",
        "csv_from": "output/c3l_transient/c3l_transient_timeseries.csv",
        "csv_to": "output/c3l_xfly6s_zero_start_compare/c3l_zero_start_timeseries.csv",
        "ic_replacements": [
            ("Cfly_l cfly_l_p l_bot {CFLY} IC={VHIGH}", "Cfly_l cfly_l_p l_bot {CFLY} IC=0"),
            ("Cfly_r cfly_r_p r_bot {CFLY} IC={VHIGH}", "Cfly_r cfly_r_p r_bot {CFLY} IC=0"),
        ],
    },
]


def checked_replace(text: str, old: str, new: str) -> str:
    if old not in text:
        raise ValueError(f"Expected text not found: {old}")
    return text.replace(old, new)


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    RAWDIR.mkdir(parents=True, exist_ok=True)

    for deck in DECKS:
        text = deck["source"].read_text()
        text = checked_replace(text, deck["title_from"], deck["title_to"])
        for old, new in deck["ic_replacements"]:
            text = checked_replace(text, old, new)
        text = checked_replace(
            text,
            "* Startup initial conditions. Flying-cap element ICs precharge both caps to\n"
            "* Vin/2; output and inductor currents start from zero for NMOS convergence.",
            "* Startup initial conditions. Flying-cap element ICs, output voltage, and\n"
            "* inductor currents all start from zero for cold-start comparison.",
        )
        text = checked_replace(text, ".tran 5n 1m 0 5n uic", ".tran 10n 5m 0 10n uic")
        text = checked_replace(text, deck["raw_from"], deck["raw_to"])
        text = checked_replace(text, deck["csv_from"], deck["csv_to"])
        text = checked_replace(text, "FROM=900u TO=1m", "FROM=4.8m TO=5m")
        deck["dest"].write_text(text)
        print(deck["dest"])


if __name__ == "__main__":
    main()
