# Multiphase Synchronous Buck Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/multiphase_synchronous_buck_converter/multiphase_synchronous_buck_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/multiphase_synchronous_buck_converter/multiphase_synchronous_buck_converter.plecs` | `plecs_multiphase_synchronous_buck_converter.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=12`<br>`Vref=1.8`<br>`Fsw=1Meg`<br>`Tsw={1/Fsw}`<br>`Duty={Vref/Vin}`<br>`Ddead=0.02`<br>`Lval=14.85u`<br>`Cval=10u`<br>`Rload=2.5`<br>`ESR=1.5m` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=50u`<br>`Tstep=100n`<br>`Tstart=0`<br>`Maxstep=20n` |
| Power-stage values | PLECS-derived or current deck default | `Vin=12`<br>`Vref=1.8`<br>`Fsw=1Meg`<br>`Tsw={1/Fsw}`<br>`Duty={Vref/Vin}`<br>`Ddead=0.02`<br>`Lval=14.85u`<br>`Cval=10u`<br>`Rload=2.5`<br>`ESR=1.5m` |
| Simulation span | deck default | `Tstop=50u`<br>`Tstep=100n`<br>`Tstart=0`<br>`Maxstep=20n` |

Multiphase synchronous buck converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_multiphase_synchronous_buck_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_multiphase_synchronous_buck_converter.csv` - CSV output containing `time`, `v(g0h)`, `v(g1h)`, `v(out)`, `v(vref)`, `i(L0)`, `i(L1)`, `i(L2)`, `i(L3)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_multiphase_synchronous_buck_converter.cir
```

![Simulated waveforms](results/plecs_multiphase_synchronous_buck_converter_waveforms.png)

- Data: `results/plecs_multiphase_synchronous_buck_converter.csv`
- Preview: `results/plecs_multiphase_synchronous_buck_converter_waveforms.png`
- Plotted signals: `v(g0h)`, `v(g1h)`, `v(out)`, `i(L0)`, `i(L3)`
- CSV rows: `160344`
