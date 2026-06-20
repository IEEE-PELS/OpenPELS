# Flyback Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/flyback_converter/flyback_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/flyback_converter/flyback_converter.plecs` | `plecs_flyback_converter.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=12` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=1Meg`<br>`Duty=0.5`<br>`Tstop=10m`<br>`Tstep=100n`<br>`Tstart=0`<br>`Maxstep=10n` |
| Power-stage values | PLECS-derived or current deck default | `Lmag=1m`<br>`Lsec={Lmag*(Ns/Np)^2}`<br>`Cout=500u`<br>`Rload=1`<br>`Rdiode=1m` |
| Simulation span | deck default | `Tstop=10m`<br>`Tstep=100n`<br>`Tstart=0`<br>`Maxstep=10n` |

Open-loop flyback converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices.

## Run

From this directory:

```bash
ngspice -b plecs_flyback_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_flyback_converter.csv` - CSV output containing `time`, `v(gate)`, `v(vin)`, `v(sw)`, `v(anode)`, `v(out)`, `i(Lpri)`, `i(Lsec)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_flyback_converter.cir
```

![Simulated waveforms](results/plecs_flyback_converter_waveforms.png)

- Data: `results/plecs_flyback_converter.csv`
- Preview: `results/plecs_flyback_converter_waveforms.png`
- Plotted signals: `v(sw)`, `v(anode)`, `v(out)`, `i(Lsec)`, `i(Lpri)`, `v(gate)`
- CSV rows: `100001`
