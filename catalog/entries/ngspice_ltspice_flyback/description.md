# FLYBACK ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/03_ResonantAndIsolatedConverters/00_IsolatedBasics/FLYBACK/FLYBACK.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/03_ResonantAndIsolatedConverters/00_IsolatedBasics/FLYBACK/FLYBACK.asc` | `ltspice_flyback.cir` |
| Conversion class | Native flyback switch/diode/coupled-inductor stage | see implementation notes |
| Source and reference values | LTspice-derived or current deck default | `Vin=24`<br>`V(out)=12` |
| Switching and timing | LTspice-derived or current deck default | `Fsw=100000.0`<br>`Duty=0.42`<br>`Tstep=7.5e-07`<br>`Tstop=0.0015`<br>`Tstart=0`<br>`Maxstep=1.666666667e-07`<br>`UIC=yes` |
| Power-stage values | LTspice-derived or current deck default | `Lp=120u`<br>`Ls=15u`<br>`Kfly=0.995`<br>`Cclamp=2.2n`<br>`Cout=220u`<br>`Rload=8` |
| Simulation span | deck default | `Tstep=7.5e-07`<br>`Tstop=0.0015`<br>`Tstart=0`<br>`Maxstep=1.666666667e-07`<br>`UIC=yes` |

Coupled inductors, a native switch, and a native rectifier diode implement the flyback power stage.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice-only FRA probes and detailed proprietary control helpers are reduced to deterministic gate timing or reduced equivalents so the deck remains standalone and runnable in ngspice.

## Run

From this directory:

```bash
ngspice -b ltspice_flyback.cir
```

Generated files are written under `results/`:

- `results/ltspice_flyback.csv` - CSV output containing `time`, `v(out)`, `v(pri)`, `v(sec)`, `i(Lp)`, `i(Ls)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_flyback.cir
```

![Simulated waveforms](results/ltspice_flyback_waveforms.png)

- Data: `results/ltspice_flyback.csv`
- Preview: `results/ltspice_flyback_waveforms.png`
- Plotted signals: `v(sec)`, `v(pri)`, `v(out)`, `i(Ls)`, `i(Lp)`
- CSV rows: `137080`
