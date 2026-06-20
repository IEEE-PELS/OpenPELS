# Single Phase Battery Charger ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/single_phase_battery_charger/single_phase_battery_charger.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/single_phase_battery_charger/single_phase_battery_charger.plecs` | `plecs_single_phase_battery_charger.cir` |
| Conversion class | Native S/D reduced two-stage equivalent | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vac_pk=120*sqrt(2)`<br>`Fline=50`<br>`Vref=300`<br>`Fs=100k`<br>`Tsw={1/Fs}`<br>`Lval=700u`<br>`Rl=20m`<br>`Cdc=360u`<br>`Cinit={0.85*Vref}`<br>`Rload=35` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=5u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Vac_pk=120*sqrt(2)`<br>`Fline=50`<br>`Vref=300`<br>`Fs=100k`<br>`Tsw={1/Fs}`<br>`Lval=700u`<br>`Rl=20m`<br>`Cdc=360u`<br>`Cinit={0.85*Vref}`<br>`Rload=35` |
| Simulation span | deck default | `Tstop=5u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Single-phase battery charger front-end and reduced isolated DC/DC stage for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_single_phase_battery_charger.cir
```

Generated files are written under `results/`:

- `results/plecs_single_phase_battery_charger.csv` - CSV output containing `time`, `v(ac)`, `v(rect_p,rect_n)`, `v(sw,rect_n)`, `v(dc_p,rect_n)`, `v(vref)`, `v(gate)`, `v(duty)`, `i(Lboost)`, `i(Vac)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_single_phase_battery_charger.cir
```

![Simulated waveforms](results/plecs_single_phase_battery_charger_waveforms.png)

- Data: `results/plecs_single_phase_battery_charger.csv`
- Preview: `results/plecs_single_phase_battery_charger_waveforms.png`
- Plotted signals: `v(ac)`, `v(dc_p,rect_n)`, `v(rect_p,rect_n)`, `i(Vac)`, `i(Lboost)`
- CSV rows: `372`
