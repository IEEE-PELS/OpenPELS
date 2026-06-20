# Cycloconverter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/cycloconverter/cycloconverter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/cycloconverter/cycloconverter.plecs` | `plecs_cycloconverter.cir` |
| Conversion class | Native switch power stage, reduced firing control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin_pk=170`<br>`Fin=60`<br>`Fout=20`<br>`Rload=10`<br>`Lload=100m`<br>`Pi=3.141592653589793`<br>`Rsw_on=50m`<br>`Rsw_off=1e9`<br>`Rdiode=50m` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=120m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=2u` |
| Power-stage values | PLECS-derived or current deck default | `Vin_pk=170`<br>`Fin=60`<br>`Fout=20`<br>`Rload=10`<br>`Lload=100m`<br>`Pi=3.141592653589793`<br>`Rsw_on=50m`<br>`Rsw_off=1e9`<br>`Rdiode=50m` |
| Simulation span | deck default | `Tstop=120m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=2u` |

Cycloconverter for ngspice.

## Implementation notes

The main commutation path uses native ngspice `S` switches as bidirectional thyristor-equivalent paths. Behavioral `B` sources are retained only for firing, timing, and telemetry.

## Run

From this directory:

```bash
ngspice -b plecs_cycloconverter.cir
```

Generated files are written under `results/`:

- `results/plecs_cycloconverter.csv` - CSV output containing `time`, `v(ref)`, `v(out)`, `i(Lout)`, `v(ga)`, `v(gb)`, `v(gc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_cycloconverter.cir
```

![Simulated waveforms](results/plecs_cycloconverter_waveforms.png)

- Data: `results/plecs_cycloconverter.csv`
- Preview: `results/plecs_cycloconverter_waveforms.png`
- Plotted signals: `v(out)`, `v(ga)`, `v(gb)`, `i(Lout)`, `v(ref)`
- CSV rows: `60009`
