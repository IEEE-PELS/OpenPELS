# Diode Rectifier ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/diode_rectifier/diode_rectifier.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/diode_rectifier/diode_rectifier.plecs` | `plecs_diode_rectifier.cir` |
| Conversion class | Native diode rectifier | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vac=120` |
| Switching and timing | PLECS-derived or current deck default | `Fline=60`<br>`Tstop=200m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=5u` |
| Power-stage values | PLECS-derived or current deck default | `Lval=50m`<br>`Cval=500u`<br>`Rload=2.5`<br>`Rdiode=1m` |
| Simulation span | deck default | `Tstop=200m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=5u` |

Single-phase diode rectifier for ngspice.

## Implementation notes

The rectifier path uses native ngspice `D` diodes; no controlled switch is present. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_diode_rectifier.cir
```

Generated files are written under `results/`:

- `results/plecs_diode_rectifier.csv` - CSV output containing `time`, `v(vin)`, `v(vrect)`, `v(iin)`, `v(vout)`, `i(L1)`, `v(out)`, `v(rect_p)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_diode_rectifier.cir
```

![Simulated waveforms](results/plecs_diode_rectifier_waveforms.png)

- Data: `results/plecs_diode_rectifier.csv`
- Preview: `results/plecs_diode_rectifier_waveforms.png`
- Plotted signals: `v(vin)`, `v(vrect)`, `v(vout)`, `v(iin)`, `i(L1)`
- CSV rows: `10001`
