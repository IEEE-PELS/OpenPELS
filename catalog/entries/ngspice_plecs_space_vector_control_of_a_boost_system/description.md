# Space Vector Control Of A Boost System ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/space_vector_control_of_a_boost_system/space_vector_control_of_a_boost_system.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/space_vector_control_of_a_boost_system/space_vector_control_of_a_boost_system.plecs` | `plecs_space_vector_control_of_a_boost_system.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=450`<br>`Vg_pk=183`<br>`Fline=50`<br>`Fsw=25k`<br>`M=0.72`<br>`Lf=10m`<br>`Rf=50m`<br>`Pi=3.141592653589793`<br>`Tsw={1/Fsw}`<br>`Rsw_on=30m` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=5u`<br>`Tstep=4u`<br>`Tstart=0`<br>`Maxstep=400n` |
| Power-stage values | PLECS-derived or current deck default | `Vdc=450`<br>`Vg_pk=183`<br>`Fline=50`<br>`Fsw=25k`<br>`M=0.72`<br>`Lf=10m`<br>`Rf=50m`<br>`Pi=3.141592653589793`<br>`Tsw={1/Fsw}`<br>`Rsw_on=30m` |
| Simulation span | deck default | `Tstop=5u`<br>`Tstep=4u`<br>`Tstart=0`<br>`Maxstep=400n` |

Space-vector-controlled boost system reduced to a three-phase active rectifier for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_space_vector_control_of_a_boost_system.cir
```

Generated files are written under `results/`:

- `results/plecs_space_vector_control_of_a_boost_system.csv` - CSV output containing `time`, `v(gah)`, `v(gbh)`, `v(gch)`, `v(pole_a,pole_b)`, `v(pole_b,pole_c)`, `i(L1)`, `i(L2)`, `i(L3)`, `v(dc_p,dc_n)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_space_vector_control_of_a_boost_system.cir
```

![Simulated waveforms](results/plecs_space_vector_control_of_a_boost_system_waveforms.png)

- Data: `results/plecs_space_vector_control_of_a_boost_system.csv`
- Preview: `results/plecs_space_vector_control_of_a_boost_system_waveforms.png`
- Plotted signals: `v(dc_p,dc_n)`, `v(pole_b,pole_c)`, `v(pole_a,pole_b)`, `i(L2)`, `i(L1)`
- CSV rows: `89`
