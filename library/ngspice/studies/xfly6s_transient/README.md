# Xfly6S NMOS Transient Deck

This folder contains the standalone all-NMOS Xfly6S transient simulation.

## Scaled Operating Point

- `VIN = 3.6 V`
- `VOUT_TARGET = 0.65 V`
- `IOUT_TARGET = 4 A`
- `RLOAD = 0.1625 ohm`
- `DUTY = 0.40`, tuned for the high-frequency open-loop NMOS deck
- `FSW = 100 MHz`
- `LOUT = 3 nH` per phase
- `KCOUP = 0.70`
- `LDCR = 20 mOhm` per phase
- `CFLY = 100 nF`
- `COUT = 100 nF`
- Flying capacitors start uncharged; no `IC={VHIGH}` precharge is applied.

## Commands

```sh
ngspice -b library/ngspice/studies/xfly6s_transient/xfly6s_transient.cir
python3 library/ngspice/studies/xfly6s_transient/plot_xfly6s_transient.py
```

## Latest Result

Measured from `1.8 us` to `2.0 us`:

- `Vout_avg = 0.65596 V`
- `Iout_avg = 4.03665 A`
- `IL1_avg = 2.01829 A`
- `IL2_avg = 2.01835 A`
- `IL1_pp = 1.56376 A`
- `IL2_pp = 1.56317 A`
- `Iout_pp = 1.73955 A`
- `Vcfly1_avg = 1.80330 V`
- `Vcfly2_avg = 1.80378 V`
- `Vcfly1_pp = 41.46 mV`
- `Vcfly2_pp = 41.46 mV`
