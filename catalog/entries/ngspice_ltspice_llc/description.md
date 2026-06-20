# LLC ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/03_ResonantAndIsolatedConverters/01_PhaseShiftedAndResonant/LLC/LLC.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/03_ResonantAndIsolatedConverters/01_PhaseShiftedAndResonant/LLC/LLC.asc` | `ltspice_llc.cir` |
| Conversion class | Native full-bridge LLC resonant power stage | see implementation notes |
| Source and reference values | LTspice-derived or current deck default | `Vbus=400`<br>`V(out)=48` |
| Switching and timing | LTspice-derived or current deck default | `Fsw≈120000`<br>`Duty≈0.4704`<br>`Tstep=1u`<br>`Tstop=0.7m`<br>`Tstart=0`<br>`Maxstep=250n`<br>`UIC=yes` |
| Power-stage values | LTspice-derived or current deck default | `Rbus_in=80m`<br>`Cbus=4.7u`<br>`Cout=680u`<br>`Rload=6`<br>`Cr=47n`<br>`Lr=18u`<br>`Lm=150u`<br>`Ls=2.2u`<br>`Kllc=0.996` |
| Simulation span | deck default | `Tstep=1u`<br>`Tstop=0.7m`<br>`Tstart=0`<br>`Maxstep=250n`<br>`UIC=yes` |

Native full bridge, resonant L-C tank, magnetizing branch, transformer, and rectifier diode bridge.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice-only FRA probes and detailed proprietary control helpers are reduced to deterministic gate timing or reduced equivalents so the deck remains standalone and runnable in ngspice.

## Run

From this directory:

```bash
ngspice -b ltspice_llc.cir
```

Generated files are written under `results/`:

- `results/ltspice_llc.csv` - CSV output containing `time`, `v(out)`, `v(pa,pb)`, `i(Lr)`, `i(Lm)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_llc.cir
```

![Simulated waveforms](results/ltspice_llc_waveforms.png)

- Data: `results/ltspice_llc.csv`
- Preview: `results/ltspice_llc_waveforms.png`
- Plotted signals: `v(pa,pb)`, `v(out)`, `i(Lr)`, `i(Lm)`
- CSV rows: `142239`
