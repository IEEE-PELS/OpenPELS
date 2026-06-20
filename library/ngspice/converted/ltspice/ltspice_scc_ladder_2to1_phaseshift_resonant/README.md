# SCC_Ladder_2to1_PhaseShiftResonant ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/02_DC_DC_Converters/04_SwitchedCap/SCC_Ladder_2to1_PhaseShiftResonant/SCC_Ladder_2to1_PhaseShiftResonant.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/02_DC_DC_Converters/04_SwitchedCap/SCC_Ladder_2to1_PhaseShiftResonant/SCC_Ladder_2to1_PhaseShiftResonant.asc` | `ltspice_scc_ladder_2to1_phaseshift_resonant.cir` |
| Conversion class | Reference-matched source-generated ngspice deck with native translated power stage | see implementation notes |
| Source and reference values | source-generated reference deck | preserved from source netlist |
| Switching and timing | source-generated reference deck | `.tran 1u 3m 2.9m` |
| Power-stage values | source-generated reference deck | preserved translated elements |
| Simulation span | source-generated reference deck | `.tran 1u 3m 2.9m` |

Native switches alternate the flying capacitor between charge and discharge states for a 2:1 switched-capacitor converter.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice helper blocks are kept as standalone ngspice replacements from the source-generated reference deck so the transient behavior can be compared directly against the checked-in LTspice reference raw file.

## Run

From this directory:

```bash
ngspice -b ltspice_scc_ladder_2to1_phaseshift_resonant.cir
```

Generated files are written under `results/`:

- `results/ltspice_scc_ladder_2to1_phaseshift_resonant.csv` - CSV output containing `time`, `i(lr1)`, `v(ph)`, `v(sw1)`, `v(sw3)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_scc_ladder_2to1_phaseshift_resonant.cir
```

![Simulated waveforms](results/ltspice_scc_ladder_2to1_phaseshift_resonant_waveforms.png)

- Data: `results/ltspice_scc_ladder_2to1_phaseshift_resonant.csv`
- Preview: `results/ltspice_scc_ladder_2to1_phaseshift_resonant_waveforms.png`
- Plotted signals: `v(sw1)`, `v(sw3)`, `v(ph)`, `i(lr1)`
- CSV rows: `373`
