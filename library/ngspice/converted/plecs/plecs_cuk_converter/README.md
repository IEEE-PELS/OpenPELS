# Cuk Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/cuk_converter/cuk_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/cuk_converter/cuk_converter.plecs` | `plecs_cuk_converter.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=10` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=5k`<br>`Duty=0.6`<br>`Tstop=10m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=0.2u` |
| Power-stage values | PLECS-derived or current deck default | `L1val=200u`<br>`L2val=100u`<br>`C1val=100u`<br>`C2val=1000u`<br>`Rload=1`<br>`Rdiode=1m` |
| Simulation span | deck default | `Tstop=10m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=0.2u` |

Open-loop inverting Cuk converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices.

## Run

From this directory:

```bash
ngspice -b plecs_cuk_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_cuk_converter.csv` - CSV output containing `time`, `v(gate)`, `v(vinp)`, `v(sw)`, `v(xfer)`, `v(out)`, `v(sw,xfer)`, `i(L1)`, `i(L2)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_cuk_converter.cir
```

![Simulated waveforms](results/plecs_cuk_converter_waveforms.png)

- Data: `results/plecs_cuk_converter.csv`
- Preview: `results/plecs_cuk_converter_waveforms.png`
- Plotted signals: `v(sw)`, `v(sw,xfer)`, `v(xfer)`, `i(L1)`, `i(L2)`, `v(gate)`
- CSV rows: `60028`
