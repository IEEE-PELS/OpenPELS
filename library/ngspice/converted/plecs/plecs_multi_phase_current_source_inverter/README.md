# Multi Phase Current Source Inverter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/multi_phase_current_source_inverter/multi_phase_current_source_inverter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/multi_phase_current_source_inverter/multi_phase_current_source_inverter.plecs` | `plecs_multi_phase_current_source_inverter.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=250`<br>`Idc=5`<br>`Fline=50`<br>`Fsw=50k`<br>`Tsw={1/Fsw}`<br>`Cf=1u`<br>`Ro=11`<br>`Lo=200u`<br>`Pi=3.141592653589793`<br>`Rsw_on=30m` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=8m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=250n` |
| Power-stage values | PLECS-derived or current deck default | `Vdc=250`<br>`Idc=5`<br>`Fline=50`<br>`Fsw=50k`<br>`Tsw={1/Fsw}`<br>`Cf=1u`<br>`Ro=11`<br>`Lo=200u`<br>`Pi=3.141592653589793`<br>`Rsw_on=30m` |
| Simulation span | deck default | `Tstop=8m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=250n` |

Three-phase current-source inverter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_multi_phase_current_source_inverter.cir
```

Generated files are written under `results/`:

- `results/plecs_multi_phase_current_source_inverter.csv` - CSV output containing `time`, `v(gap)`, `v(gbp)`, `v(gcp)`, `v(phase_a)`, `v(phase_b)`, `v(phase_c)`, `i(Ldc)`, `i(La)`, `i(Lb)`, `i(Lc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_multi_phase_current_source_inverter.cir
```

![Simulated waveforms](results/plecs_multi_phase_current_source_inverter_waveforms.png)

- Data: `results/plecs_multi_phase_current_source_inverter.csv`
- Preview: `results/plecs_multi_phase_current_source_inverter_waveforms.png`
- Plotted signals: `v(phase_a)`, `v(phase_c)`, `v(phase_b)`, `i(La)`, `i(Ldc)`
- CSV rows: `32788`
