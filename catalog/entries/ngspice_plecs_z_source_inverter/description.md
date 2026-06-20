# Z Source Inverter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/z_source_inverter/z_source_inverter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/z_source_inverter/z_source_inverter.plecs` | `plecs_z_source_inverter.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=70`<br>`Vg_pk=57.7`<br>`Fline=60`<br>`Fsw=10k`<br>`M=0.72`<br>`Lf=2m`<br>`Rf=10m`<br>`Pi=3.141592653589793`<br>`Tsw={1/Fsw}`<br>`Rsw_on=30m` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=3m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Vdc=70`<br>`Vg_pk=57.7`<br>`Fline=60`<br>`Fsw=10k`<br>`M=0.72`<br>`Lf=2m`<br>`Rf=10m`<br>`Pi=3.141592653589793`<br>`Tsw={1/Fsw}`<br>`Rsw_on=30m` |
| Simulation span | deck default | `Tstop=3m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Z-source inverter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_z_source_inverter.cir
```

Generated files are written under `results/`:

- `results/plecs_z_source_inverter.csv` - CSV output containing `time`, `v(gah)`, `v(gbh)`, `v(gch)`, `v(pole_a,pole_b)`, `v(pole_b,pole_c)`, `i(L1)`, `i(L2)`, `i(L3)`, `v(dc_p,dc_n)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_z_source_inverter.cir
```

![Simulated waveforms](results/plecs_z_source_inverter_waveforms.png)

- Data: `results/plecs_z_source_inverter.csv`
- Preview: `results/plecs_z_source_inverter_waveforms.png`
- Plotted signals: `v(pole_b,pole_c)`, `v(pole_a,pole_b)`, `v(dc_p,dc_n)`, `i(L2)`, `i(L3)`
- CSV rows: `28146`
