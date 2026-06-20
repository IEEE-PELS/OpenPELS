# Two Stage Led Driver ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/two_stage_led_driver/two_stage_led_driver.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/two_stage_led_driver/two_stage_led_driver.plecs` | `plecs_two_stage_led_driver.cir` |
| Conversion class | Native S/D reduced two-stage equivalent | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vac_pk={120*sqrt(2)}`<br>`Fline=60`<br>`Vboost=200`<br>`Fs=200k`<br>`Tsw={1/Fs}`<br>`Lboost=13.1m`<br>`Cboost=100u`<br>`Rboost={Vboost*Vboost/11.8}`<br>`Lfly=90m`<br>`Cfly=20u` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=5u`<br>`Tstep=1u`<br>`Tstart=0`<br>`Maxstep=100n` |
| Power-stage values | PLECS-derived or current deck default | `Vac_pk={120*sqrt(2)}`<br>`Fline=60`<br>`Vboost=200`<br>`Fs=200k`<br>`Tsw={1/Fs}`<br>`Lboost=13.1m`<br>`Cboost=100u`<br>`Rboost={Vboost*Vboost/11.8}`<br>`Lfly=90m`<br>`Cfly=20u` |
| Simulation span | deck default | `Tstop=5u`<br>`Tstep=1u`<br>`Tstart=0`<br>`Maxstep=100n` |

Two-stage LED driver for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_two_stage_led_driver.cir
```

Generated files are written under `results/`:

- `results/plecs_two_stage_led_driver.csv` - CSV output containing `time`, `v(ac)`, `v(bus,rect_n)`, `v(led)`, `v(gate_b)`, `v(gate_f)`, `i(Lboost)`, `i(Lmag)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_two_stage_led_driver.cir
```

![Simulated waveforms](results/plecs_two_stage_led_driver_waveforms.png)

- Data: `results/plecs_two_stage_led_driver.csv`
- Preview: `results/plecs_two_stage_led_driver_waveforms.png`
- Plotted signals: `v(led)`, `v(ac)`, `v(bus,rect_n)`, `i(Lmag)`, `i(Lboost)`, `v(gate_b)`, `v(gate_f)`
- CSV rows: `550`
