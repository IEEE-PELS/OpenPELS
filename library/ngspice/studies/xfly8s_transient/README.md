# Xfly8S NMOS Transient Deck

This folder contains the corrected Xfly8S two-cross-cap interpretation from the user-provided timing screenshot.

## Topology Assumption

- Eight NMOS devices using the corrected stack labels: `A`, `C`, `Cbar`, `Bbar` on the left and `B`, `D`, `Dbar`, `Abar` on the right.
- Only two cross-linked Xfly capacitors are used.
- `Cfly1` connects `r_top` to `l_bot`.
- `Cfly2` connects `l_top` to `r_bot`.
- The flying capacitors start uncharged; no `IC={VHIGH}` precharge is applied.
- Output inductors connect to `l_sw` and `r_sw`.
- The A-B-C-D phases are 90-degree shifted.
- Each unbarred phase uses `DUTY/2` pulse width.

## Scaled Operating Point

- `VIN = 3.6 V`
- `VOUT_TARGET = 0.65 V`
- `IOUT_TARGET = 4 A`
- `RLOAD = 0.1625 ohm`
- `DUTY = 0.40`
- `FSW = 50 MHz`, half of the `100 MHz` Xfly6S deck
- `LOUT = 3 nH` per phase
- `KCOUP = 0.70`
- `LDCR = 20 mOhm` per phase
- `CFLY = 100 nF`
- `COUT = 100 nF`
- `TDEAD = 50 ps`

## Commands

```sh
ngspice -b library/ngspice/studies/xfly8s_transient/xfly8s_transient.cir
python3 library/ngspice/studies/xfly8s_transient/plot_xfly8s_transient.py
```

## Latest Result

Measured from `1.8 us` to `2.0 us`:

- `Vout_avg = 0.65029 V`
- `Iout_avg = 4.00178 A`
- `IL1_avg = 1.96790 A`
- `IL2_avg = 2.03419 A`
- `IL1_pp = 2.22754 A`
- `IL2_pp = 2.29420 A`
- `Iout_pp = 2.00529 A`
- `Vcfly1_avg = 1.79192 V`
- `Vcfly2_avg = 1.78792 V`
- `Vcfly1_pp = 73.40 mV`
- `Vcfly2_pp = 102.38 mV`
