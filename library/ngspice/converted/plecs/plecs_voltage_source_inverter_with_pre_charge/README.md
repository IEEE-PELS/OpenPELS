# Voltage Source Inverter With Pre Charge ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/voltage_source_inverter_with_pre_charge/voltage_source_inverter_with_pre_charge.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/voltage_source_inverter_with_pre_charge/voltage_source_inverter_with_pre_charge.plecs` | `plecs_voltage_source_inverter_with_pre_charge.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vgrid=325` |
| Switching and timing | PLECS-derived or current deck default | `Fline=50`<br>`Fsw=5k`<br>`Tstop=60m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n`<br>`Tsw={1/Fsw}` |
| Power-stage values | PLECS-derived or current deck default | `Lf=10m`<br>`Rf=50m`<br>`Cdc=1m`<br>`Rdiode=80m` |
| Simulation span | deck default | `Tstop=60m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Voltage-source inverter with pre-charge for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. The detailed PLECS controller is reduced to a stable PWM or feed-forward control approximation while preserving the native power circuit. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_voltage_source_inverter_with_pre_charge.cir
```

Generated files are written under `results/`:

- `results/plecs_voltage_source_inverter_with_pre_charge.csv` - CSV output containing `time`, `v(en)`, `v(dc_p,dc_n)`, `v(ga_hi)`, `v(gb_hi)`, `v(gc_hi)`, `v(pole_a,pole_b)`, `i(L1)`, `i(L2)`, `i(L3)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_voltage_source_inverter_with_pre_charge.cir
```

![Simulated waveforms](results/plecs_voltage_source_inverter_with_pre_charge_waveforms.png)

- Data: `results/plecs_voltage_source_inverter_with_pre_charge.csv`
- Preview: `results/plecs_voltage_source_inverter_with_pre_charge_waveforms.png`
- Plotted signals: `v(pole_a,pole_b)`, `v(dc_p,dc_n)`, `v(en)`, `i(L1)`, `i(L3)`
- CSV rows: `120709`
