# Three Phase Grid Connected PV Inverter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/three_phase_grid_connected_pv_inverter/three_phase_grid_connected_pv_inverter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/three_phase_grid_connected_pv_inverter/three_phase_grid_connected_pv_inverter.plecs` | `plecs_three_phase_grid_connected_pv_inverter.cir` |
| Conversion class | Native S/D power stage, reduced PV/control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=800`<br>`Vg_pk={230*sqrt(2)}`<br>`Fline=50`<br>`Fsw=5k`<br>`M=0.82`<br>`Lf1=2m`<br>`Lf2=300u`<br>`Cf=2.2u`<br>`Rf=20m`<br>`Rg=2` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=60u`<br>`Tstep=8u`<br>`Tstart=0`<br>`Maxstep=1u` |
| Power-stage values | PLECS-derived or current deck default | `Vdc=800`<br>`Vg_pk={230*sqrt(2)}`<br>`Fline=50`<br>`Fsw=5k`<br>`M=0.82`<br>`Lf1=2m`<br>`Lf2=300u`<br>`Cf=2.2u`<br>`Rf=20m`<br>`Rg=2` |
| Simulation span | deck default | `Tstop=60u`<br>`Tstep=8u`<br>`Tstart=0`<br>`Maxstep=1u` |

Three-phase grid-connected PV inverter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_three_phase_grid_connected_pv_inverter.cir
```

Generated files are written under `results/`:

- `results/plecs_three_phase_grid_connected_pv_inverter.csv` - CSV output containing `time`, `v(gah)`, `v(gbh)`, `v(gch)`, `v(pole_a,pole_b)`, `v(pole_b,pole_c)`, `i(L1)`, `i(L2)`, `i(L3)`, `v(dc_p,dc_n)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_three_phase_grid_connected_pv_inverter.cir
```

![Simulated waveforms](results/plecs_three_phase_grid_connected_pv_inverter_waveforms.png)

- Data: `results/plecs_three_phase_grid_connected_pv_inverter.csv`
- Preview: `results/plecs_three_phase_grid_connected_pv_inverter_waveforms.png`
- Plotted signals: `v(pole_b,pole_c)`, `v(pole_a,pole_b)`, `v(gbh)`, `i(L1)`, `i(L3)`
- CSV rows: `367`
