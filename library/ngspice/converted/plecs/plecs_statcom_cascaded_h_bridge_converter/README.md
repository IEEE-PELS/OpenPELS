# Statcom Cascaded H Bridge Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/statcom_cascaded_h_bridge_converter/statcom_cascaded_h_bridge_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/statcom_cascaded_h_bridge_converter/statcom_cascaded_h_bridge_converter.plecs` | `plecs_statcom_cascaded_h_bridge_converter.cir` |
| Conversion class | Native S/D reduced STATCOM equivalent | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=15000`<br>`Vg_pk={15000/sqrt(3)*sqrt(2)}`<br>`Fline=50`<br>`Fsw=300`<br>`Tsw={1/Fsw}`<br>`M=0.72`<br>`EnableTime=2m`<br>`Lf=15m`<br>`Rf=5`<br>`Pi=3.141592653589793` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=20m`<br>`Tstep=40u`<br>`Tstart=0`<br>`Maxstep=5u` |
| Power-stage values | PLECS-derived or current deck default | `Vdc=15000`<br>`Vg_pk={15000/sqrt(3)*sqrt(2)}`<br>`Fline=50`<br>`Fsw=300`<br>`Tsw={1/Fsw}`<br>`M=0.72`<br>`EnableTime=2m`<br>`Lf=15m`<br>`Rf=5`<br>`Pi=3.141592653589793` |
| Simulation span | deck default | `Tstop=20m`<br>`Tstep=40u`<br>`Tstart=0`<br>`Maxstep=5u` |

STATCOM cascaded H-bridge converter reduced to a native S/D grid inverter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_statcom_cascaded_h_bridge_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_statcom_cascaded_h_bridge_converter.csv` - CSV output containing `time`, `v(gah)`, `v(gbh)`, `v(gch)`, `v(pole_a,pole_b)`, `v(pole_b,pole_c)`, `i(La)`, `i(Lb)`, `i(Lc)`, `v(dc_p,dc_n)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_statcom_cascaded_h_bridge_converter.cir
```

![Simulated waveforms](results/plecs_statcom_cascaded_h_bridge_converter_waveforms.png)

- Data: `results/plecs_statcom_cascaded_h_bridge_converter.csv`
- Preview: `results/plecs_statcom_cascaded_h_bridge_converter_waveforms.png`
- Plotted signals: `v(pole_a,pole_b)`, `v(pole_b,pole_c)`, `v(dc_p,dc_n)`, `i(Lc)`, `i(La)`
- CSV rows: `15613`
