# Thyristor Chopper Circuit ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/thyristor_chopper_circuit/thyristor_chopper_circuit.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/thyristor_chopper_circuit/thyristor_chopper_circuit.plecs` | `plecs_thyristor_chopper_circuit.cir` |
| Conversion class | Native switch power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vac=1` |
| Switching and timing | PLECS-derived or current deck default | `Fline=50`<br>`Duty=0.05`<br>`Tstop=50m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=2u` |
| Power-stage values | PLECS-derived or current deck default | `Lval=10m`<br>`Rload=1` |
| Simulation span | deck default | `Tstop=50m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=2u` |

Thyristor chopper circuit for ngspice.

## Implementation notes

The switching path uses native ngspice `S` devices; no native diode is needed in this simplified power path. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_thyristor_chopper_circuit.cir
```

Generated files are written under `results/`:

- `results/plecs_thyristor_chopper_circuit.csv` - CSV output containing `time`, `v(src)`, `v(gate)`, `v(ctrl)`, `v(vload)`, `v(i_load)`, `i(L1)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_thyristor_chopper_circuit.cir
```

![Simulated waveforms](results/plecs_thyristor_chopper_circuit_waveforms.png)

- Data: `results/plecs_thyristor_chopper_circuit.csv`
- Preview: `results/plecs_thyristor_chopper_circuit_waveforms.png`
- Plotted signals: `v(src)`, `v(vload)`, `v(ctrl)`, `v(i_load)`, `v(gate)`
- CSV rows: `2501`
