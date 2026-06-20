# Type2 And Type3 Compensator Analysis For Power Supplies ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/type2_and_type3_compensator_analysis_for_power_supplies/type2_and_type3_compensator_analysis_for_power_supplies.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/type2_and_type3_compensator_analysis_for_power_supplies/type2_and_type3_compensator_analysis_for_power_supplies.plecs` | `plecs_type2_and_type3_compensator_analysis_for_power_supplies.cir` |
| Conversion class | Native S/D power stage, passive compensator | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=12`<br>`Vout=1.8`<br>`Duty={Vout/Vin}`<br>`Fsw=200k`<br>`Tsw={1/Fsw}`<br>`Lval=560n`<br>`Cval=940u`<br>`ESR=10m`<br>`Rload=450m`<br>`Rsw_on=5m` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=200u`<br>`Tstep=100n`<br>`Tstart=0`<br>`Maxstep=20n` |
| Power-stage values | PLECS-derived or current deck default | `Vin=12`<br>`Vout=1.8`<br>`Duty={Vout/Vin}`<br>`Fsw=200k`<br>`Tsw={1/Fsw}`<br>`Lval=560n`<br>`Cval=940u`<br>`ESR=10m`<br>`Rload=450m`<br>`Rsw_on=5m` |
| Simulation span | deck default | `Tstop=200u`<br>`Tstep=100n`<br>`Tstart=0`<br>`Maxstep=20n` |

Type-2 and Type-3 compensated buck power-supply example for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_type2_and_type3_compensator_analysis_for_power_supplies.cir
```

Generated files are written under `results/`:

- `results/plecs_type2_and_type3_compensator_analysis_for_power_supplies.csv` - CSV output containing `time`, `v(gate)`, `v(sw)`, `v(out)`, `v(vref)`, `v(comp2)`, `v(comp3)`, `i(L1)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_type2_and_type3_compensator_analysis_for_power_supplies.cir
```

![Simulated waveforms](results/plecs_type2_and_type3_compensator_analysis_for_power_supplies_waveforms.png)

- Data: `results/plecs_type2_and_type3_compensator_analysis_for_power_supplies.csv`
- Preview: `results/plecs_type2_and_type3_compensator_analysis_for_power_supplies_waveforms.png`
- Plotted signals: `v(sw)`, `v(comp2)`, `v(out)`, `i(L1)`, `v(gate)`
- CSV rows: `149402`
