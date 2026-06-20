# 1Ph-4LvTTP-PFC ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/04_PowerFactorCorrection/01_SinglePhaseTotemPole/1Ph-4LvTTP-PFC/1Ph-4LvTTP-PFC.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/04_PowerFactorCorrection/01_SinglePhaseTotemPole/1Ph-4LvTTP-PFC/1Ph-4LvTTP-PFC.asc` | `ltspice_1ph_4lvttp_pfc.cir` |
| Conversion class | Native interleaved boost-PFC with split-link clamp approximation | see implementation notes |
| Source and reference values | LTspice-derived or current deck default | `Vrect=SIN(120 120 60)`<br>`V(bus)=380` |
| Switching and timing | LTspice-derived or current deck default | `Fsw≈40000`<br>`Duty≈0.32`<br>`Tstep=10u`<br>`Tstop=8m`<br>`Tstart=0`<br>`Maxstep=2u`<br>`UIC=yes` |
| Power-stage values | LTspice-derived or current deck default | `Cin=1u`<br>`Cbus=470u`<br>`Rload=350`<br>`R_L1=0.12`<br>`L1=0.0006`<br>`R_L2=0.12`<br>`L2=0.0006`<br>`Cmid1=220u`<br>`Cmid2=220u` |
| Simulation span | deck default | `Tstep=10u`<br>`Tstop=8m`<br>`Tstart=0`<br>`Maxstep=2u`<br>`UIC=yes` |

Reduced native-S/D PFC front end: rectified sinusoidal input feeding one or more boost phases into a DC link.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice-only FRA probes and detailed proprietary control helpers are reduced to deterministic gate timing or reduced equivalents so the deck remains standalone and runnable in ngspice.

## Run

From this directory:

```bash
ngspice -b ltspice_1ph_4lvttp_pfc.cir
```

Generated files are written under `results/`:

- `results/ltspice_1ph_4lvttp_pfc.csv` - CSV output containing `time`, `v(bus)`, `v(vin)`, `i(L1)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_1ph_4lvttp_pfc.cir
```

![Simulated waveforms](results/ltspice_1ph_4lvttp_pfc_waveforms.png)

- Data: `results/ltspice_1ph_4lvttp_pfc.csv`
- Preview: `results/ltspice_1ph_4lvttp_pfc_waveforms.png`
- Plotted signals: `v(vin)`, `v(bus)`, `i(L1)`
- CSV rows: `339161`
