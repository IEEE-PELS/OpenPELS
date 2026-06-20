# BOOST_PCM ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/02_DC_DC_Converters/02_Boost_BuckBoost/BOOST_PCM/BOOST_PCM.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/02_DC_DC_Converters/02_Boost_BuckBoost/BOOST_PCM/BOOST_PCM.asc` | `ltspice_boost_pcm.cir` |
| Conversion class | Reference-matched source-generated ngspice deck with native translated power stage | see implementation notes |
| Source and reference values | source-generated reference deck | preserved from source netlist |
| Switching and timing | source-generated reference deck | `.tran 1u 1m 0.99m` |
| Power-stage values | source-generated reference deck | preserved translated elements |
| Simulation span | source-generated reference deck | `.tran 1u 1m 0.99m` |

Native switch and boost diode form the translated power stage; the source-generated peak-current-mode helper loop is preserved for reference matching.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice helper blocks are kept as standalone ngspice replacements from the source-generated reference deck so the transient behavior can be compared directly against the checked-in LTspice reference raw file.

## Run

From this directory:

```bash
ngspice -b ltspice_boost_pcm.cir
```

Generated files are written under `results/`:

- `results/ltspice_boost_pcm.csv` - CSV output containing `time`, `i(l1)`, `v(out)`, `v(sw)`, `v(vc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_boost_pcm.cir
```

![Simulated waveforms](results/ltspice_boost_pcm_waveforms.png)

- Data: `results/ltspice_boost_pcm.csv`
- Preview: `results/ltspice_boost_pcm_waveforms.png`
- Plotted signals: `v(sw)`, `v(out)`, `v(vc)`, `i(l1)`
- CSV rows: `51`
