# Plecs Spice DAB ngspice deck

This example mirrors the PLECS model in
`../../../../plecs/plecs_spice_dab/plecs_spice_dab.plecs` using an ngspice deck.

## PLECS source settings

| Quantity | PLECS value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../plecs/plecs_spice_dab/plecs_spice_dab.plecs` | `plecs_spice_dab.cir` |
| Conversion class | Native S/D isolated bridge power stage | see implementation notes |
| Source and reference values | PLECS-derived or current deck default | `Fsw=100k`<br>`Tsw={1/Fsw}`<br>`V1=800`<br>`V2=500`<br>`Np=24`<br>`Ns=15`<br>`Llk=35u`<br>`Cblock=6.58u`<br>`C2=60u`<br>`Rload=25` |
| Switching and timing | PLECS-derived or current deck default | `Tstop=500u`<br>`Tstep=100n`<br>`Tstart=0`<br>`Maxstep=25n` |
| Power-stage values | PLECS-derived or current deck default | `Fsw=100k`<br>`Tsw={1/Fsw}`<br>`V1=800`<br>`V2=500`<br>`Np=24`<br>`Ns=15`<br>`Llk=35u`<br>`Cblock=6.58u`<br>`C2=60u`<br>`Rload=25` |
| Simulation span | deck default | `Tstop=500u`<br>`Tstep=100n`<br>`Tstart=0`<br>`Maxstep=25n` |

Dual active bridge with native ngspice switch/diode devices.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for switched or rectified devices. Detailed PLECS controllers, thermal blocks, C-script modulators, PV lookup tables, or supervisory logic are reduced to stable behavioral control/source equivalents where needed; behavioral `B` sources are not used as the main switched power devices.

## Run

From this directory:

```bash
ngspice -b plecs_spice_dab.cir
```

Generated files are written under `results/`:

- `results/plecs_spice_dab.csv` - CSV output containing `time`, `v(gp1)`, `v(gs1)`, `v(p_a)`, `v(p_b)`, `v(sec_a)`, `v(sec_b)`, `v(dc2_p)`, `i(Llk)`, `i(Lp)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b plecs_spice_dab.cir
```

![Simulated waveforms](results/plecs_spice_dab_waveforms.png)

- Data: `results/plecs_spice_dab.csv`
- Preview: `results/plecs_spice_dab_waveforms.png`
- Plotted signals: `v(p_b)`, `v(p_a)`, `v(sec_b)`, `i(Llk)`, `i(Lp)`
- CSV rows: `87965`
