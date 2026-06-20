# BUCK_CCCV ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/06_BatteryAndEnergyStorage/01_BatteryModels/BUCK_CCCV/BUCK_CCCV.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/06_BatteryAndEnergyStorage/01_BatteryModels/BUCK_CCCV/BUCK_CCCV.asc` | `ltspice_buck_cccv.cir` |
| Conversion class | Native buck charger power stage with reduced CC-CV control and dynamic battery ECM | see implementation notes |
| Source and reference values | LTspice-derived 16-cell charger defaults | `Cell_Ah=200`<br>`CellCnt=16`<br>`Vin=80`<br>`Vcv={4.2*CellCnt}`<br>`Icc={Cell_Ah}`<br>`Soc0=0.8`<br>`Acc=36000` |
| Switching and timing | deck default | `Fsw=1Meg`<br>`Tsw={1/Fsw}`<br>`Tstep=5u`<br>`Tstop=25m`<br>`Tstart=0`<br>`Maxstep=250n`<br>`UIC=yes` |
| Power-stage values | deck default | `Lbuck=10u`<br>`CoutVal=22u`<br>`R_L=1m`<br>`C_in=10u`<br>`Rser={CellCnt*50m/Cell_Ah}`<br>`Rpol={CellCnt*100m/Cell_Ah}`<br>`Cpol={300*Cell_Ah/CellCnt}` |
| Simulation span | deck default | `Tstep=5u`<br>`Tstop=25m`<br>`Tstart=0`<br>`Maxstep=250n`<br>`UIC=yes` |

Native buck charger stage feeding a dynamic 16-cell battery ECM; the reduced CC-CV controller commands the buck duty from voltage-loop, current-loop, and inductor-current feedback terms.

## Implementation notes

The power stage uses a native ngspice `S` switch for the main buck device and native `D` devices for the body/freewheel diodes. The battery model keeps ESR, polarization resistance/capacitance, accelerated state-of-charge integration, and a source-like open-circuit-voltage approximation. LTspice-only helper circuitry is reduced to standalone ngspice behavioral control blocks while the switched power path remains an explicit circuit implementation.

## Run

From this directory:

```bash
ngspice -b ltspice_buck_cccv.cir
```

Generated files are written under `results/`:

- `results/ltspice_buck_cccv.csv` - CSV output containing `time`, `v(out)`, `v(out_f)`, `v(voc_mon)`, `v(soc_limited)`, `v(Ichg)`, `v(Ichg_f)`, `v(vc_v)`, `v(vc_i)`, `v(vc)`, `v(duty)`, `v(gate)`, `v(sw)`, `i(L1)`, `i(Vchg)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_buck_cccv.cir
```

![Simulated waveforms](results/ltspice_buck_cccv_waveforms.png)

- Data: `results/ltspice_buck_cccv.csv`
- Preview: `results/ltspice_buck_cccv_waveforms.png`
- Plotted signals: `v(vc_v)`, `v(vc)`, `v(sw)`, `i(L1)`, `v(Ichg)`, `v(gate)`, `v(duty)`
- CSV rows: `1126774`
