# Buck Converter With Loop Gain Analysis ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/buck_converter_with_loop_gain_analysis/buck_converter_with_loop_gain_analysis.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/buck_converter_with_loop_gain_analysis/buck_converter_with_loop_gain_analysis.plecs` | `plecs_buck_converter_with_loop_gain_analysis.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=28`<br>`Vref=15` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=100k`<br>`Duty={Vref/Vin}`<br>`Tstop=5m`<br>`Tstep=0.2u`<br>`Tstart=0`<br>`Maxstep=50n` |
| Power-stage values | PLECS-derived or current deck default | `Lval=50u`<br>`Cout=500u`<br>`Rload=3`<br>`Rdiode=2m` |
| Simulation span | deck default | `Tstop=5m`<br>`Tstep=0.2u`<br>`Tstart=0`<br>`Maxstep=50n` |

Buck converter with loop-gain analysis for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. The detailed PLECS controller is reduced to a stable PWM or feed-forward control approximation while preserving the native power circuit.

## Run

From this directory:

```bash
ngspice -b plecs_buck_converter_with_loop_gain_analysis.cir
```

Generated files are written under `results/`:

- `results/plecs_buck_converter_with_loop_gain_analysis.csv` - CSV output containing `time`, `v(gate)`, `v(duty)`, `v(sw)`, `v(out)`, `i(L1)`, `i(Vdc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_buck_converter_with_loop_gain_analysis.cir
```

![Simulated waveforms](results/plecs_buck_converter_with_loop_gain_analysis_waveforms.png)

- Data: `results/plecs_buck_converter_with_loop_gain_analysis.csv`
- Preview: `results/plecs_buck_converter_with_loop_gain_analysis_waveforms.png`
- Plotted signals: `v(sw)`, `v(out)`, `i(L1)`, `i(Vdc)`, `v(gate)`
- CSV rows: `125223`
