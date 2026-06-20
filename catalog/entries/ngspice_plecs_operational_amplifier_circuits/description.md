# Operational Amplifier Circuits ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/operational_amplifier_circuits/operational_amplifier_circuits.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/operational_amplifier_circuits/operational_amplifier_circuits.plecs` | `plecs_operational_amplifier_circuits.cir` |
| Conversion class | Behavioral model | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | not explicitly parameterized |
| Switching and timing | PLECS-derived or current deck default | `Fline=50`<br>`Tstop=100m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=2u` |
| Power-stage values | PLECS-derived or current deck default | not explicitly parameterized |
| Simulation span | deck default | `Tstop=100m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=2u` |

Operational amplifier circuits for ngspice.

## Implementation notes

This deck is intentionally behavioral: the op-amp functions are represented with `B` sources rather than transistor-level native device models.

## Run

From this directory:

```bash
ngspice -b plecs_operational_amplifier_circuits.cir
```

Generated files are written under `results/`:

- `results/plecs_operational_amplifier_circuits.csv` - CSV output containing `time`, `v(mv_out)`, `v(mv_cap)`, `v(int_input)`, `v(int_output)`, `v(diff_input)`, `v(diff_output)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_operational_amplifier_circuits.cir
```

![Simulated waveforms](results/plecs_operational_amplifier_circuits_waveforms.png)

- Data: `results/plecs_operational_amplifier_circuits.csv`
- Preview: `results/plecs_operational_amplifier_circuits_waveforms.png`
- Plotted signals: `v(mv_out)`, `v(mv_cap)`, `v(diff_input)`, `v(int_output)`, `v(int_input)`
- CSV rows: `5001`
