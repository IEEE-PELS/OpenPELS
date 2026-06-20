# Flyback Converter With Analog Controls ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/flyback_converter_with_analog_controls/flyback_converter_with_analog_controls.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/flyback_converter_with_analog_controls/flyback_converter_with_analog_controls.plecs` | `plecs_flyback_converter_with_analog_controls.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=165`<br>`Vref=5` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=20k`<br>`Tsw={1/Fsw}`<br>`Tstop=2m`<br>`Tstep=1u`<br>`Tstart=0`<br>`Maxstep=100n` |
| Power-stage values | PLECS-derived or current deck default | `Lmag=100u`<br>`L15={Lmag*(N15/Np)^2}`<br>`L5={Lmag*(N5/Np)^2}`<br>`C15=100u`<br>`Cn15=100u`<br>`C5=500u`<br>`Load_step_time=1m`<br>`Cmd_min=0`<br>`Cmd_max=0.2`<br>`Rdiode=1m` |
| Simulation span | deck default | `Tstop=2m`<br>`Tstep=1u`<br>`Tstart=0`<br>`Maxstep=100n` |

Three-output flyback converter with analog controls for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_flyback_converter_with_analog_controls.cir
```

Generated files are written under `results/`:

- `results/plecs_flyback_converter_with_analog_controls.csv` - CSV output containing `time`, `v(gate)`, `v(cmd)`, `v(carrier)`, `v(verr)`, `v(vin)`, `v(sw)`, `i(Lpri)`, `v(v15)`, `v(vn15)`, `v(v5)`, `v(load_ctl)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_flyback_converter_with_analog_controls.cir
```

![Simulated waveforms](results/plecs_flyback_converter_with_analog_controls_waveforms.png)

- Data: `results/plecs_flyback_converter_with_analog_controls.csv`
- Preview: `results/plecs_flyback_converter_with_analog_controls_waveforms.png`
- Plotted signals: `v(sw)`, `v(vn15)`, `v(v15)`, `i(Lpri)`, `v(carrier)`, `v(gate)`
- CSV rows: `2001`
