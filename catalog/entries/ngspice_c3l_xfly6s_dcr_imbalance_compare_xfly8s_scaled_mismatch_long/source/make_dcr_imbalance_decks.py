#!/usr/bin/env python3
"""Create DCR-imbalanced variants of the validated transient decks."""

from __future__ import annotations

from pathlib import Path


OUTDIR = Path("library/ngspice/studies/c3l_xfly6s_dcr_imbalance_compare")
RAWDIR = Path("output/c3l_xfly6s_dcr_imbalance_compare")


DECKS = [
    {
        "source": Path("library/ngspice/studies/xfly6s_transient/xfly6s_transient.cir"),
        "dest": OUTDIR / "xfly6s_dcr_imbalance.cir",
        "title_from": "* Standalone Xfly6S transient simulation from the screenshot schematic.",
        "title_to": "* Xfly6S DCR-imbalance transient: Rl1=20m, Rl2=25m.",
        "raw_from": "output/xfly6s_transient/xfly6s_transient.raw",
        "raw_to": "output/c3l_xfly6s_dcr_imbalance_compare/xfly6s_dcr_imbalance.raw",
        "csv_from": "output/xfly6s_transient/xfly6s_transient_timeseries.csv",
        "csv_to": "output/c3l_xfly6s_dcr_imbalance_compare/xfly6s_dcr_imbalance_timeseries.csv",
    },
    {
        "source": Path("library/ngspice/studies/c3l_transient/c3l_transient.cir"),
        "dest": OUTDIR / "c3l_dcr_imbalance.cir",
        "title_from": "* Standalone C3L transient simulation from the screenshot schematic.",
        "title_to": "* C3L DCR-imbalance transient: Rl1=20m, Rl2=25m.",
        "raw_from": "output/c3l_transient/c3l_transient.raw",
        "raw_to": "output/c3l_xfly6s_dcr_imbalance_compare/c3l_dcr_imbalance.raw",
        "csv_from": "output/c3l_transient/c3l_transient_timeseries.csv",
        "csv_to": "output/c3l_xfly6s_dcr_imbalance_compare/c3l_dcr_imbalance_timeseries.csv",
    },
    {
        "source": Path("library/ngspice/studies/xfly8s_transient/xfly8s_transient.cir"),
        "dest": OUTDIR / "xfly8s_dcr_imbalance.cir",
        "title_from": "* Standalone Xfly8S transient simulation from compare.png.",
        "title_to": "* Xfly8S DCR-imbalance transient: Rl1=20m, Rl2=25m.",
        "raw_from": "output/xfly8s_transient/xfly8s_transient.raw",
        "raw_to": "output/c3l_xfly6s_dcr_imbalance_compare/xfly8s_dcr_imbalance.raw",
        "csv_from": "output/xfly8s_transient/xfly8s_transient_timeseries.csv",
        "csv_to": "output/c3l_xfly6s_dcr_imbalance_compare/xfly8s_dcr_imbalance_timeseries.csv",
    },
]


def checked_replace(text: str, old: str, new: str) -> str:
    if old not in text:
        raise ValueError(f"Expected text not found: {old}")
    return text.replace(old, new)


def replace_first_available(text: str, replacements: list[tuple[str, str]]) -> str:
    for old, new in replacements:
        if old in text:
            return text.replace(old, new)
    expected = ", ".join(old for old, _ in replacements)
    raise ValueError(f"Expected one of these text snippets: {expected}")


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    RAWDIR.mkdir(parents=True, exist_ok=True)

    for deck in DECKS:
        text = deck["source"].read_text()
        text = checked_replace(text, deck["title_from"], deck["title_to"])
        text = checked_replace(
            text,
            ".param LDCR=20m",
            ".param LDCR=20m\n.param LDCR1=20m\n.param LDCR2=25m",
        )
        text = checked_replace(text, "Rl1 l_sw l1_in {LDCR}", "Rl1 l_sw l1_in {LDCR1}")
        text = checked_replace(text, "Rl2 r_sw l2_in {LDCR}", "Rl2 r_sw l2_in {LDCR2}")
        text = replace_first_available(
            text,
            [
                (".tran 5n 1m 0 5n uic", ".tran 5n 2m 0 5n uic"),
                (".tran 10p 2u 0 10p uic", ".tran 10p 2u 0 10p uic"),
            ],
        )
        text = replace_first_available(
            text,
            [
                ("FROM=900u TO=1m", "FROM=1.8m TO=2m"),
                ("FROM=1.8u TO=2u", "FROM=1.8u TO=2u"),
            ],
        )
        text = checked_replace(text, deck["raw_from"], deck["raw_to"])
        text = checked_replace(text, deck["csv_from"], deck["csv_to"])
        deck["dest"].write_text(text)
        print(deck["dest"])


if __name__ == "__main__":
    main()
