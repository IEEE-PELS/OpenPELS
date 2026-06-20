# DAB_Openloop ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/03_ResonantAndIsolatedConverters/02_BidirectionalIsolated/DAB_Openloop/DAB_Openloop.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/03_ResonantAndIsolatedConverters/02_BidirectionalIsolated/DAB_Openloop/DAB_Openloop.asc` | `ltspice_dab_openloop.cir` |
| Conversion class | Native dual-active-bridge reduced power stage | see implementation notes |
| Source and reference values | LTspice-derived or current deck default | `Vbus1=400`<br>`V(bus2)=380` |
| Switching and timing | LTspice-derived or current deck default | `Fsw≈100000`<br>`Duty≈0.472`<br>`Tstep=1u`<br>`Tstop=0.6m`<br>`Tstart=0`<br>`Maxstep=250n`<br>`UIC=yes` |
| Power-stage values | LTspice-derived or current deck default | `Cbus1=4.7u`<br>`Cout=680u`<br>`Rload=80`<br>`Llk=12u`<br>`Lp=120u`<br>`Ls=120u`<br>`Kdab=0.998` |
| Simulation span | deck default | `Tstep=1u`<br>`Tstop=0.6m`<br>`Tstart=0`<br>`Maxstep=250n`<br>`UIC=yes` |

Two native active bridges are phase shifted across a coupled transformer/leakage inductance path.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice-only FRA probes and detailed proprietary control helpers are reduced to deterministic gate timing or reduced equivalents so the deck remains standalone and runnable in ngspice.

## Run

From this directory:

```bash
ngspice -b ltspice_dab_openloop.cir
```

Generated files are written under `results/`:

- `results/ltspice_dab_openloop.csv` - CSV output containing `time`, `v(bus2)`, `v(pa,pb)`, `v(sa,sb)`, `i(Llk)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_dab_openloop.cir
```

![Simulated waveforms](results/ltspice_dab_openloop_waveforms.png)

- Data: `results/ltspice_dab_openloop.csv`
- Preview: `results/ltspice_dab_openloop_waveforms.png`
- Plotted signals: `v(pa,pb)`, `v(sa,sb)`, `v(bus2)`, `i(Llk)`
- CSV rows: `291855`
