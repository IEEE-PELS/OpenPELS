# BUCK_VM ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_VM/BUCK_VM.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_VM/BUCK_VM.asc` | `ltspice_buck_vm.cir` |
| Conversion class | Native S/D synchronous buck with reduced LTspice PWM/deadtime/TYPE3 helpers | see implementation notes |
| Source and reference values | LTspice-derived source defaults | `Vin=5`<br>`Vref=1`<br>`V(out)=1` |
| Switching and timing | LTspice-derived source defaults | `Fsw=2Meg`<br>`Tsw={1/Fsw}`<br>`Tstep=10n`<br>`Tstop=1m`<br>`Tstart=0.99m`<br>`Maxstep=10n` |
| Power-stage values | LTspice-derived source defaults | `L1=10u`<br>`R_L=10m`<br>`Cout=22u`<br>`R_C=1m`<br>`Rload=1`<br>`RON=10m` |
| Control values | LTspice TYPE3 helper values | `g=0.3`<br>`fz1=3k`<br>`fz2=5k`<br>`fp1=200k`<br>`fp2=210k`<br>`avol=100k` |
| Simulation span | LTspice source `.tran` window | `Tstep=10n`<br>`Tstop=1m`<br>`Tstart=0.99m`<br>`Maxstep=10n` |

Native voltage-controlled switches and native diode body/freewheel paths implement the synchronous buck power stage. The voltage-mode loop is retained with standalone ngspice replicas of the LTspice PWM, complementary gate-drive, and TYPE3 compensator helpers.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the half bridge, with the inductor DCR, capacitor ESR, output capacitor, and 1 ohm load kept as explicit circuit elements. The source FRA probes are reduced to the normal transient feedback path, while the LTspice PWM, deadtime, and TYPE3 helper symbols are represented by standalone ngspice behavioral control blocks.

## Run

From this directory:

```bash
ngspice -b ltspice_buck_vm.cir
```

Generated files are written under `results/`:

- `results/ltspice_buck_vm.csv` - CSV output containing `time`, `v(out)`, `v(sw)`, `i(L1)`, `v(duty)`, `v(pwm)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_buck_vm.cir
```

![Simulated waveforms](results/ltspice_buck_vm_waveforms.png)

- Data: `results/ltspice_buck_vm.csv`
- Preview: `results/ltspice_buck_vm_waveforms.png`
- Plotted signals: `v(sw)`, `v(out)`, `i(L1)`, `v(pwm)`, `v(duty)`
- CSV rows: `1074`
