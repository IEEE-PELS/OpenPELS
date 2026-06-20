# Low Pass Filter Circuits ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/low_pass_filter_circuits/low_pass_filter_circuits.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/low_pass_filter_circuits/low_pass_filter_circuits.plecs` | `plecs_low_pass_filter_circuits.cir` |
| Conversion class | Passive/native circuit | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | not explicitly parameterized |
| Switching and timing | PLECS-derived or current deck default | `Tstop=10m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=2u` |
| Power-stage values | PLECS-derived or current deck default | not explicitly parameterized |
| Simulation span | deck default | `Tstop=10m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=2u` |

Low-pass filter circuits for ngspice.

## Implementation notes

This is a passive/analog circuit deck. It has no switching power devices to translate, so the native implementation is made from passive ngspice elements and analysis commands.

## Run

From this directory:

```bash
ngspice -b plecs_low_pass_filter_circuits.cir
```

Generated files are written under `results/`:

- `results/plecs_low_pass_filter_circuits.csv` - CSV output containing `time`, `v(in1)`, `v(out_bessel)`, `v(out_simplified)`, `v(n11)`, `v(n12)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_low_pass_filter_circuits.cir
```

![Simulated waveforms](results/plecs_low_pass_filter_circuits_waveforms.png)

- Data: `results/plecs_low_pass_filter_circuits.csv`
- Preview: `results/plecs_low_pass_filter_circuits_waveforms.png`
- Plotted signals: `v(out_simplified)`, `v(out_bessel)`, `v(n12)`, `v(in1)`
- CSV rows: `5045`
