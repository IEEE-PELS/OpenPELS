# Thyristor Converter 2 Pulse ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/thyristor_converter_2_pulse/thyristor_converter_2_pulse.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/thyristor_converter_2_pulse/thyristor_converter_2_pulse.plecs` | `plecs_thyristor_converter_2_pulse.cir` |
| Conversion class | Behavioral power model | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | not explicitly parameterized |
| Switching and timing | PLECS-derived or current deck default | `Fline=50`<br>`Tstop=250m`<br>`Tstep=50u`<br>`Tstart=0`<br>`Maxstep=5u` |
| Power-stage values | PLECS-derived or current deck default | `Lsource=1m`<br>`Lload=0.1`<br>`Rload=5` |
| Simulation span | deck default | `Tstop=250m`<br>`Tstep=50u`<br>`Tstart=0`<br>`Maxstep=5u` |

2-pulse thyristor converter for ngspice.

## Implementation notes

This deck is currently a behavioral power-stage conversion: the main switching or rectifier devices are implemented with `B` current branches. It is useful for waveform comparison, but it does not satisfy the strict native-switch/native-diode rule yet.

## Run

From this directory:

```bash
ngspice -b plecs_thyristor_converter_2_pulse.cir
```

Generated files are written under `results/`:

- `results/plecs_thyristor_converter_2_pulse.csv` - CSV output containing `time`, `v(vac)`, `v(vline)`, `v(gate_p)`, `v(gate_n)`, `v(pair_p)`, `v(pair_n)`, `v(state)`, `v(enable)`, `v(vdc)`, `v(i_load)`, `v(vavg_ideal)`, `v(iavg_ideal)`, `v(source_l)`, and additional vectors from the deck.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_thyristor_converter_2_pulse.cir
```

![Simulated waveforms](results/plecs_thyristor_converter_2_pulse_waveforms.png)

- Data: `results/plecs_thyristor_converter_2_pulse.csv`
- Preview: `results/plecs_thyristor_converter_2_pulse_waveforms.png`
- Plotted signals: `v(vac)`, `v(vline)`, `v(vdc)`, `v(i_load)`, `v(state)`, `v(gate_p)`
- CSV rows: `5001`
