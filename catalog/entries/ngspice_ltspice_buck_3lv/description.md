# BUCK_3LV ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_3LV/BUCK_3LV.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_3LV/BUCK_3LV.asc` | `ltspice_buck_3lv.cir` |
| Conversion class | Reference-matched source-generated ngspice deck with native translated power stage | see implementation notes |
| Source and reference values | source-generated reference deck | preserved from source netlist |
| Switching and timing | source-generated reference deck | `.tran 1u 1m` |
| Power-stage values | source-generated reference deck | preserved translated elements |
| Simulation span | source-generated reference deck | `.tran 1u 1m` |

Four native switches reproduce the flying-capacitor three-level buck ladder.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice helper blocks are kept as standalone ngspice replacements from the source-generated reference deck so the transient behavior can be compared directly against the checked-in LTspice reference raw file.

## Run

From this directory:

```bash
ngspice -b ltspice_buck_3lv.cir
```

Generated files are written under `results/`:

- `results/ltspice_buck_3lv.csv` - CSV output containing `time`, `v(d1)`, `v(d2)`, `i(l1)`, `v(out)`, `v(sw1)`, `v(sw2)`, `v(sw3)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_buck_3lv.cir
```

![Simulated waveforms](results/ltspice_buck_3lv_waveforms.png)

- Data: `results/ltspice_buck_3lv.csv`
- Preview: `results/ltspice_buck_3lv_waveforms.png`
- Plotted signals: `v(sw3)`, `v(sw1)`, `v(sw2)`, `i(l1)`
- CSV rows: `1953`
