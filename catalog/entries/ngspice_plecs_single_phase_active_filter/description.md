# Single Phase Active Filter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/single_phase_active_filter/single_phase_active_filter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/single_phase_active_filter/single_phase_active_filter.plecs` | `plecs_single_phase_active_filter.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vac_pk={220*sqrt(2)}`<br>`Fline=50`<br>`Vdc=400`<br>`Fsw=10k`<br>`Tsw={1/Fsw}`<br>`Lload=10m`<br>`Rload=20`<br>`Cload=2m`<br>`Linj=1m`<br>`Rinj=1` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=80u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Vac_pk={220*sqrt(2)}`<br>`Fline=50`<br>`Vdc=400`<br>`Fsw=10k`<br>`Tsw={1/Fsw}`<br>`Lload=10m`<br>`Rload=20`<br>`Cload=2m`<br>`Linj=1m`<br>`Rinj=1` |
| Simulation span | deck default | `Tstop=80u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Single-phase active filter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_single_phase_active_filter.cir
```

Generated files are written under `results/`:

- `results/plecs_single_phase_active_filter.csv` - CSV output containing `time`, `v(line)`, `v(i_line)`, `v(rect_p,rect_n)`, `v(pole_a,pole_b)`, `i(Linj)`, `v(gah)`, `v(gbh)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_single_phase_active_filter.cir
```

![Simulated waveforms](results/plecs_single_phase_active_filter_waveforms.png)

- Data: `results/plecs_single_phase_active_filter.csv`
- Preview: `results/plecs_single_phase_active_filter_waveforms.png`
- Plotted signals: `v(pole_a,pole_b)`, `v(line)`, `v(gah)`, `i(Linj)`, `v(i_line)`
- CSV rows: `3273`
