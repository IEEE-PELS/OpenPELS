# Buck Converter With Peak Current Control ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/buck_converter_with_peak_current_control/buck_converter_with_peak_current_control.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/buck_converter_with_peak_current_control/buck_converter_with_peak_current_control.plecs` | `plecs_buck_converter_with_peak_current_control.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=24`<br>`Vref=12` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=50k`<br>`Duty={Vref/Vin}`<br>`Tstop=6m`<br>`Tstep=0.25u`<br>`Tstart=0`<br>`Maxstep=80n` |
| Power-stage values | PLECS-derived or current deck default | `Lval=33u`<br>`Cout=100u`<br>`Rload=5`<br>`Rdiode=2m` |
| Simulation span | deck default | `Tstop=6m`<br>`Tstep=0.25u`<br>`Tstart=0`<br>`Maxstep=80n` |

Buck converter with peak current control for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. The detailed PLECS controller is reduced to a stable PWM or feed-forward control approximation while preserving the native power circuit.

## Run

From this directory:

```bash
ngspice -b plecs_buck_converter_with_peak_current_control.cir
```

Generated files are written under `results/`:

- `results/plecs_buck_converter_with_peak_current_control.csv` - CSV output containing `time`, `v(gate)`, `v(duty)`, `v(sw)`, `v(out)`, `i(L1)`, `i(Vdc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_buck_converter_with_peak_current_control.cir
```

![Simulated waveforms](results/plecs_buck_converter_with_peak_current_control_waveforms.png)

- Data: `results/plecs_buck_converter_with_peak_current_control.csv`
- Preview: `results/plecs_buck_converter_with_peak_current_control_waveforms.png`
- Plotted signals: `v(sw)`, `v(out)`, `i(L1)`, `i(Vdc)`, `v(gate)`
- CSV rows: `87375`
