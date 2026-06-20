# Three Phase Diode Bridge Rectifier ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/three_phase_diode_bridge_rectifier/three_phase_diode_bridge_rectifier.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/three_phase_diode_bridge_rectifier/three_phase_diode_bridge_rectifier.plecs` | `plecs_three_phase_diode_bridge_rectifier.cir` |
| Conversion class | Native diode rectifier | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vph_peak={VLL_peak/sqrt(3)}` |
| Switching and timing | PLECS-derived or current deck default | `Fline=50`<br>`Tstop=100m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=5u` |
| Power-stage values | PLECS-derived or current deck default | `Ls=100u`<br>`Cdc=100u`<br>`Rload=1`<br>`Rdiode=100m`<br>`Csnub=50n` |
| Simulation span | deck default | `Tstop=100m`<br>`Tstep=20u`<br>`Tstart=0`<br>`Maxstep=5u` |

Three-phase diode bridge rectifier for ngspice.

## Implementation notes

The rectifier path uses native ngspice `D` diodes; no controlled switch is present. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_three_phase_diode_bridge_rectifier.cir
```

Generated files are written under `results/`:

- `results/plecs_three_phase_diode_bridge_rectifier.csv` - CSV output containing `time`, `v(vab)`, `v(vbc)`, `v(vca)`, `i(La)`, `i(Lb)`, `i(Lc)`, `v(vdc)`, `v(vdc_ideal)`, `v(id)`, `v(pload)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_three_phase_diode_bridge_rectifier.cir
```

![Simulated waveforms](results/plecs_three_phase_diode_bridge_rectifier_waveforms.png)

- Data: `results/plecs_three_phase_diode_bridge_rectifier.csv`
- Preview: `results/plecs_three_phase_diode_bridge_rectifier_waveforms.png`
- Plotted signals: `v(pload)`, `v(vab)`, `v(vbc)`, `i(La)`, `i(Lc)`
- CSV rows: `5001`
