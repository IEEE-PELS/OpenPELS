# Swiss Rectifier With Digital Controller ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/swiss_rectifier_with_digital_controller/swiss_rectifier_with_digital_controller.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/swiss_rectifier_with_digital_controller/swiss_rectifier_with_digital_controller.plecs` | `plecs_swiss_rectifier_with_digital_controller.cir` |
| Conversion class | Native S/D power stage, reduced digital control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vg_pk=325`<br>`Fline=50`<br>`Fsw=28k`<br>`Tsw={1/Fsw}`<br>`Lout=305u`<br>`Rout=81`<br>`Cdc=470u`<br>`Vdc=450`<br>`Rsw_on=30m`<br>`Rsw_off=1e9` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=20u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Vg_pk=325`<br>`Fline=50`<br>`Fsw=28k`<br>`Tsw={1/Fsw}`<br>`Lout=305u`<br>`Rout=81`<br>`Cdc=470u`<br>`Vdc=450`<br>`Rsw_on=30m`<br>`Rsw_off=1e9` |
| Simulation span | deck default | `Tstop=20u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Swiss rectifier with digital controller for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_swiss_rectifier_with_digital_controller.cir
```

Generated files are written under `results/`:

- `results/plecs_swiss_rectifier_with_digital_controller.csv` - CSV output containing `time`, `v(a)`, `v(b)`, `v(c)`, `v(dc_p,dc_n)`, `v(gate)`, `i(L1)`, `i(L2)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_swiss_rectifier_with_digital_controller.cir
```

![Simulated waveforms](results/plecs_swiss_rectifier_with_digital_controller_waveforms.png)

- Data: `results/plecs_swiss_rectifier_with_digital_controller.csv`
- Preview: `results/plecs_swiss_rectifier_with_digital_controller_waveforms.png`
- Plotted signals: `v(a)`, `v(c)`, `v(b)`, `i(L1)`, `i(L2)`, `v(gate)`
- CSV rows: `221`
