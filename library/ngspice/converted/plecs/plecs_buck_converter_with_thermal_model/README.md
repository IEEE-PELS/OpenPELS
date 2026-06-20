# Buck Converter With Thermal Model ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/buck_converter_with_thermal_model/buck_converter_with_thermal_model.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/buck_converter_with_thermal_model/buck_converter_with_thermal_model.plecs` | `plecs_buck_converter_with_thermal_model.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=500` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=25k`<br>`Duty=0.5`<br>`Tstop=8m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=100n` |
| Power-stage values | PLECS-derived or current deck default | `Lval=1.2m`<br>`Cout=100u`<br>`Rload=4`<br>`Rdiode=20m` |
| Simulation span | deck default | `Tstop=8m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=100n` |

Buck converter with thermal model for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_buck_converter_with_thermal_model.cir
```

Generated files are written under `results/`:

- `results/plecs_buck_converter_with_thermal_model.csv` - CSV output containing `time`, `v(gate)`, `v(sw)`, `v(out)`, `v(psw)`, `v(pdiode)`, `i(L1)`, `i(Vdc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_buck_converter_with_thermal_model.cir
```

![Simulated waveforms](results/plecs_buck_converter_with_thermal_model_waveforms.png)

- Data: `results/plecs_buck_converter_with_thermal_model.csv`
- Preview: `results/plecs_buck_converter_with_thermal_model_waveforms.png`
- Plotted signals: `v(sw)`, `v(out)`, `v(psw)`, `i(L1)`, `i(Vdc)`, `v(gate)`
- CSV rows: `84669`
