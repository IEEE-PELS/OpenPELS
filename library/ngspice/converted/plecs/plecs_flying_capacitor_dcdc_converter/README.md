# Flying Capacitor DC/DC Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/flying_capacitor_dcdc_converter/flying_capacitor_dcdc_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/flying_capacitor_dcdc_converter/flying_capacitor_dcdc_converter.plecs` | `plecs_flying_capacitor_dcdc_converter.cir` |
| Conversion class | Behavioral power model | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=600` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=20k`<br>`Tsw={1/Fsw}`<br>`Tstop=100m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=0.5u` |
| Power-stage values | PLECS-derived or current deck default | `Cflying=30u`<br>`Lout=100u`<br>`Cout=50u`<br>`Rload=15` |
| Simulation span | deck default | `Tstop=100m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=0.5u` |

Flying-capacitor DC-DC converter for ngspice.

## Implementation notes

This deck is currently a behavioral power-stage conversion: the main switching or rectifier devices are implemented with `B` current branches. It is useful for waveform comparison, but it does not satisfy the strict native-switch/native-diode rule yet.

## Run

From this directory:

```bash
ngspice -b plecs_flying_capacitor_dcdc_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_flying_capacitor_dcdc_converter.csv` - CSV output containing `time`, `v(g1)`, `v(g2)`, `v(g3)`, `v(l1)`, `v(l2)`, `v(l3)`, `v(vin)`, `v(sw)`, `v(leg_i)`, `i(L1)`, `v(out)`, `v(vc1)`, `v(vc2)`, and additional vectors from the deck.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_flying_capacitor_dcdc_converter.cir
```

![Simulated waveforms](results/plecs_flying_capacitor_dcdc_converter_waveforms.png)

- Data: `results/plecs_flying_capacitor_dcdc_converter.csv`
- Preview: `results/plecs_flying_capacitor_dcdc_converter_waveforms.png`
- Plotted signals: `v(pload)`, `v(b)`, `v(sw)`, `i(L1)`, `v(iin)`
- CSV rows: `50001`
