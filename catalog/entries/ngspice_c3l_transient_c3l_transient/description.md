# C3L NMOS Transient Deck

This folder contains the standalone all-NMOS C3L transient deck modified from the Xfly6S setup.

## Topology

- Two 4-device C3L flying-capacitor legs.
- Left leg: `A`, `C`, `Cbar`, `Abar`.
- Right leg: `B`, `D`, `Dbar`, `Bbar`.
- The flying capacitors start uncharged; no `IC={VHIGH}` precharge is applied.
- Output uses two coupled `3 nH` inductors, `K=0.7`, opposite physical dots, and `20 mOhm` DCR per phase.

## Scaled Operating Point

- `VIN = 3.6 V`
- `VOUT_TARGET = 0.65 V`
- `IOUT_TARGET = 4 A`
- `RLOAD = 0.1625 ohm`
- `DUTY = 0.40`, with each unbarred phase using `DUTY/2`
- `FSW = 50 MHz`, half of the `100 MHz` Xfly6S deck
- `CFLY = 100 nF`
- `COUT = 100 nF`
- `TDEAD = 50 ps`

## Commands

```sh
ngspice -b library/ngspice/studies/c3l_transient/c3l_transient.cir
python3 library/ngspice/studies/c3l_transient/plot_c3l_transient.py
```

## Latest Result

Measured from `1.8 us` to `2.0 us`:

- `Vout_avg = 0.64819 V`
- `Iout_avg = 3.98885 A`
- `IL1_avg = 2.00025 A`
- `IL2_avg = 2.00246 A`
- `IL1_pp = 2.61849 A`
- `IL2_pp = 2.70235 A`
- `Iout_pp = 3.98836 A`
- `Vcfly_left_avg = 1.80844 V`
- `Vcfly_right_avg = 2.10758 V`
- `Vcfly_left_pp = 348.03 mV`
- `Vcfly_right_pp = 159.23 mV`

## Long Settling Check

The C3L flying-capacitor average has a startup envelope that is still visible at `2 us`. A dedicated long run is available:

```sh
ngspice -b library/ngspice/studies/c3l_transient/c3l_long_settling.cir
python3 library/ngspice/studies/c3l_transient/plot_c3l_long_settling.py
```

Measured from `19.8 us` to `20.0 us`:

- `Vout_avg = 0.64802 V`
- `IL1_avg = 1.99407 A`
- `IL2_avg = 1.99372 A`
- `Vcfly_left_avg = 1.79992 V`
- `Vcfly_right_avg = 1.79993 V`
- `Vcfly_avg_split = -0.013 mV`
