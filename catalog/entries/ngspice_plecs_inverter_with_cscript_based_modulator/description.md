# Inverter With Cscript Based Modulator ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/inverter_with_cscript_based_modulator/inverter_with_cscript_based_modulator.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/inverter_with_cscript_based_modulator/inverter_with_cscript_based_modulator.plecs` | `plecs_inverter_with_cscript_based_modulator.cir` |
| Conversion class | Native S/D power stage, reduced modulator | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=400`<br>`Fline=50`<br>`Fsw=10k`<br>`M=0.8`<br>`Lf=2m`<br>`Rf=50m`<br>`Cf=10u`<br>`Rload=20`<br>`Pi=3.141592653589793`<br>`Tsw={1/Fsw}` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=40u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Vdc=400`<br>`Fline=50`<br>`Fsw=10k`<br>`M=0.8`<br>`Lf=2m`<br>`Rf=50m`<br>`Cf=10u`<br>`Rload=20`<br>`Pi=3.141592653589793`<br>`Tsw={1/Fsw}` |
| Simulation span | deck default | `Tstop=40u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Inverter with C-script based modulator converted to ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_inverter_with_cscript_based_modulator.cir
```

Generated files are written under `results/`:

- `results/plecs_inverter_with_cscript_based_modulator.csv` - CSV output containing `time`, `v(ga_h)`, `v(gb_h)`, `v(pole_a,pole_b)`, `v(out,pole_b)`, `i(Lout)`, `v(dc_p,dc_n)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_inverter_with_cscript_based_modulator.cir
```

![Simulated waveforms](results/plecs_inverter_with_cscript_based_modulator_waveforms.png)

- Data: `results/plecs_inverter_with_cscript_based_modulator.csv`
- Preview: `results/plecs_inverter_with_cscript_based_modulator_waveforms.png`
- Plotted signals: `v(pole_a,pole_b)`, `v(out,pole_b)`, `i(Lout)`
- CSV rows: `116`
