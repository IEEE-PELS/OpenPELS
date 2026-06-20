# Cascaded Multilevel Inverter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/cascaded_multilevel_inverter/cascaded_multilevel_inverter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/cascaded_multilevel_inverter/cascaded_multilevel_inverter.plecs` | `plecs_cascaded_multilevel_inverter.cir` |
| Conversion class | Native S/D reduced multilevel equivalent | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vcell=200`<br>`Fline=50`<br>`Fsw=10k`<br>`Tsw={1/Fsw}`<br>`M=0.82`<br>`Rg=10`<br>`Lg=10m`<br>`Pi=3.141592653589793`<br>`Rsw_on=30m`<br>`Rsw_off=1e9` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=10u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Vcell=200`<br>`Fline=50`<br>`Fsw=10k`<br>`Tsw={1/Fsw}`<br>`M=0.82`<br>`Rg=10`<br>`Lg=10m`<br>`Pi=3.141592653589793`<br>`Rsw_on=30m`<br>`Rsw_off=1e9` |
| Simulation span | deck default | `Tstop=10u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Cascaded multilevel inverter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_cascaded_multilevel_inverter.cir
```

Generated files are written under `results/`:

- `results/plecs_cascaded_multilevel_inverter.csv` - CSV output containing `time`, `v(ref_a)`, `v(ph_a_3)`, `v(ph_b_3)`, `v(ph_c_3)`, `i(La)`, `i(Lb)`, `i(Lc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_cascaded_multilevel_inverter.cir
```

![Simulated waveforms](results/plecs_cascaded_multilevel_inverter_waveforms.png)

- Data: `results/plecs_cascaded_multilevel_inverter.csv`
- Preview: `results/plecs_cascaded_multilevel_inverter_waveforms.png`
- Plotted signals: `v(ph_a_3)`, `v(ph_c_3)`, `v(ph_b_3)`, `i(La)`, `i(Lc)`, `v(ref_a)`
- CSV rows: `83`
