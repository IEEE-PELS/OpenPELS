# Thyristor Converter 6 Pulse ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/thyristor_converter_6_pulse/thyristor_converter_6_pulse.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/thyristor_converter_6_pulse/thyristor_converter_6_pulse.plecs` | `plecs_thyristor_converter_6_pulse.cir` |
| Conversion class | Behavioral power model | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vph_peak=170` |
| Switching and timing | PLECS-derived or current deck default | `Fline=50`<br>`Tstop=100m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=2u` |
| Power-stage values | PLECS-derived or current deck default | `Lsource=1m`<br>`Ldc=20m`<br>`Rload=1` |
| Simulation span | deck default | `Tstop=100m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=2u` |

6-pulse thyristor converter with PI current control for ngspice.

## Implementation notes

This deck is currently a behavioral power-stage conversion: the main switching or rectifier devices are implemented with `B` current branches. It is useful for waveform comparison, but it does not satisfy the strict native-switch/native-diode rule yet.

## Run

From this directory:

```bash
ngspice -b plecs_thyristor_converter_6_pulse.cir
```

Generated files are written under `results/`:

- `results/plecs_thyristor_converter_6_pulse.csv` - CSV output containing `time`, `v(vab)`, `v(vbc)`, `v(vca)`, `v(vdc)`, `v(idc)`, `v(iref)`, `v(ierr)`, `v(alpha)`, `v(alpha_raw)`, `v(vavg_ideal)`, `v(iavg_target)`, `v(ia)`, `v(ib)`, and additional vectors from the deck.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_thyristor_converter_6_pulse.cir
```

![Simulated waveforms](results/plecs_thyristor_converter_6_pulse_waveforms.png)

- Data: `results/plecs_thyristor_converter_6_pulse.csv`
- Preview: `results/plecs_thyristor_converter_6_pulse_waveforms.png`
- Plotted signals: `v(vab)`, `v(vca)`, `v(vbc)`, `v(iavg_target)`, `v(ib)`
- CSV rows: `5001`
