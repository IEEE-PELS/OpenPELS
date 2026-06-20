# Simplified C3L vs Xfly6S Comparison

This folder compares the screenshot's C3L and Xfly6S cells with a simplified equivalent switch-node model.

The simplification is intentional: each topology is represented by two ideal phase-node voltage sources that swing from `0` to `Vin/2` and feed identical coupled output inductors and output capacitors. This compares the filter/ripple consequence of the topologies without guessing every device-level self-drive and clamp path from the screenshot.

## Operating Point

- Vin = 12 V
- Duty ratio = 30%
- Ideal phase-node high level = Vin/2 = 6 V
- Ideal unloaded conversion = Duty * Vin/2 = 1.8 V
- Load = 0.18 ohm per converter
- Inductors = two 1 uH coupled phases per converter
- Coupling coefficient = `K=0.7`
- Dot convention = phase 1 dotted at switch-node side, phase 2 dotted at output side
- Inductor DCR = 20 mOhm per phase
- Output capacitor = 1000 uF, 0.5 mOhm ESR
- Xfly6S switching frequency = 500 kHz
- C3L switching frequency = 250 kHz, half of Xfly6S

## Important Limitations

- The deck is a simplified equivalent model, not a transistor-level extraction.
- Flying capacitors are represented as ideal `Vin/2` monitor nodes. Their detailed charge redistribution, voltage drift, and automatic balancing are not simulated here.
- The comparison is therefore best for output ripple, inductor ripple, and switch-node frequency consequences.

## Commands

```sh
ngspice -b library/ngspice/studies/c3l_xfly6s_compare/c3l_xfly6s_compare.cir
python3 library/ngspice/studies/c3l_xfly6s_compare/plot_compare.py
```

Generated plots and measurements are written to `output/c3l_xfly6s_compare/`.

## Latest Result

Measured from 1.8 ms to 2.0 ms:

- Xfly6S Vout average = 1.69961 V
- Xfly6S Vout ripple = 2.623 mV p-p
- Xfly6S phase current ripple = about 3.459 A p-p
- C3L Vout average = 1.70244 V
- C3L Vout ripple = 4.984 mV p-p
- C3L phase current ripple = about 6.915 A p-p
- C3L / Xfly6S output-ripple ratio = 1.90
- C3L / Xfly6S phase-current-ripple ratio = 2.00
