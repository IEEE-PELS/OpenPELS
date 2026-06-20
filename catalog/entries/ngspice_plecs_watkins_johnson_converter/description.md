# Watkins Johnson Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/watkins_johnson_converter/watkins_johnson_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/watkins_johnson_converter/watkins_johnson_converter.plecs` | `plecs_watkins_johnson_converter.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=10` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=5k`<br>`Duty=0.6`<br>`Tsw={1/Fsw}`<br>`Tstop=5m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=100n` |
| Power-stage values | PLECS-derived or current deck default | `Lmag=200u`<br>`Cout=400u`<br>`Rload=3`<br>`Rdiode=20m` |
| Simulation span | deck default | `Tstop=5m`<br>`Tstep=0.5u`<br>`Tstart=0`<br>`Maxstep=100n` |

Watkins-Johnson converter with two-winding inductor for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_watkins_johnson_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_watkins_johnson_converter.csv` - CSV output containing `time`, `v(gate)`, `v(vin)`, `v(sw)`, `v(dnode)`, `v(out)`, `v(vout)`, `i(Vmain_sense)`, `i(Lpri)`, `i(Lsec)`, `v(load_i)`, `v(pout)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_watkins_johnson_converter.cir
```

![Simulated waveforms](results/plecs_watkins_johnson_converter_waveforms.png)

- Data: `results/plecs_watkins_johnson_converter.csv`
- Preview: `results/plecs_watkins_johnson_converter_waveforms.png`
- Plotted signals: `v(sw)`, `v(dnode)`, `v(pout)`, `i(Lsec)`, `i(Lpri)`, `v(gate)`
- CSV rows: `10001`
