# Demo Plecs Spice ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/demo_plecs_spice/demo_plecs_spice.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/demo_plecs_spice/demo_plecs_spice.plecs` | `plecs_demo_plecs_spice.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=400`<br>`Vref=100`<br>`Vgon=15` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=100k`<br>`Tsw={1/Fsw}`<br>`Tstop=5m`<br>`Tstep=1u`<br>`Tstart=0`<br>`Maxstep=50n` |
| Power-stage values | PLECS-derived or current deck default | `Lo=100u`<br>`Co=50u`<br>`LPF_BW=100e3`<br>`Rg=4`<br>`Lpar=1n`<br>`Rdiode=50m` |
| Simulation span | deck default | `Tstop=5m`<br>`Tstep=1u`<br>`Tstart=0`<br>`Maxstep=50n` |

PLECS Spice demo buck converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_demo_plecs_spice.cir
```

Generated files are written under `results/`:

- `results/plecs_demo_plecs_spice.csv` - CSV output containing `time`, `v(out)`, `i(L1)`, `v(vref_f)`, `v(err)`, `v(i_cmd)`, `v(duty)`, `v(duty_percent)`, `v(gate)`, `v(vgs)`, `v(vds)`, `v(diode_v)`, `v(slope_comp)`, `v(lpar_trace)`, and additional vectors from the deck.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_demo_plecs_spice.cir
```

![Simulated waveforms](results/plecs_demo_plecs_spice_waveforms.png)

- Data: `results/plecs_demo_plecs_spice.csv`
- Preview: `results/plecs_demo_plecs_spice_waveforms.png`
- Plotted signals: `v(vds)`, `v(diode_v)`, `v(out)`, `i(L1)`, `v(i_cmd)`, `v(vref_f)`, `v(duty_percent)`
- CSV rows: `5001`
