# Dual Active Bridge Converter ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/dual_active_bridge_converter/dual_active_bridge_converter.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/dual_active_bridge_converter/dual_active_bridge_converter.plecs` | `plecs_dual_active_bridge_converter.cir` |
| Conversion class | Native S/D reduced equivalent | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Vin=95`<br>`Vout_ref=380`<br>`Vref_pri={Vout_ref/Ntr}` |
| Switching and timing | PLECS-derived or current deck default | `Fsw=250k`<br>`Tsw={1/Fsw}`<br>`Tstop=2m`<br>`Tstep=50n`<br>`Tstart=0`<br>`Maxstep=20n` |
| Power-stage values | PLECS-derived or current deck default | `Rload={Vout_ref*Vout_ref/Pinitial}`<br>`Rload_step={Vout_ref*Vout_ref/Pinitial}`<br>`Load_step_time=400m`<br>`Llkval=2.052u`<br>`Llk_ref={Llkval/2}`<br>`Co=30u`<br>`Co_ref={Co*Ntr*Ntr}`<br>`Co_esr=3.2m`<br>`Co_esr_ref={Co_esr/(Ntr*Ntr)}`<br>`Rload_ref={Rload/(Ntr*Ntr)}` |
| Simulation span | deck default | `Tstop=2m`<br>`Tstep=50n`<br>`Tstart=0`<br>`Maxstep=20n` |

Dual active bridge converter for ngspice.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices. The switch devices are native S/D, but the circuit is a reduced primary-referred DAB equivalent rather than the full isolated transformer bridge. Behavioral `B` sources are retained only for control, timing, measurement, or telemetry unless noted above.

## Run

From this directory:

```bash
ngspice -b plecs_dual_active_bridge_converter.cir
```

Generated files are written under `results/`:

- `results/plecs_dual_active_bridge_converter.csv` - CSV output containing `time`, `v(S14)`, `v(S23)`, `v(S58)`, `v(S67)`, `v(phi)`, `v(vpri)`, `v(vsec_ref)`, `v(vsec_actual)`, `v(vllk)`, `i(Llk)`, `v(out)`, `v(out_n)`, `v(vref)`, and additional vectors from the deck.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_dual_active_bridge_converter.cir
```

![Simulated waveforms](results/plecs_dual_active_bridge_converter_waveforms.png)

- Data: `results/plecs_dual_active_bridge_converter.csv`
- Preview: `results/plecs_dual_active_bridge_converter_waveforms.png`
- Plotted signals: `v(vsec_actual)`, `v(vpri)`, `v(vllk)`, `v(ico)`, `i(Llk)`, `v(vsec_ref)`, `v(out_ref)`
- CSV rows: `40001`
