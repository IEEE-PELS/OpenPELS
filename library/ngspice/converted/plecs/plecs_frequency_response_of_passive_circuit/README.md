# Frequency Response Of Passive Circuit ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/frequency_response_of_passive_circuit/frequency_response_of_passive_circuit.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/frequency_response_of_passive_circuit/frequency_response_of_passive_circuit.plecs` | `plecs_frequency_response_of_passive_circuit.cir` |
| Conversion class | Passive/native circuit | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | not explicitly parameterized |
| Switching and timing | PLECS-derived or current deck default | not explicitly parameterized |
| Power-stage values | PLECS-derived or current deck default | `Cval={1/(2*Pi*Rval*Fc)}` |
| Simulation span | deck default | not explicitly parameterized |

Frequency response of passive circuit for ngspice.

## Implementation notes

This is a passive/analog circuit deck. It has no switching power devices to translate, so the native implementation is made from passive ngspice elements and analysis commands.

## Run

From this directory:

```bash
ngspice -b plecs_frequency_response_of_passive_circuit.cir
```

Generated files are written under `results/`:

- `results/plecs_frequency_response_of_passive_circuit.csv` - CSV output containing `v(in)`, `v(out)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_frequency_response_of_passive_circuit.cir
```

![Simulated waveforms](results/plecs_frequency_response_of_passive_circuit_waveforms.png)

- Data: `results/plecs_frequency_response_of_passive_circuit.csv`
- Preview: `results/plecs_frequency_response_of_passive_circuit_waveforms.png`
- Plotted signals: `gain_phase_deg`, `gain_db`, `gain_mag`
- CSV rows: `50`
