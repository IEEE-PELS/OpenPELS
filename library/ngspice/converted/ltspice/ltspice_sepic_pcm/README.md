# SEPIC_PCM ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/02_DC_DC_Converters/02_Boost_BuckBoost/SEPIC_PCM/SEPIC_PCM.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/02_DC_DC_Converters/02_Boost_BuckBoost/SEPIC_PCM/SEPIC_PCM.asc` | `ltspice_sepic_pcm.cir` |
| Conversion class | Reference-matched source-generated ngspice deck with native translated power stage | see implementation notes |
| Source and reference values | source-generated reference deck | preserved from source netlist |
| Switching and timing | source-generated reference deck | `.tran 1u 1m 0.98m` |
| Power-stage values | source-generated reference deck | preserved translated elements |
| Simulation span | source-generated reference deck | `.tran 1u 1m 0.98m` |

Native switch, diode, coupled energy-transfer capacitor, and two inductors implement a SEPIC power stage.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice helper blocks are kept as standalone ngspice replacements from the source-generated reference deck so the transient behavior can be compared directly against the checked-in LTspice reference raw file.

## Run

From this directory:

```bash
ngspice -b ltspice_sepic_pcm.cir
```

Generated files are written under `results/`:

- `results/ltspice_sepic_pcm.csv` - CSV output containing `time`, `i(l1)`, `v(out)`, `v(vc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_sepic_pcm.cir
```

![Simulated waveforms](results/ltspice_sepic_pcm_waveforms.png)

- Data: `results/ltspice_sepic_pcm.csv`
- Preview: `results/ltspice_sepic_pcm_waveforms.png`
- Plotted signals: `v(out)`, `v(vc)`, `i(l1)`
- CSV rows: `51`
