# LLC Variable Frequency Resonant Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/llc_variable_frequency_resonant_converter/llc_variable_frequency_resonant_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/llc_variable_frequency_resonant_converter/llc_variable_frequency_resonant_converter.plecs` | `plecs_llc_variable_frequency_resonant_converter.cir` |
| Conversion class | Native S/D isolated resonant power stage, reduced control | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vdc=200`<br>`Fsw=180k`<br>`Lr=2u`<br>`Cr=1.27u`<br>`Lm=40u`<br>`Co=480u`<br>`Rload=3`<br>`Vinit=300`<br>`Np=4`<br>`Ns=7` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=40u`<br>`Tstep=200n`<br>`Tstart=0`<br>`Maxstep=40n` |
| Power-stage values | PLECS-derived or current deck default | `Vdc=200`<br>`Fsw=180k`<br>`Lr=2u`<br>`Cr=1.27u`<br>`Lm=40u`<br>`Co=480u`<br>`Rload=3`<br>`Vinit=300`<br>`Np=4`<br>`Ns=7` |
| Simulation span | deck default | `Tstop=40u`<br>`Tstep=200n`<br>`Tstart=0`<br>`Maxstep=40n` |

LLC Variable Frequency Resonant Converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_llc_variable_frequency_resonant_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_llc_variable_frequency_resonant_converter.csv` - CSV output containing `time`, `v(g_hi)`, `v(g_lo)`, `v(hb)`, `v(out)`, `i(Lr)`, `i(Lm)`, `i(Lp)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_llc_variable_frequency_resonant_converter.cir
```

![Simulated waveforms](results/plecs_llc_variable_frequency_resonant_converter_waveforms.png)

- Data: `results/plecs_llc_variable_frequency_resonant_converter.csv`
- Preview: `results/plecs_llc_variable_frequency_resonant_converter_waveforms.png`
- Plotted signals: `v(hb)`, `v(out)`, `v(g_hi)`, `i(Lr)`, `i(Lm)`
- CSV rows: `37161`
