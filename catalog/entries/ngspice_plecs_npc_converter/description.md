# NPC Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/npc_converter/npc_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/npc_converter/npc_converter.plecs` | `plecs_npc_converter.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=400`<br>`Fline=50`<br>`Fsw=10k`<br>`Tsw={1/Fsw}`<br>`M=0.8`<br>`Lf=10m`<br>`Rf=100m`<br>`Vg_pk=230`<br>`Pi=3.141592653589793`<br>`Rsw_on=30m` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=50u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Vdc=400`<br>`Fline=50`<br>`Fsw=10k`<br>`Tsw={1/Fsw}`<br>`M=0.8`<br>`Lf=10m`<br>`Rf=100m`<br>`Vg_pk=230`<br>`Pi=3.141592653589793`<br>`Rsw_on=30m` |
| Simulation span | deck default | `Tstop=50u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Neutral-point-clamped converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_npc_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_npc_converter.csv` - CSV output containing `time`, `v(gap)`, `v(gbp)`, `v(gcp)`, `v(pole_a,pole_b)`, `v(pole_b,pole_c)`, `i(La)`, `i(Lb)`, `i(Lc)`, `v(dc_p,dc_n)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_npc_converter.cir
```

![Simulated waveforms](results/plecs_npc_converter_waveforms.png)

- Data: `results/plecs_npc_converter.csv`
- Preview: `results/plecs_npc_converter_waveforms.png`
- Plotted signals: `v(pole_b,pole_c)`, `v(pole_a,pole_b)`, `v(gbp)`, `i(Lb)`, `i(La)`
- CSV rows: `255`
