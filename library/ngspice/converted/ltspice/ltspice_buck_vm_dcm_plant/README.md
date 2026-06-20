# BUCK_VM_DCM_plant ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_VM_DCM_plant/BUCK_VM_DCM_plant.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_VM_DCM_plant/BUCK_VM_DCM_plant.asc` | `ltspice_buck_vm_dcm_plant.cir` |
| Conversion class | Native S/D DCM buck plant with diode freewheel | see implementation notes |
| Source and reference values | LTspice-derived or current deck default | `Vin=5`<br>`Vout=1`<br>`V(out)=1` |
| Switching and timing | LTspice-derived or current deck default | `Fsw=2000000.0`<br>`Duty=0.12`<br>`Tstop=0.00022`<br>`Tstep=1.466666667e-07`<br>`Tstart=0`<br>`Maxstep=1.25e-08`<br>`UIC=yes` |
| Power-stage values | LTspice-derived or current deck default | `Cout=2.2e-06`<br>`Rload=200.0`<br>`R_L=0.01`<br>`L1=1e-05` |
| Simulation span | deck default | `Tstep=1.466666667e-07`<br>`Tstop=0.00022`<br>`Tstart=0`<br>`Maxstep=1.25e-08`<br>`UIC=yes` |

Native voltage-controlled switches and native diode body/freewheel paths implement the power stage.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice-only FRA probes and detailed proprietary control helpers are reduced to deterministic gate timing or reduced equivalents so the deck remains standalone and runnable in ngspice.

## Run

From this directory:

```bash
ngspice -b ltspice_buck_vm_dcm_plant.cir
```

Generated files are written under `results/`:

- `results/ltspice_buck_vm_dcm_plant.csv` - CSV output containing `time`, `v(out)`, `v(sw)`, `i(L1)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_buck_vm_dcm_plant.cir
```

![Simulated waveforms](results/ltspice_buck_vm_dcm_plant_waveforms.png)

- Data: `results/ltspice_buck_vm_dcm_plant.csv`
- Preview: `results/ltspice_buck_vm_dcm_plant_waveforms.png`
- Plotted signals: `v(sw)`, `v(out)`, `i(L1)`
- CSV rows: `52129`
