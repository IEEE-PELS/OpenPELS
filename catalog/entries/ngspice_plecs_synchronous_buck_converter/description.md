# Synchronous Buck Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/synchronous_buck_converter/synchronous_buck_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/synchronous_buck_converter/synchronous_buck_converter.plecs` | `plecs_synchronous_buck_converter.cir` |
| Conversion class | Native switch power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=12`<br>`Vref=5` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=250k`<br>`Tsw={1/Fsw}`<br>`Tstop=10m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=50n` |
| Power-stage values | PLECS-derived or current deck default | `Cout=15u`<br>`Lval=30u`<br>`Rswload=5`<br>`Fload=200` |
| Simulation span | deck default | `Tstop=10m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=50n` |

Synchronous buck converter for ngspice.

## Implementation notes

The switching path uses native ngspice `S` devices; no native diode is needed in this simplified power path. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_synchronous_buck_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_synchronous_buck_converter.csv` - CSV output containing `time`, `v(vout)`, `v(i_l)`, `v(load_on)`, `v(load_i)`, `v(err)`, `v(duty)`, `v(soft)`, `v(pid_sat)`, `v(gate_hi)`, `v(gate_lo)`, `v(sw)`, `v(kd_trace)`, `v(kf_trace)`, and additional vectors from the deck.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_synchronous_buck_converter.cir
```

![Simulated waveforms](results/plecs_synchronous_buck_converter_waveforms.png)

- Data: `results/plecs_synchronous_buck_converter.csv`
- Preview: `results/plecs_synchronous_buck_converter_waveforms.png`
- Plotted signals: `v(sw)`, `v(err)`, `v(vout)`, `v(i_l)`, `v(duty)`, `v(gate_hi)`
- CSV rows: `5001`
