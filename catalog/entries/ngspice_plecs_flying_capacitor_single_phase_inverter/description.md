# Flying Capacitor Single Phase Inverter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/flying_capacitor_single_phase_inverter/flying_capacitor_single_phase_inverter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/flying_capacitor_single_phase_inverter/flying_capacitor_single_phase_inverter.plecs` | `plecs_flying_capacitor_single_phase_inverter.cir` |
| Conversion class | Behavioral power model | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=600` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=10k`<br>`Tsw={1/Fsw}`<br>`Fline=50`<br>`Tstop=100m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=1u` |
| Power-stage values | PLECS-derived or current deck default | `Cflying=30u`<br>`Lout=50u`<br>`Rload=10` |
| Simulation span | deck default | `Tstop=100m`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=1u` |

Flying-capacitor single-phase inverter for ngspice.

## Implementation notes

This deck is currently a behavioral power-stage conversion: the main switching or rectifier devices are implemented with `B` current branches. It is useful for waveform comparison, but it does not satisfy the strict native-switch/native-diode rule yet.

## Run

From this directory:

```bash
ngspice -b plecs_flying_capacitor_single_phase_inverter.cir
```

Generated files are written under `results/`:

- `results/plecs_flying_capacitor_single_phase_inverter.csv` - CSV output containing `time`, `v(sin_ref)`, `v(ma_hi)`, `v(mb_hi)`, `v(vin)`, `v(a)`, `v(b)`, `v(vout)`, `v(iout)`, `v(ag1)`, `v(ag5)`, `v(alg1)`, `v(alg5)`, `v(bg1)`, and additional vectors from the deck.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_flying_capacitor_single_phase_inverter.cir
```

![Simulated waveforms](results/plecs_flying_capacitor_single_phase_inverter_waveforms.png)

- Data: `results/plecs_flying_capacitor_single_phase_inverter.csv`
- Preview: `results/plecs_flying_capacitor_single_phase_inverter_waveforms.png`
- Plotted signals: `v(pload)`, `v(vout)`, `v(b)`, `v(iin)`, `v(iout)`, `v(sin_ref)`
- CSV rows: `20001`
