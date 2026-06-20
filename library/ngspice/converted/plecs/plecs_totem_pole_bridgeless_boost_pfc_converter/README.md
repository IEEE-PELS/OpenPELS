# Totem Pole Bridgeless Boost PFC Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/totem_pole_bridgeless_boost_pfc_converter/totem_pole_bridgeless_boost_pfc_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/totem_pole_bridgeless_boost_pfc_converter/totem_pole_bridgeless_boost_pfc_converter.plecs` | `plecs_totem_pole_bridgeless_boost_pfc_converter.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vac_pk=220*sqrt(2)`<br>`Fline=50`<br>`Vref=500`<br>`Fs=100k`<br>`Tsw={1/Fs}`<br>`Lval=1.5m`<br>`Rl=1m`<br>`Cdc=400u`<br>`Cinit={0.85*Vref}`<br>`Rload=100` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=80u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Vac_pk=220*sqrt(2)`<br>`Fline=50`<br>`Vref=500`<br>`Fs=100k`<br>`Tsw={1/Fs}`<br>`Lval=1.5m`<br>`Rl=1m`<br>`Cdc=400u`<br>`Cinit={0.85*Vref}`<br>`Rload=100` |
| Simulation span | deck default | `Tstop=80u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Totem-pole bridgeless boost PFC converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_totem_pole_bridgeless_boost_pfc_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_totem_pole_bridgeless_boost_pfc_converter.csv` - CSV output containing `time`, `v(ac_p,ac_n)`, `v(iac)`, `v(dc_p,dc_n)`, `v(vref)`, `v(gate_p)`, `v(gate_n)`, `v(duty)`, `i(Lpos)`, `i(Lneg)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_totem_pole_bridgeless_boost_pfc_converter.cir
```

![Simulated waveforms](results/plecs_totem_pole_bridgeless_boost_pfc_converter_waveforms.png)

- Data: `results/plecs_totem_pole_bridgeless_boost_pfc_converter.csv`
- Preview: `results/plecs_totem_pole_bridgeless_boost_pfc_converter_waveforms.png`
- Plotted signals: `v(dc_p,dc_n)`, `v(ac_p,ac_n)`, `i(Lpos)`, `v(iac)`, `v(gate_p)`
- CSV rows: `31997`
