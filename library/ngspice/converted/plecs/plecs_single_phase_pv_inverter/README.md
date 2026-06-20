# Single Phase PV Inverter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/single_phase_pv_inverter/single_phase_pv_inverter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/single_phase_pv_inverter/single_phase_pv_inverter.plecs` | `plecs_single_phase_pv_inverter.cir` |
| Conversion class | Native S/D power stage, reduced PV/control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vbus=400`<br>`Fline=50`<br>`Fsw=20k`<br>`Tsw={1/Fsw}`<br>`M=0.78`<br>`Lboost=1m`<br>`Cdc=1.5m`<br>`Lf=2m`<br>`Rf=30m`<br>`Cf=4.7u` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=10u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Vbus=400`<br>`Fline=50`<br>`Fsw=20k`<br>`Tsw={1/Fsw}`<br>`M=0.78`<br>`Lboost=1m`<br>`Cdc=1.5m`<br>`Lf=2m`<br>`Rf=30m`<br>`Cf=4.7u` |
| Simulation span | deck default | `Tstop=10u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Single Phase PV Inverter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_single_phase_pv_inverter.cir
```

Generated files are written under `results/`:

- `results/plecs_single_phase_pv_inverter.csv` - CSV output containing `time`, `v(gb)`, `v(ga_h)`, `v(gb_h)`, `v(dc_p,dc_n)`, `v(grid,pole_b)`, `i(Lboost)`, `i(L1)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_single_phase_pv_inverter.cir
```

![Simulated waveforms](results/plecs_single_phase_pv_inverter_waveforms.png)

- Data: `results/plecs_single_phase_pv_inverter.csv`
- Preview: `results/plecs_single_phase_pv_inverter_waveforms.png`
- Plotted signals: `v(gb)`, `v(ga_h)`, `v(gb_h)`, `i(Lboost)`, `i(L1)`
- CSV rows: `875`
