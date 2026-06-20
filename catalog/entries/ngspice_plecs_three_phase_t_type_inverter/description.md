# Three Phase T Type Inverter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/three_phase_t_type_inverter/three_phase_t_type_inverter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/three_phase_t_type_inverter/three_phase_t_type_inverter.plecs` | `plecs_three_phase_t_type_inverter.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=800`<br>`Vg_pk={400*sqrt(2/3)}`<br>`Fline=60`<br>`Fsw=20k`<br>`Tsw={1/Fsw}`<br>`M=0.82`<br>`Lf=480u`<br>`Rf=40m`<br>`Pi=3.141592653589793`<br>`Rsw_on=65m` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=25u`<br>`Tstep=4u`<br>`Tstart=0`<br>`Maxstep=400n` |
| Power-stage values | PLECS-derived or current deck default | `Vdc=800`<br>`Vg_pk={400*sqrt(2/3)}`<br>`Fline=60`<br>`Fsw=20k`<br>`Tsw={1/Fsw}`<br>`M=0.82`<br>`Lf=480u`<br>`Rf=40m`<br>`Pi=3.141592653589793`<br>`Rsw_on=65m` |
| Simulation span | deck default | `Tstop=25u`<br>`Tstep=4u`<br>`Tstart=0`<br>`Maxstep=400n` |

Three-phase T-type inverter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_three_phase_t_type_inverter.cir
```

Generated files are written under `results/`:

- `results/plecs_three_phase_t_type_inverter.csv` - CSV output containing `time`, `v(gap)`, `v(gbp)`, `v(gcp)`, `v(pole_a,pole_b)`, `v(pole_b,pole_c)`, `i(La)`, `i(Lb)`, `i(Lc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_three_phase_t_type_inverter.cir
```

![Simulated waveforms](results/plecs_three_phase_t_type_inverter_waveforms.png)

- Data: `results/plecs_three_phase_t_type_inverter.csv`
- Preview: `results/plecs_three_phase_t_type_inverter_waveforms.png`
- Plotted signals: `v(pole_b,pole_c)`, `v(pole_a,pole_b)`, `v(gap)`, `i(La)`, `i(Lb)`
- CSV rows: `958`
