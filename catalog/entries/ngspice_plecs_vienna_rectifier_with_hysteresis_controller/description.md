# Vienna Rectifier With Hysteresis Controller ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/vienna_rectifier_with_hysteresis_controller/vienna_rectifier_with_hysteresis_controller.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/vienna_rectifier_with_hysteresis_controller/vienna_rectifier_with_hysteresis_controller.plecs` | `plecs_vienna_rectifier_with_hysteresis_controller.cir` |
| Conversion class | Native S/D power stage, reduced hysteresis control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vg_pk=325`<br>`Fline=50`<br>`Fsw=50k`<br>`Tsw={1/Fsw}`<br>`Lf=1m`<br>`Rf=50m`<br>`Vdc=700`<br>`Cdc=1m`<br>`Rload=100`<br>`Rsw_on=30m` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=40m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Vg_pk=325`<br>`Fline=50`<br>`Fsw=50k`<br>`Tsw={1/Fsw}`<br>`Lf=1m`<br>`Rf=50m`<br>`Vdc=700`<br>`Cdc=1m`<br>`Rload=100`<br>`Rsw_on=30m` |
| Simulation span | deck default | `Tstop=40m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Vienna rectifier with hysteresis controller for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_vienna_rectifier_with_hysteresis_controller.cir
```

Generated files are written under `results/`:

- `results/plecs_vienna_rectifier_with_hysteresis_controller.csv` - CSV output containing `time`, `v(ga)`, `v(gb)`, `v(gc)`, `v(dc_p,dc_n)`, `v(dc_mid,dc_n)`, `i(La)`, `i(Lb)`, `i(Lc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_vienna_rectifier_with_hysteresis_controller.cir
```

![Simulated waveforms](results/plecs_vienna_rectifier_with_hysteresis_controller_waveforms.png)

- Data: `results/plecs_vienna_rectifier_with_hysteresis_controller.csv`
- Preview: `results/plecs_vienna_rectifier_with_hysteresis_controller_waveforms.png`
- Plotted signals: `v(dc_p,dc_n)`, `v(dc_mid,dc_n)`, `v(ga)`, `i(La)`, `i(Lc)`
- CSV rows: `890311`
