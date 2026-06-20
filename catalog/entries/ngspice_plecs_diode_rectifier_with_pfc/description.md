# Diode Rectifier With PFC ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/diode_rectifier_with_pfc/diode_rectifier_with_pfc.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/diode_rectifier_with_pfc/diode_rectifier_with_pfc.plecs` | `plecs_diode_rectifier_with_pfc.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vac_pk=325`<br>`Vbus=450` |
| Switching and timing | PLECS-derived or current deck default | `Fline=50`<br>`Fs=20k`<br>`Tsw={1/Fs}`<br>`Tstop=100m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Lline=100u`<br>`Lboost=10m`<br>`Rline=20m`<br>`Rdiode=100m` |
| Simulation span | deck default | `Tstop=100m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Single-phase diode rectifier with boost PFC for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. The detailed PLECS controller is reduced to a stable PWM or feed-forward control approximation while preserving the native power circuit. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_diode_rectifier_with_pfc.cir
```

Generated files are written under `results/`:

- `results/plecs_diode_rectifier_with_pfc.csv` - CSV output containing `time`, `v(ac)`, `v(n)`, `v(rect_p,rect_n)`, `v(boost_sw,rect_n)`, `v(dc_p,rect_n)`, `v(gate)`, `v(duty)`, `i(L_n)`, `i(L_d)`, `i(Vac)`, `i(Vdc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_diode_rectifier_with_pfc.cir
```

![Simulated waveforms](results/plecs_diode_rectifier_with_pfc_waveforms.png)

- Data: `results/plecs_diode_rectifier_with_pfc.csv`
- Preview: `results/plecs_diode_rectifier_with_pfc_waveforms.png`
- Plotted signals: `v(ac)`, `v(n)`, `v(boost_sw,rect_n)`, `i(L_n)`, `i(Vac)`, `v(gate)`, `v(duty)`
- CSV rows: `355467`
