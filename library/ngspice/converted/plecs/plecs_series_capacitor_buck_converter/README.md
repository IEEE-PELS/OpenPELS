# Series Capacitor Buck Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/series_capacitor_buck_converter/series_capacitor_buck_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/series_capacitor_buck_converter/series_capacitor_buck_converter.plecs` | `plecs_series_capacitor_buck_converter.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=12`<br>`Vout_ref=1.2` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=2Meg`<br>`Tsw={1/Fsw}`<br>`Tstop=7m`<br>`Tstep=200n`<br>`Tstart=0`<br>`Maxstep=20n` |
| Power-stage values | PLECS-derived or current deck default | `Cin=10u`<br>`Cser=2.2u`<br>`Lphase=220n`<br>`Cout=200u`<br>`R_Cout=10m`<br>`Cfb=22n` |
| Simulation span | deck default | `Tstop=7m`<br>`Tstep=200n`<br>`Tstart=0`<br>`Maxstep=20n` |

Series capacitor buck converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_series_capacitor_buck_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_series_capacitor_buck_converter.csv` - CSV output containing `time`, `v(out)`, `v(load_v)`, `v(i_total)`, `v(i_l1)`, `v(i_l2)`, `v(vcser)`, `v(icser)`, `v(vswa)`, `v(vswb)`, `v(vfb)`, `v(duty)`, `v(pwm)`, `v(g1)`, and additional vectors from the deck.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_series_capacitor_buck_converter.cir
```

![Simulated waveforms](results/plecs_series_capacitor_buck_converter_waveforms.png)

- Data: `results/plecs_series_capacitor_buck_converter.csv`
- Preview: `results/plecs_series_capacitor_buck_converter_waveforms.png`
- Plotted signals: `v(vcser)`, `v(vswa)`, `v(vswb)`, `v(icser)`, `v(i_total)`, `v(pwm)`, `v(duty)`
- CSV rows: `35001`
