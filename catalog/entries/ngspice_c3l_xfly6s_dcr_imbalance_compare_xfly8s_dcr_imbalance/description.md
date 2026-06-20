# C3L vs Xfly6S vs Xfly8S Coupled-Inductor DCR-Imbalance Comparison

This comparison uses the validated transistor-level NMOS steady-state decks, but changes the coupled-inductor winding resistances to:

- `Rl1 = 20 mOhm`
- `Rl2 = 25 mOhm`

Everything else remains matched:

- `VIN = 12 V`
- `DUTY = 0.30`
- `RLOAD = 0.18 ohm`
- `LOUT = 1 uH` per phase
- `KCOUP = 0.70`
- Xfly6S switches at `500 kHz`
- C3L switches at `250 kHz`, with `A`, `B`, `C`, and `D` shifted by 90 degrees
- Xfly8S switches at `250 kHz`, with `A`, `B`, `C`, and `D` shifted by 90 degrees; the corrected stack assignment is left `A/C/Cbar/Bbar`, right `B/D/Dbar/Abar`

## Commands

```sh
python3 library/ngspice/studies/c3l_xfly6s_dcr_imbalance_compare/make_dcr_imbalance_decks.py
ngspice -b library/ngspice/studies/c3l_xfly6s_dcr_imbalance_compare/xfly6s_dcr_imbalance.cir
ngspice -b library/ngspice/studies/c3l_xfly6s_dcr_imbalance_compare/c3l_dcr_imbalance.cir
ngspice -b library/ngspice/studies/c3l_xfly6s_dcr_imbalance_compare/xfly8s_dcr_imbalance.cir
python3 library/ngspice/studies/c3l_xfly6s_dcr_imbalance_compare/compare_dcr_imbalance.py
```

## Latest Result

Measured from `1.8 ms` to `2.0 ms`.

| Metric | Xfly6S | C3L | Xfly8S |
| --- | ---: | ---: | ---: |
| `Vout_avg` | `1.66832 V` | `1.66156 V` | `1.65510 V` |
| `IL1_avg`, `20 mOhm` | `4.63612 A` | `5.03946 A` | `4.63870 A` |
| `IL2_avg`, `25 mOhm` | `4.63239 A` | `4.19118 A` | `4.55748 A` |
| Current share, `IL1/IL2` | `50.02% / 49.98%` | `54.59% / 45.41%` | `50.44% / 49.56%` |
| Phase-current delta | `3.74 mA` | `848.28 mA` | `81.22 mA` |
| Sum inductor-current ripple | `4.91182 A` | `4.86208 A` | `5.14049 A` |
| `IL1_pp` | `3.42858 A` | `3.48377 A` | `4.44529 A` |
| `IL2_pp` | `3.51212 A` | `3.48017 A` | `4.58817 A` |
| Flying cap average 1/left | `6.04667 V` | `6.00829 V` | `6.13958 V` |
| Flying cap average 2/right | `5.96934 V` | `5.99955 V` | `6.06727 V` |
| Flying cap ripple 1/left | `14.04 mV` | `30.43 mV` | `32.43 mV` |
| Flying cap ripple 2/right | `14.07 mV` | `27.15 mV` | `38.96 mV` |

The mismatch mostly affects **average current sharing** in C3L, not summed ripple magnitude. Xfly6S remains nearly balanced under this particular DCR mismatch, C3L shifts strongly toward the lower-resistance phase, and corrected Xfly8S shows only modest average-current skew with somewhat higher switching ripple.

For flying-cap voltage, Xfly6S develops a small average-voltage split between its two cross-coupled flying capacitors. C3L keeps both flying-cap averages close to `6 V`, but its capacitor ripple is about twice as large because the C3L deck switches at half the Xfly6S frequency. Corrected Xfly8S remains in the `Vin/2` family but drifts higher under DCR mismatch.

The comparison JSON and plots are written to `output/c3l_xfly6s_dcr_imbalance_compare/`.
