# Resonant Full Bridge SLR Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/resonant_full_bridge_slr_converter/resonant_full_bridge_slr_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/resonant_full_bridge_slr_converter/resonant_full_bridge_slr_converter.plecs` | `plecs_resonant_full_bridge_slr_converter.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=10` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=8k`<br>`Duty=0.4`<br>`Tstop=3m`<br>`Tstep=0.25u`<br>`Tstart=0`<br>`Maxstep=40n` |
| Power-stage values | PLECS-derived or current deck default | `Lr=20u`<br>`Cr=50u`<br>`Cf=1m`<br>`Rload=0.5`<br>`Csnub=5u`<br>`Rdiode=5m` |
| Simulation span | deck default | `Tstop=3m`<br>`Tstep=0.25u`<br>`Tstart=0`<br>`Maxstep=40n` |

Full-bridge series-load resonant converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_resonant_full_bridge_slr_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_resonant_full_bridge_slr_converter.csv` - CSV output containing `time`, `v(g1)`, `v(g2)`, `v(a,b)`, `v(tank,b)`, `v(out_p,out_n)`, `i(Lr)`, `i(Vbus)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_resonant_full_bridge_slr_converter.cir
```

![Simulated waveforms](results/plecs_resonant_full_bridge_slr_converter_waveforms.png)

- Data: `results/plecs_resonant_full_bridge_slr_converter.csv`
- Preview: `results/plecs_resonant_full_bridge_slr_converter_waveforms.png`
- Plotted signals: `v(a,b)`, `v(out_p,out_n)`, `v(g1)`, `i(Vbus)`, `i(Lr)`
- CSV rows: `81121`
