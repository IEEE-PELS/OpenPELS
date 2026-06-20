# Buck Boost Converters ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/buck_boost_converters/buck_boost_converters.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/buck_boost_converters/buck_boost_converters.plecs` | `plecs_buck_boost_converters.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=10` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=5k`<br>`Duty=0.3`<br>`Tstop=10m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=0.2u` |
| Power-stage values | PLECS-derived or current deck default | `Lval=200u`<br>`Cout=400u`<br>`Rload=3`<br>`Rdiode=1m` |
| Simulation span | deck default | `Tstop=10m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=0.2u` |

Open-loop buck-boost converter pair for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices.

## Run

From this directory:

```bash
ngspice -b plecs_buck_boost_converters.cir
```

Generated files are written under `results/`:

- `results/plecs_buck_boost_converters.csv` - CSV output containing `time`, `v(gate)`, `v(inv_sw)`, `v(inv_out)`, `i(Linv)`, `v(noninv_left)`, `v(noninv_right)`, `v(noninv_out)`, `i(Lnoninv)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_buck_boost_converters.cir
```

![Simulated waveforms](results/plecs_buck_boost_converters_waveforms.png)

- Data: `results/plecs_buck_boost_converters.csv`
- Preview: `results/plecs_buck_boost_converters_waveforms.png`
- Plotted signals: `v(noninv_left)`, `v(noninv_right)`, `v(noninv_out)`, `v(inv_sw)`, `i(Linv)`, `v(gate)`
- CSV rows: `52744`
