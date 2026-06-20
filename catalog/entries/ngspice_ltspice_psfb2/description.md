# PSFB2 ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/03_ResonantAndIsolatedConverters/01_PhaseShiftedAndResonant/PSFB2/PSFB2.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/03_ResonantAndIsolatedConverters/01_PhaseShiftedAndResonant/PSFB2/PSFB2.asc` | `ltspice_psfb2.cir` |
| Conversion class | Native full-bridge transformer/rectifier stage variant | see implementation notes |
| Source and reference values | LTspice-derived or current deck default | `Vin=400`<br>`Vbus=400`<br>`V(out)=48` |
| Switching and timing | LTspice-derived or current deck default | `Fsw≈120000`<br>`Duty≈0.4704`<br>`Tstep=1u`<br>`Tstop=0.6m`<br>`Tstart=0`<br>`Maxstep=250n`<br>`UIC=yes` |
| Power-stage values | LTspice-derived or current deck default | `Cbus=4.7u`<br>`Cout=470u`<br>`Rload=4.8`<br>`Llk=2u`<br>`Lp=80u`<br>`Ls=3.2u`<br>`Kps=0.995` |
| Simulation span | deck default | `Tstep=1u`<br>`Tstop=0.6m`<br>`Tstart=0`<br>`Maxstep=250n`<br>`UIC=yes` |

Native full-bridge switches drive a coupled transformer and diode bridge rectifier.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice-only FRA probes and detailed proprietary control helpers are reduced to deterministic gate timing or reduced equivalents so the deck remains standalone and runnable in ngspice.

## Run

From this directory:

```bash
ngspice -b ltspice_psfb2.cir
```

Generated files are written under `results/`:

- `results/ltspice_psfb2.csv` - CSV output containing `time`, `v(out)`, `v(pa,pb)`, `v(s1,s2)`, `i(Llk)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_psfb2.cir
```

![Simulated waveforms](results/ltspice_psfb2_waveforms.png)

- Data: `results/ltspice_psfb2.csv`
- Preview: `results/ltspice_psfb2_waveforms.png`
- Plotted signals: `v(pa,pb)`, `v(s1,s2)`, `v(out)`, `i(Llk)`
- CSV rows: `358487`
