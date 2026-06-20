#!/usr/bin/env python3
"""Create scaled high-frequency DCR-mismatch long-settling decks."""

from __future__ import annotations

from pathlib import Path


OUTDIR = Path("library/ngspice/studies/c3l_xfly6s_dcr_imbalance_compare")
RAWDIR = Path("output/c3l_xfly6s_dcr_imbalance_compare")

DECKS = [
    {
        "source": Path("library/ngspice/studies/xfly6s_transient/xfly6s_transient.cir"),
        "dest": OUTDIR / "xfly6s_scaled_mismatch_long.cir",
        "title_from": "* Standalone Xfly6S transient simulation from the screenshot schematic.",
        "title_to": "* Xfly6S scaled DCR-mismatch long settling: Rl1=20m, Rl2=25m.",
        "raw_write": "write output/xfly6s_transient/xfly6s_transient.raw\n",
        "wrdata_from": "wrdata output/xfly6s_transient/xfly6s_transient_timeseries.csv time v(vout) v(l_sw) v(r_sw) i(L1) i(Vl2sense) v(g_a) v(g_b) v(g_abar) v(g_bbar)",
        "wrdata_to": "wrdata output/c3l_xfly6s_dcr_imbalance_compare/xfly6s_scaled_mismatch_long_timeseries.csv time v(vout) v(cfly1_p) v(l_sw) v(cfly2_p) v(r_sw) i(L1) i(Vl2sense)",
    },
    {
        "source": Path("library/ngspice/studies/c3l_transient/c3l_transient.cir"),
        "dest": OUTDIR / "c3l_scaled_mismatch_long.cir",
        "title_from": "* Standalone C3L transient simulation from the screenshot schematic.",
        "title_to": "* C3L scaled DCR-mismatch long settling: Rl1=20m, Rl2=25m.",
        "raw_write": "write output/c3l_transient/c3l_transient.raw\n",
        "wrdata_from": "wrdata output/c3l_transient/c3l_transient_timeseries.csv time v(vout) v(l_sw) v(r_sw) i(L1) i(Vl2sense) v(g_a) v(g_c) v(g_cbar) v(g_abar) v(g_b) v(g_d) v(g_dbar) v(g_bbar)",
        "wrdata_to": "wrdata output/c3l_xfly6s_dcr_imbalance_compare/c3l_scaled_mismatch_long_timeseries.csv time v(vout) v(cfly_l_p) v(l_bot) v(cfly_r_p) v(r_bot) i(L1) i(Vl2sense)",
    },
    {
        "source": Path("library/ngspice/studies/xfly8s_transient/xfly8s_transient.cir"),
        "dest": OUTDIR / "xfly8s_scaled_mismatch_long.cir",
        "title_from": "* Standalone Xfly8S transient simulation from compare.png.",
        "title_to": "* Xfly8S scaled DCR-mismatch long settling: Rl1=20m, Rl2=25m.",
        "raw_write": "write output/xfly8s_transient/xfly8s_transient.raw\n",
        "wrdata_from": "wrdata output/xfly8s_transient/xfly8s_transient_timeseries.csv time v(vout) v(l_sw) v(r_sw) i(L1) i(Vl2sense) v(g_a) v(g_c) v(g_cbar) v(g_abar) v(g_b) v(g_d) v(g_dbar) v(g_bbar)",
        "wrdata_to": "wrdata output/c3l_xfly6s_dcr_imbalance_compare/xfly8s_scaled_mismatch_long_timeseries.csv time v(vout) v(cfly1_p) v(l_bot) v(cfly2_p) v(r_bot) i(L1) i(Vl2sense)",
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
        text = checked_replace(
            text,
            ".param LDCR=20m",
            ".param LDCR=20m\n.param LDCR1=20m\n.param LDCR2=25m",
        )
        text = checked_replace(text, "Rl1 l_sw l1_in {LDCR}", "Rl1 l_sw l1_in {LDCR1}")
        text = checked_replace(text, "Rl2 r_sw l2_in {LDCR}", "Rl2 r_sw l2_in {LDCR2}")
        text = checked_replace(text, ".tran 10p 2u 0 10p uic", ".tran 50p 20u 0 50p uic")
        text = checked_replace(text, deck["raw_write"], "")
        text = checked_replace(text, deck["wrdata_from"], deck["wrdata_to"])
        text = text.replace("FROM=1.8u TO=2u", "FROM=19.8u TO=20u")
        deck["dest"].write_text(text)
        print(deck["dest"])


if __name__ == "__main__":
    main()
