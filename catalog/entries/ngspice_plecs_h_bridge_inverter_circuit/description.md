# H Bridge Inverter Circuit ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/h_bridge_inverter_circuit/h_bridge_inverter_circuit.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/h_bridge_inverter_circuit/h_bridge_inverter_circuit.plecs` | `plecs_h_bridge_inverter_circuit.cir` |
| Conversion class | Native switch power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=10` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=100m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=2u` |
| Power-stage values | PLECS-derived or current deck default | `Rload=1`<br>`Lload=1m`<br>`Rdiode=5m` |
| Simulation span | deck default | `Tstop=100m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=2u` |

H-bridge inverter circuit for ngspice.

## Implementation notes

The switching path uses native ngspice `S` devices; no native diode is needed in this simplified power path. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_h_bridge_inverter_circuit.cir
```

Generated files are written under `results/`:

- `results/plecs_h_bridge_inverter_circuit.csv` - CSV output containing `time`, `v(ga)`, `v(gb)`, `v(a,b)`, `v(a,dc_n)`, `v(b,dc_n)`, `i(Lload)`, `i(Vbus)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_h_bridge_inverter_circuit.cir
```

![Simulated waveforms](results/plecs_h_bridge_inverter_circuit_waveforms.png)

- Data: `results/plecs_h_bridge_inverter_circuit.csv`
- Preview: `results/plecs_h_bridge_inverter_circuit_waveforms.png`
- Plotted signals: `v(a,b)`, `v(b,dc_n)`, `v(a,dc_n)`, `i(Lload)`, `i(Vbus)`
- CSV rows: `50501`
