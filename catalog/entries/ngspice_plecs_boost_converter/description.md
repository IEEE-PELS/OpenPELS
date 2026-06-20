# Boost Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/boost_converter/boost_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/boost_converter/boost_converter.plecs` | `plecs_boost_converter.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=10` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=5k`<br>`Duty=0.3`<br>`Tstop=10m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=0.2u` |
| Power-stage values | PLECS-derived or current deck default | `Lval=100u`<br>`Cout=200u`<br>`Rload=4`<br>`Rdiode=1m` |
| Simulation span | deck default | `Tstop=10m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=0.2u` |

Open-loop boost converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices.

## Run

From this directory:

```bash
ngspice -b plecs_boost_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_boost_converter.csv` - CSV output containing `time`, `v(gate)`, `v(vin)`, `v(sw)`, `v(out)`, `i(L1)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_boost_converter.cir
```

![Simulated waveforms](results/plecs_boost_converter_waveforms.png)

- Data: `results/plecs_boost_converter.csv`
- Preview: `results/plecs_boost_converter_waveforms.png`
- Plotted signals: `v(sw)`, `v(out)`, `i(L1)`, `v(gate)`
- CSV rows: `51908`
