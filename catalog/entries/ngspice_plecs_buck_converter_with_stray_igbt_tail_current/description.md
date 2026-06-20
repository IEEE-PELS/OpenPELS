# Buck Converter With Stray Igbt Tail Current ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/buck_converter_with_stray_igbt_tail_current/buck_converter_with_stray_igbt_tail_current.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/buck_converter_with_stray_igbt_tail_current/buck_converter_with_stray_igbt_tail_current.plecs` | `plecs_buck_converter_with_stray_igbt_tail_current.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=10` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=1k`<br>`Duty=0.6`<br>`Tstop=10m`<br>`Tstep=1u`<br>`Tstart=0`<br>`Maxstep=100n` |
| Power-stage values | PLECS-derived or current deck default | `Lval=1m`<br>`Lstray=200n`<br>`Cout=100u`<br>`Rload=1`<br>`Rdiode=5m`<br>`Ctail=300n` |
| Simulation span | deck default | `Tstop=10m`<br>`Tstep=1u`<br>`Tstart=0`<br>`Maxstep=100n` |

Buck converter with stray IGBT tail-current network for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices.

## Run

From this directory:

```bash
ngspice -b plecs_buck_converter_with_stray_igbt_tail_current.cir
```

Generated files are written under `results/`:

- `results/plecs_buck_converter_with_stray_igbt_tail_current.csv` - CSV output containing `time`, `v(gate)`, `v(sw,return)`, `v(out,return)`, `v(tail,vin)`, `i(L1)`, `i(Lstray_p)`, `i(Vdc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_buck_converter_with_stray_igbt_tail_current.cir
```

![Simulated waveforms](results/plecs_buck_converter_with_stray_igbt_tail_current_waveforms.png)

- Data: `results/plecs_buck_converter_with_stray_igbt_tail_current.csv`
- Preview: `results/plecs_buck_converter_with_stray_igbt_tail_current_waveforms.png`
- Plotted signals: `v(tail,vin)`, `v(sw,return)`, `v(out,return)`, `i(L1)`, `i(Lstray_p)`, `v(gate)`
- CSV rows: `101263`
