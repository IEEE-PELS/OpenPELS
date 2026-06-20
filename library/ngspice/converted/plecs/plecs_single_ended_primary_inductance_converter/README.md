# Single Ended Primary Inductance Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/single_ended_primary_inductance_converter/single_ended_primary_inductance_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/single_ended_primary_inductance_converter/single_ended_primary_inductance_converter.plecs` | `plecs_single_ended_primary_inductance_converter.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=50` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=10k`<br>`Duty=0.6`<br>`Tsw={1/Fsw}`<br>`Tstop=10m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=100n` |
| Power-stage values | PLECS-derived or current deck default | `L1val=800u`<br>`Ccouple=100u`<br>`L2val=100u`<br>`Cout=100u`<br>`Rload=50`<br>`Rdiode=50m` |
| Simulation span | deck default | `Tstop=10m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=100n` |

Single-ended primary-inductance converter (SEPIC) for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_single_ended_primary_inductance_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_single_ended_primary_inductance_converter.csv` - CSV output containing `time`, `v(gate)`, `v(nsw)`, `v(nb)`, `v(i_l1)`, `v(i_l2)`, `v(vc1)`, `v(vload)`, `v(pout)`, `v(pin)`, `v(eta)`, `v(diode_i)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_single_ended_primary_inductance_converter.cir
```

![Simulated waveforms](results/plecs_single_ended_primary_inductance_converter_waveforms.png)

- Data: `results/plecs_single_ended_primary_inductance_converter.csv`
- Preview: `results/plecs_single_ended_primary_inductance_converter_waveforms.png`
- Plotted signals: `v(pin)`, `v(pout)`, `v(nb)`, `v(i_l2)`, `v(i_l1)`, `v(gate)`
- CSV rows: `5001`
