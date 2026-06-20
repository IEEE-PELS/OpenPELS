# Boost Converter With PFC And Thermal Model ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/boost_converter_with_pfc_and_thermal_model/boost_converter_with_pfc_and_thermal_model.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/boost_converter_with_pfc_and_thermal_model/boost_converter_with_pfc_and_thermal_model.plecs` | `plecs_boost_converter_with_pfc_and_thermal_model.cir` |
| Conversion class | Native S/D power stage, reduced thermal/control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vac_pk=85*sqrt(2)`<br>`Fline=50`<br>`Vref=385`<br>`Fs=100k`<br>`Tsw={1/Fs}`<br>`Lval=1.24m`<br>`Rl=20m`<br>`Cdc=220u`<br>`Cinit={0.85*Vref}`<br>`Rload=500` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=300u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |
| Power-stage values | PLECS-derived or current deck default | `Vac_pk=85*sqrt(2)`<br>`Fline=50`<br>`Vref=385`<br>`Fs=100k`<br>`Tsw={1/Fs}`<br>`Lval=1.24m`<br>`Rl=20m`<br>`Cdc=220u`<br>`Cinit={0.85*Vref}`<br>`Rload=500` |
| Simulation span | deck default | `Tstop=300u`<br>`Tstep=5u`<br>`Tstart=0`<br>`Maxstep=500n` |

Boost converter with PFC and thermal-model power stage for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_boost_converter_with_pfc_and_thermal_model.cir
```

Generated files are written under `results/`:

- `results/plecs_boost_converter_with_pfc_and_thermal_model.csv` - CSV output containing `time`, `v(ac)`, `v(rect_p,rect_n)`, `v(sw,rect_n)`, `v(dc_p,rect_n)`, `v(vref)`, `v(gate)`, `v(duty)`, `i(Lboost)`, `i(Vac)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_boost_converter_with_pfc_and_thermal_model.cir
```

![Simulated waveforms](results/plecs_boost_converter_with_pfc_and_thermal_model_waveforms.png)

- Data: `results/plecs_boost_converter_with_pfc_and_thermal_model.csv`
- Preview: `results/plecs_boost_converter_with_pfc_and_thermal_model_waveforms.png`
- Plotted signals: `v(sw,rect_n)`, `v(ac)`, `v(rect_p,rect_n)`, `i(Lboost)`, `i(Vac)`, `v(gate)`
- CSV rows: `6695`
