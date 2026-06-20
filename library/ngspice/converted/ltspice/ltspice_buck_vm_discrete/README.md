# BUCK_VM_discrete ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_VM_discrete/BUCK_VM_discrete.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_VM_discrete/BUCK_VM_discrete.asc` | `ltspice_buck_vm_discrete.cir` |
| Conversion class | Reference-matched source-generated ngspice deck with native translated power stage | see implementation notes |
| Source and reference values | source-generated reference deck | preserved from source netlist |
| Switching and timing | source-generated reference deck | `.tran 10n 1m 0.99m 10n` |
| Power-stage values | source-generated reference deck | preserved translated elements |
| Simulation span | source-generated reference deck | `.tran 10n 1m 0.99m 10n` |

Native voltage-controlled switches and native diode body/freewheel paths implement the power stage.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice helper blocks are kept as standalone ngspice replacements from the source-generated reference deck so the transient behavior can be compared directly against the checked-in LTspice reference raw file.

## Run

From this directory:

```bash
ngspice -b ltspice_buck_vm_discrete.cir
```

Generated files are written under `results/`:

- `results/ltspice_buck_vm_discrete.csv` - CSV output containing `time`, `i(l1)`, `v(out)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_buck_vm_discrete.cir
```

![Simulated waveforms](results/ltspice_buck_vm_discrete_waveforms.png)

- Data: `results/ltspice_buck_vm_discrete.csv`
- Preview: `results/ltspice_buck_vm_discrete_waveforms.png`
- Plotted signals: `v(out)`, `i(l1)`
- CSV rows: `1155`
