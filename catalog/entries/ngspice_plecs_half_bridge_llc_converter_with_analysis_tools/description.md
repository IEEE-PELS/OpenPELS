# Half Bridge LLC Converter With Analysis Tools ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/half_bridge_llc_converter_with_analysis_tools/half_bridge_llc_converter_with_analysis_tools.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/half_bridge_llc_converter_with_analysis_tools/half_bridge_llc_converter_with_analysis_tools.plecs` | `plecs_half_bridge_llc_converter_with_analysis_tools.cir` |
| Conversion class | Native S/D isolated resonant power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=380`<br>`Fsw=100k`<br>`Lr=55u`<br>`Cr=24n`<br>`Lm=275u`<br>`Co=1300u`<br>`Rload=2.4`<br>`Vinit=12`<br>`Np=33`<br>`Ns=2` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=1m`<br>`Tstep=200n`<br>`Tstart=0`<br>`Maxstep=40n` |
| Power-stage values | PLECS-derived or current deck default | `Vdc=380`<br>`Fsw=100k`<br>`Lr=55u`<br>`Cr=24n`<br>`Lm=275u`<br>`Co=1300u`<br>`Rload=2.4`<br>`Vinit=12`<br>`Np=33`<br>`Ns=2` |
| Simulation span | deck default | `Tstop=1m`<br>`Tstep=200n`<br>`Tstart=0`<br>`Maxstep=40n` |

Half Bridge LLC Converter With Analysis Tools for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_half_bridge_llc_converter_with_analysis_tools.cir
```

Generated files are written under `results/`:

- `results/plecs_half_bridge_llc_converter_with_analysis_tools.csv` - CSV output containing `time`, `v(g_hi)`, `v(g_lo)`, `v(hb)`, `v(out)`, `i(Lr)`, `i(Lm)`, `i(Lp)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_half_bridge_llc_converter_with_analysis_tools.cir
```

![Simulated waveforms](results/plecs_half_bridge_llc_converter_with_analysis_tools_waveforms.png)

- Data: `results/plecs_half_bridge_llc_converter_with_analysis_tools.csv`
- Preview: `results/plecs_half_bridge_llc_converter_with_analysis_tools_waveforms.png`
- Plotted signals: `v(hb)`, `v(g_hi)`, `v(g_lo)`, `i(Lr)`, `i(Lm)`
- CSV rows: `826592`
