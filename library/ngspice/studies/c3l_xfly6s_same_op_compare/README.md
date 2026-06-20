# C3L vs Xfly6S vs Xfly8S Same Operating Point Comparison

This comparison uses the standalone transistor-level NMOS decks:

- `library/ngspice/studies/xfly6s_transient/xfly6s_transient.cir`
- `library/ngspice/studies/c3l_transient/c3l_transient.cir`
- `library/ngspice/studies/xfly8s_transient/xfly8s_transient.cir`

## Matched Conditions

- `VIN = 3.6 V`
- `VOUT_TARGET = 0.65 V`
- `IOUT_TARGET = 4 A`
- `DUTY = 0.40`, tuned for the high-frequency open-loop NMOS decks
- `RLOAD = 0.1625 ohm`
- `LOUT = 3 nH` per phase
- `KCOUP = 0.70`
- `LDCR = 20 mOhm` per phase
- `CFLY = 100 nF`, `ESRFLY = 0.5 mOhm`
- `COUT = 100 nF`, `ESROUT = 0.5 mOhm`
- Flying capacitors start uncharged; no `IC={VHIGH}` precharge is applied.
- Same NMOS model and source-referenced gate-drive style

Frequency relationship:

- Xfly6S switches at `100 MHz`.
- C3L switches at `50 MHz`, with `A`, `B`, `C`, and `D` phase clocks shifted by 90 degrees.
- Xfly8S switches at `50 MHz`, with `A`, `B`, `C`, and `D` phase clocks shifted by 90 degrees.

## Commands

```sh
ngspice -b library/ngspice/studies/xfly6s_transient/xfly6s_transient.cir
ngspice -b library/ngspice/studies/c3l_transient/c3l_transient.cir
ngspice -b library/ngspice/studies/xfly8s_transient/xfly8s_transient.cir
python3 library/ngspice/studies/xfly6s_transient/plot_xfly6s_transient.py
python3 library/ngspice/studies/c3l_transient/plot_c3l_transient.py
python3 library/ngspice/studies/xfly8s_transient/plot_xfly8s_transient.py
python3 library/ngspice/studies/c3l_xfly6s_same_op_compare/compare_same_op.py
python3 library/ngspice/studies/c3l_xfly6s_same_op_compare/make_long_settling_decks.py
ngspice -b library/ngspice/studies/xfly6s_transient/xfly6s_long_settling.cir
ngspice -b library/ngspice/studies/c3l_transient/c3l_long_settling.cir
ngspice -b library/ngspice/studies/xfly8s_transient/xfly8s_long_settling.cir
python3 library/ngspice/studies/c3l_xfly6s_same_op_compare/plot_current_voltage_2x3.py
```

The current/voltage plot is now a `3 x 3` figure. Its top row shows final-window phase current, its middle row shows final-window flying-cap ripple, and its bottom row shows the flying-cap startup envelope from `0` to `20 us`.

## Latest Comparison

Measured from `1.8 us` to `2.0 us`:

| Metric | Xfly6S | C3L | Xfly8S |
| --- | ---: | ---: | ---: |
| Switching frequency | `100 MHz` | `50 MHz` | `50 MHz` |
| `Vout_avg` | `0.65596 V` | `0.64819 V` | `0.65029 V` |
| `Vout_pp` | `11.03 mV` | `75.81 mV` | `18.19 mV` |
| Load current from `Vout/RLOAD` | `4.03665 A` | `3.98885 A` | `4.00178 A` |
| `IL1_avg` | `2.01829 A` | `2.00025 A` | `1.96790 A` |
| `IL2_avg` | `2.01835 A` | `2.00246 A` | `2.03419 A` |
| `IL1_pp` | `1.56376 A` | `2.61849 A` | `2.22754 A` |
| `IL2_pp` | `1.56317 A` | `2.70235 A` | `2.29420 A` |
| Sum inductor current ripple | `1.73955 A` | `3.98836 A` | `2.00529 A` |
| Flying-cap avg, cap 1/left | `1.80330 V` | `1.80844 V` | `1.79192 V` |
| Flying-cap avg, cap 2/right | `1.80378 V` | `2.10758 V` | `1.78792 V` |
| Flying-cap ripple, cap 1/left | `41.46 mV` | `348.03 mV` | `73.40 mV` |
| Flying-cap ripple, cap 2/right | `41.46 mV` | `159.23 mV` | `102.38 mV` |

With zero flying-cap precharge, the `1.8 us` to `2.0 us` short-window metrics still include visible startup settling, especially for C3L. The 20 us 3x3 plot shows the later settled flying-cap envelope.

The comparison JSON and plots are written to `output/c3l_xfly6s_same_op_compare/`.
