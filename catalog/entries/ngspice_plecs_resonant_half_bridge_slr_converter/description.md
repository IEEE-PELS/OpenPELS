# Resonant Half Bridge SLR Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/resonant_half_bridge_slr_converter/resonant_half_bridge_slr_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/resonant_half_bridge_slr_converter/resonant_half_bridge_slr_converter.plecs` | `plecs_resonant_half_bridge_slr_converter.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | not explicitly parameterized |
| Switching and timing | PLECS-derived or current deck default | `Fsw=3k`<br>`Duty=0.45`<br>`Tstop=3m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=80n` |
| Power-stage values | PLECS-derived or current deck default | `Lr=20u`<br>`Cr=50u`<br>`Cf=1m`<br>`Rload=0.5`<br>`Rdiode=20m` |
| Simulation span | deck default | `Tstop=3m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=80n` |

Half-bridge series-load resonant converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices.

## Run

From this directory:

```bash
ngspice -b plecs_resonant_half_bridge_slr_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_resonant_half_bridge_slr_converter.csv` - CSV output containing `time`, `v(g_hi)`, `v(g_lo)`, `v(hb)`, `v(tank)`, `v(out_p,out_n)`, `i(Lr)`, `i(Vpos)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_resonant_half_bridge_slr_converter.cir
```

![Simulated waveforms](results/plecs_resonant_half_bridge_slr_converter_waveforms.png)

- Data: `results/plecs_resonant_half_bridge_slr_converter.csv`
- Preview: `results/plecs_resonant_half_bridge_slr_converter_waveforms.png`
- Plotted signals: `v(hb)`, `v(tank)`, `v(out_p,out_n)`, `i(Vpos)`, `i(Lr)`
- CSV rows: `40541`
