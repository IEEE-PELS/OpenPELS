# Buck Converter BCM ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/buck_converter_bcm/buck_converter_bcm.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/buck_converter_bcm/buck_converter_bcm.plecs` | `plecs_buck_converter_bcm.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=5`<br>`Vref_hi=1.5`<br>`Vref_lo=1.0`<br>`Vref_step_time=100m`<br>`Vin_sense_gain=0.9` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=20m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=250n` |
| Power-stage values | PLECS-derived or current deck default | `Load_step_time=300m`<br>`Lbase=1.1u`<br>`Lmult=1.3`<br>`Lval={Lbase*Lmult}`<br>`Cout=3100u`<br>`Cinit=0.5`<br>`Rload=0.15`<br>`Rdiode=1m` |
| Simulation span | deck default | `Tstop=20m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=250n` |

Boundary-conduction-mode buck converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_buck_converter_bcm.cir
```

Generated files are written under `results/`:

- `results/plecs_buck_converter_bcm.csv` - CSV output containing `time`, `v(gate)`, `v(out)`, `v(vref)`, `v(icmd)`, `v(fsw)`, `v(ton)`, `v(toff)`, `v(sw)`, `i(V_IL)`, `v(load_ctl)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_buck_converter_bcm.cir
```

![Simulated waveforms](results/plecs_buck_converter_bcm_waveforms.png)

- Data: `results/plecs_buck_converter_bcm.csv`
- Preview: `results/plecs_buck_converter_bcm_waveforms.png`
- Plotted signals: `v(fsw)`, `v(sw)`, `v(out)`, `i(V_IL)`, `v(icmd)`, `v(gate)`
- CSV rows: `295559`
