# Forward Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/forward_converter/forward_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/forward_converter/forward_converter.plecs` | `plecs_forward_converter.cir` |
| Conversion class | Native S/D reduced equivalent | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=20` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=5k`<br>`Duty=0.6`<br>`Tsw={1/Fsw}`<br>`Tstop=2m`<br>`Tstep=1u`<br>`Tstart=0`<br>`Maxstep=100n` |
| Power-stage values | PLECS-derived or current deck default | `Lmag=100u`<br>`Lout=50u`<br>`Cout=400u`<br>`Rload=1`<br>`Rdiode=20m` |
| Simulation span | deck default | `Tstop=2m`<br>`Tstep=1u`<br>`Tstart=0`<br>`Maxstep=100n` |

Single-transistor forward converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. The switch devices are native S/D, but the transformer is represented as a reduced secondary-referred forward-converter equivalent. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_forward_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_forward_converter.csv` - CSV output containing `time`, `v(gate)`, `v(sw)`, `v(out)`, `v(vout_ideal)`, `i(L1)`, `i(Vsense_T1)`, `i(Vsense_D1)`, `i(Vsense_D2)`, `i(Vsense_D3)`, `i(Lm)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_forward_converter.cir
```

![Simulated waveforms](results/plecs_forward_converter_waveforms.png)

- Data: `results/plecs_forward_converter.csv`
- Preview: `results/plecs_forward_converter_waveforms.png`
- Plotted signals: `v(sw)`, `v(out)`, `i(Lm)`, `i(Vsense_D1)`, `v(gate)`
- CSV rows: `2001`
