# Bridgeless Boost PFC Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/bridgeless_boost_pfc_converter/bridgeless_boost_pfc_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/bridgeless_boost_pfc_converter/bridgeless_boost_pfc_converter.plecs` | `plecs_bridgeless_boost_pfc_converter.cir` |
| Conversion class | Native S/D power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin_rms=120`<br>`Vin={Vin_rms*sqrt(2)}`<br>`Vref=300`<br>`Vdc_min=200`<br>`Vac_blank=2` |
| Switching and timing | PLECS-derived or current deck default | `Fline=60`<br>`Fs=100k`<br>`Tsw={1/Fs}`<br>`Tstop=40m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=100n` |
| Power-stage values | PLECS-derived or current deck default | `Lval=500u`<br>`Cdc=300u`<br>`Cinit=300`<br>`Rload=100`<br>`Rdiode=2m` |
| Simulation span | deck default | `Tstop=40m`<br>`Tstep=2u`<br>`Tstart=0`<br>`Maxstep=100n` |

Bridgeless boost PFC converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_bridgeless_boost_pfc_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_bridgeless_boost_pfc_converter.csv` - CSV output containing `time`, `v(ac_p,ac_n)`, `v(iac)`, `v(dc_p,dc_n)`, `v(vref)`, `v(gate_p)`, `v(gate_n)`, `v(duty)`, `v(sw_p,dc_n)`, `v(sw_n,dc_n)`, `i(L_n)`, `i(L_n1)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_bridgeless_boost_pfc_converter.cir
```

![Simulated waveforms](results/plecs_bridgeless_boost_pfc_converter_waveforms.png)

- Data: `results/plecs_bridgeless_boost_pfc_converter.csv`
- Preview: `results/plecs_bridgeless_boost_pfc_converter_waveforms.png`
- Plotted signals: `v(ac_p,ac_n)`, `v(sw_n,dc_n)`, `v(sw_p,dc_n)`, `v(iac)`, `i(L_n1)`, `v(gate_p)`, `v(gate_n)`
- CSV rows: `636403`
