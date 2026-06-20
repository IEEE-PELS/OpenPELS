# Three Phase Voltage Source Inverter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/three_phase_voltage_source_inverter/three_phase_voltage_source_inverter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/three_phase_voltage_source_inverter/three_phase_voltage_source_inverter.plecs` | `plecs_three_phase_voltage_source_inverter.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vg_rms=230`<br>`Vg_pk={Vg_rms*sqrt(2)}`<br>`Vdc=700` |
| Switching and timing | PLECS-derived or current deck default | `Fac=50`<br>`Fsw=10k`<br>`Tstop=30m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=250n`<br>`Tsw={1/Fsw}` |
| Power-stage values | PLECS-derived or current deck default | `Lg={0.1*Zb/(2*Pi*Fac)}`<br>`Rg={0.01*Zb}`<br>`Rdiode=50m` |
| Simulation span | deck default | `Tstop=30m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=250n` |

Three-phase voltage-source inverter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. The detailed PLECS controller is reduced to a stable PWM or feed-forward control approximation while preserving the native power circuit. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_three_phase_voltage_source_inverter.cir
```

Generated files are written under `results/`:

- `results/plecs_three_phase_voltage_source_inverter.csv` - CSV output containing `time`, `v(ga_hi)`, `v(gb_hi)`, `v(gc_hi)`, `v(pole_a,pole_b)`, `v(pole_b,pole_c)`, `i(L1)`, `i(L2)`, `i(L3)`, `i(Vbus)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_three_phase_voltage_source_inverter.cir
```

![Simulated waveforms](results/plecs_three_phase_voltage_source_inverter_waveforms.png)

- Data: `results/plecs_three_phase_voltage_source_inverter.csv`
- Preview: `results/plecs_three_phase_voltage_source_inverter_waveforms.png`
- Plotted signals: `v(pole_b,pole_c)`, `v(pole_a,pole_b)`, `v(ga_hi)`, `i(Vbus)`, `i(L3)`
- CSV rows: `120015`
