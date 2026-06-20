# Three Level Boost PFC Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/three_level_boost_pfc_converter/three_level_boost_pfc_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/three_level_boost_pfc_converter/three_level_boost_pfc_converter.plecs` | `plecs_three_level_boost_pfc_converter.cir` |
| Conversion class | Native S/D power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin_rms=120`<br>`Vac_pk={Vin_rms*sqrt(2)}`<br>`Fline=60`<br>`Vout=350`<br>`Fs=100k`<br>`Tsw={1/Fs}`<br>`Lval=100u`<br>`Rl=1`<br>`Cout=500u`<br>`Rload=100` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=3u`<br>`Tstep=3u`<br>`Tstart=0`<br>`Maxstep=300n` |
| Power-stage values | PLECS-derived or current deck default | `Vin_rms=120`<br>`Vac_pk={Vin_rms*sqrt(2)}`<br>`Fline=60`<br>`Vout=350`<br>`Fs=100k`<br>`Tsw={1/Fs}`<br>`Lval=100u`<br>`Rl=1`<br>`Cout=500u`<br>`Rload=100` |
| Simulation span | deck default | `Tstop=3u`<br>`Tstep=3u`<br>`Tstart=0`<br>`Maxstep=300n` |

Three-level boost PFC converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_three_level_boost_pfc_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_three_level_boost_pfc_converter.csv` - CSV output containing `time`, `v(ac)`, `v(sw,rect_n)`, `v(dc_p,rect_n)`, `v(dc_mid,rect_n)`, `v(vout_ref)`, `v(gtop)`, `v(gbot)`, `i(L1)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_three_level_boost_pfc_converter.cir
```

![Simulated waveforms](results/plecs_three_level_boost_pfc_converter_waveforms.png)

- Data: `results/plecs_three_level_boost_pfc_converter.csv`
- Preview: `results/plecs_three_level_boost_pfc_converter_waveforms.png`
- Plotted signals: `v(dc_p,rect_n)`, `v(dc_mid,rect_n)`, `v(sw,rect_n)`, `i(L1)`
- CSV rows: `1992`
