# CLLC_Openloop ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/03_ResonantAndIsolatedConverters/02_BidirectionalIsolated/CLLC_Openloop/CLLC_Openloop.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/03_ResonantAndIsolatedConverters/02_BidirectionalIsolated/CLLC_Openloop/CLLC_Openloop.asc` | `ltspice_cllc_openloop.cir` |
| Conversion class | Native dual-bridge CLLC reduced power stage | see implementation notes |
| Source and reference values | LTspice-derived or current deck default | `Vbus1=400`<br>`V(bus2)=390` |
| Switching and timing | LTspice-derived or current deck default | `Fsw≈160000`<br>`Duty≈0.4672`<br>`Tstep=0.5u`<br>`Tstop=0.6m`<br>`Tstart=0`<br>`Maxstep=80n`<br>`UIC=yes` |
| Power-stage values | LTspice-derived or current deck default | `Cbus1=4.7u`<br>`Cout=680u`<br>`Rload=100`<br>`Crp=33n`<br>`Lrp=12u`<br>`Lp=100u`<br>`Ls=100u`<br>`Lrs=12u`<br>`Crs=33n`<br>`Kcllc=0.997` |
| Simulation span | deck default | `Tstep=0.5u`<br>`Tstop=0.6m`<br>`Tstart=0`<br>`Maxstep=80n`<br>`UIC=yes` |

Bidirectional CLLC represented with native full bridges, resonant capacitors/inductors, and coupled transformer.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice-only FRA probes and detailed proprietary control helpers are reduced to deterministic gate timing or reduced equivalents so the deck remains standalone and runnable in ngspice.

## Run

From this directory:

```bash
ngspice -b ltspice_cllc_openloop.cir
```

Generated files are written under `results/`:

- `results/ltspice_cllc_openloop.csv` - CSV output containing `time`, `v(bus2)`, `v(pa,pb)`, `v(sa,sb)`, `i(Lrp)`, `i(Lrs)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_cllc_openloop.cir
```

![Simulated waveforms](results/ltspice_cllc_openloop_waveforms.png)

- Data: `results/ltspice_cllc_openloop.csv`
- Preview: `results/ltspice_cllc_openloop_waveforms.png`
- Plotted signals: `v(pa,pb)`, `v(sa,sb)`, `v(bus2)`, `i(Lrs)`, `i(Lrp)`
- CSV rows: `138861`
