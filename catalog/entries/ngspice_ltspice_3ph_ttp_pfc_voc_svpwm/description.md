# 3Ph-TTP-PFC_VOC_SVPWM ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/04_PowerFactorCorrection/02_ThreePhaseTotemPole/3Ph-TTP-PFC_VOC_SVPWM/3Ph-TTP-PFC_VOC_SVPWM.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/04_PowerFactorCorrection/02_ThreePhaseTotemPole/3Ph-TTP-PFC_VOC_SVPWM/3Ph-TTP-PFC_VOC_SVPWM.asc` | `ltspice_3ph_ttp_pfc_voc_svpwm.cir` |
| Conversion class | Native three-phase S/D boost-PFC reduced front end with SVPWM-like phase offsets | see implementation notes |
| Source and reference values | LTspice-derived or current deck default | `Va=SIN(0 170 60 0 0 0)`<br>`Vb=SIN(0 170 60 0 0 120)`<br>`Vc=SIN(0 170 60 0 0 240)`<br>`V(bus)=650` |
| Switching and timing | LTspice-derived or current deck default | `Fsw≈20000`<br>`Duty≈0.42`<br>`Tstep=10u`<br>`Tstop=8m`<br>`Tstart=0`<br>`Maxstep=3u`<br>`UIC=yes` |
| Power-stage values | LTspice-derived or current deck default | `Cbus=680u`<br>`Rload=650`<br>`R_La=80m`<br>`La=1.5m`<br>`R_Lb=80m`<br>`Lb=1.5m`<br>`R_Lc=80m`<br>`Lc=1.5m` |
| Simulation span | deck default | `Tstep=10u`<br>`Tstop=8m`<br>`Tstart=0`<br>`Maxstep=3u`<br>`UIC=yes` |

Native three-phase diode/S boost front-end approximation with a DC link load.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice-only FRA probes and detailed proprietary control helpers are reduced to deterministic gate timing or reduced equivalents so the deck remains standalone and runnable in ngspice.

## Run

From this directory:

```bash
ngspice -b ltspice_3ph_ttp_pfc_voc_svpwm.cir
```

Generated files are written under `results/`:

- `results/ltspice_3ph_ttp_pfc_voc_svpwm.csv` - CSV output containing `time`, `v(bus)`, `v(a)`, `i(La)`, `i(Lb)`, `i(Lc)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_3ph_ttp_pfc_voc_svpwm.cir
```

![Simulated waveforms](results/ltspice_3ph_ttp_pfc_voc_svpwm_waveforms.png)

- Data: `results/ltspice_3ph_ttp_pfc_voc_svpwm.csv`
- Preview: `results/ltspice_3ph_ttp_pfc_voc_svpwm_waveforms.png`
- Plotted signals: `v(a)`, `v(bus)`, `i(Lc)`, `i(Lb)`
- CSV rows: `179134`
