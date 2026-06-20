# Buck Converter With Parameter Sweep ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/buck_converter_with_parameter_sweep/buck_converter_with_parameter_sweep.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/buck_converter_with_parameter_sweep/buck_converter_with_parameter_sweep.plecs` | `plecs_buck_converter_with_parameter_sweep.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=28`<br>`Vref=12` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=100k`<br>`Duty={Vref/Vin}`<br>`Tstop=5m`<br>`Tstep=0.2u`<br>`Tstart=0`<br>`Maxstep=50n` |
| Power-stage values | PLECS-derived or current deck default | `Cout=500u`<br>`Rload=6`<br>`Rdiode=2m` |
| Simulation span | deck default | `Tstop=5m`<br>`Tstep=0.2u`<br>`Tstart=0`<br>`Maxstep=50n` |

Buck converter with parameter sweep for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices.

## Run

From this directory:

```bash
ngspice -b plecs_buck_converter_with_parameter_sweep.cir
```

Generated files are written under `results/`:

- `results/plecs_buck_converter_with_parameter_sweep.csv` - CSV output containing `time`, `v(gate)`, `v(sw)`, `v(out)`, `i(L1)`, `i(Vdc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_buck_converter_with_parameter_sweep.cir
```

![Simulated waveforms](results/plecs_buck_converter_with_parameter_sweep_waveforms.png)

- Data: `results/plecs_buck_converter_with_parameter_sweep.csv`
- Preview: `results/plecs_buck_converter_with_parameter_sweep_waveforms.png`
- Plotted signals: `v(sw)`, `v(out)`, `i(L1)`, `i(Vdc)`, `v(gate)`
- CSV rows: `113208`
