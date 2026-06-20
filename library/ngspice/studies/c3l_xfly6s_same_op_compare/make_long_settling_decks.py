#!/usr/bin/env python3
"""Create lightweight long-settling decks for startup-envelope plots."""

from __future__ import annotations

from pathlib import Path


DECKS = [
    {
        "source": Path("library/ngspice/studies/xfly6s_transient/xfly6s_transient.cir"),
        "dest": Path("library/ngspice/studies/xfly6s_transient/xfly6s_long_settling.cir"),
        "title_from": "* Standalone Xfly6S transient simulation from the screenshot schematic.",
        "title_to": "* Xfly6S long settling transient for flying-capacitor envelope check.",
        "raw_write": "write output/xfly6s_transient/xfly6s_transient.raw\n",
        "wrdata_from": "wrdata output/xfly6s_transient/xfly6s_transient_timeseries.csv time v(vout) v(l_sw) v(r_sw) i(L1) i(Vl2sense) v(g_a) v(g_b) v(g_abar) v(g_bbar)",
        "wrdata_to": "wrdata output/xfly6s_transient/xfly6s_long_settling_timeseries.csv time v(vout) v(cfly1_p) v(l_sw) v(cfly2_p) v(r_sw) i(L1) i(Vl2sense)",
    },
    {
        "source": Path("library/ngspice/studies/xfly8s_transient/xfly8s_transient.cir"),
        "dest": Path("library/ngspice/studies/xfly8s_transient/xfly8s_long_settling.cir"),
        "title_from": "* Standalone Xfly8S transient simulation from compare.png.",
        "title_to": "* Xfly8S long settling transient for flying-capacitor envelope check.",
        "raw_write": "write output/xfly8s_transient/xfly8s_transient.raw\n",
        "wrdata_from": "wrdata output/xfly8s_transient/xfly8s_transient_timeseries.csv time v(vout) v(l_sw) v(r_sw) i(L1) i(Vl2sense) v(g_a) v(g_c) v(g_cbar) v(g_abar) v(g_b) v(g_d) v(g_dbar) v(g_bbar)",
        "wrdata_to": "wrdata output/xfly8s_transient/xfly8s_long_settling_timeseries.csv time v(vout) v(cfly1_p) v(l_bot) v(cfly2_p) v(r_bot) i(L1) i(Vl2sense)",
    },
]


def checked_replace(text: str, old: str, new: str) -> str:
    if old not in text:
        raise ValueError(f"Expected text not found: {old}")
    return text.replace(old, new)


def main() -> None:
    for deck in DECKS:
        text = deck["source"].read_text()
        text = checked_replace(text, deck["title_from"], deck["title_to"])
        text = checked_replace(text, ".tran 10p 2u 0 10p uic", ".tran 50p 20u 0 50p uic")
        text = checked_replace(text, deck["raw_write"], "")
        text = checked_replace(text, deck["wrdata_from"], deck["wrdata_to"])
        text = text.replace("FROM=1.8u TO=2u", "FROM=19.8u TO=20u")
        deck["dest"].write_text(text)
        print(deck["dest"])


if __name__ == "__main__":
    main()
