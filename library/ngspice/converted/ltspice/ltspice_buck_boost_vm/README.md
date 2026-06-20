# BUCK-BOOST_VM ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/02_DC_DC_Converters/02_Boost_BuckBoost/BUCK_BOOST_VM/BUCK-BOOST_VM.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/02_DC_DC_Converters/02_Boost_BuckBoost/BUCK_BOOST_VM/BUCK-BOOST_VM.asc` | `ltspice_buck_boost_vm.cir` |
| Conversion class | Reference-matched source-generated ngspice deck with native translated power stage | see implementation notes |
| Source and reference values | source-generated reference deck | preserved from source netlist |
| Switching and timing | source-generated reference deck | `.tran 1u 3m 0` |
| Power-stage values | source-generated reference deck | preserved translated elements |
| Simulation span | source-generated reference deck | `.tran 1u 3m 0` |

Native four-switch non-inverting buck-boost stage with fixed interleaved timing.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice helper blocks are kept as standalone ngspice replacements from the source-generated reference deck so the transient behavior can be compared directly against the checked-in LTspice reference raw file.

## Run

From this directory:

```bash
ngspice -b ltspice_buck_boost_vm.cir
```

Generated files are written under `results/`:

- `results/ltspice_buck_boost_vm.csv` - CSV output containing `time`, `v(duty1)`, `v(duty2)`, `i(l1)`, `v(out)`, `v(ref)`, `v(sw1)`, `v(sw2)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_buck_boost_vm.cir
```

![Simulated waveforms](results/ltspice_buck_boost_vm_waveforms.png)

- Data: `results/ltspice_buck_boost_vm.csv`
- Preview: `results/ltspice_buck_boost_vm_waveforms.png`
- Plotted signals: `v(sw2)`, `v(out)`, `v(sw1)`, `i(l1)`, `v(ref)`
- CSV rows: `16805`
