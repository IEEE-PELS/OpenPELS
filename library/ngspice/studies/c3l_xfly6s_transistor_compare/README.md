# Transistor-Level C3L vs Xfly6S Comparison

This folder contains an ideal-switch transistor-level comparison of the screenshot's C3L and Xfly6S cells.

## Model

- `C3L`: two 4-switch flying-capacitor legs.
- `Xfly6S`: two 3-switch cross-flying-capacitor legs.
- Switches use NGSpice `SW` elements with `Ron=1m`, `Roff=1e9`, and explicit `20pF` off capacitance.
- Both converters use the same output filter: two coupled `1uH` inductors, `K=0.7`, opposite physical dots, `20mOhm` DCR per inductor, and `1000uF` output capacitance.
- Xfly6S switches at `500kHz`.
- C3L switches at `250kHz`, half the Xfly6S frequency.

## C3L Timing Assumption

For `Vout < Vin/2`, the C3L leg can synthesize the `Vin/2` switch-node level in two ways:

- `M1`: top outer switch plus lower middle switch, such as `A+Cbar`.
- `M2`: upper middle switch plus bottom outer switch, such as `C+Abar`.

The deck splits each C3L on-window into `M1` and `M2` sub-states to balance flying-capacitor charge. The zero state uses the lower middle switch plus bottom outer switch, such as `Cbar+Abar`.

## Commands

```sh
ngspice -b library/ngspice/studies/c3l_xfly6s_transistor_compare/c3l_xfly6s_transistor_compare.cir
python3 library/ngspice/studies/c3l_xfly6s_transistor_compare/plot_transistor_compare.py
```

Outputs are written to `output/c3l_xfly6s_transistor_compare/`.
