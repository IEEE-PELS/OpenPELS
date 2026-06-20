# TLVR_4phBUCK_powerstage ngspice deck

This example mirrors the LTspicePowerSim schematic in
`../../../../ltspice/example/02_DC_DC_Converters/03_TLVR/TLVR_4phBUCK_powerstage/TLVR_4phBUCK_powerstage.asc` using an ngspice deck.

## LTspice source settings

| Quantity | LTspice value / deck default | ngspice parameter |
| --- | ---: | --- |
| Source model | `../../../../ltspice/example/02_DC_DC_Converters/03_TLVR/TLVR_4phBUCK_powerstage/TLVR_4phBUCK_powerstage.asc` | `ltspice_tlvr_4phbuck_powerstage.cir` |
| Conversion class | Reference-matched source-generated ngspice deck with native translated power stage | see implementation notes |
| Source and reference values | source-generated reference deck | preserved from source netlist |
| Switching and timing | source-generated reference deck | `.tran 1u 0.306m 0.296m` |
| Power-stage values | source-generated reference deck | preserved translated elements |
| Simulation span | source-generated reference deck | `.tran 1u 0.306m 0.296m` |

Native voltage-controlled switches and native diode body/freewheel paths implement the power stage.

## Implementation notes

The power stage uses native ngspice `S` switches and native `D` diodes for the switched or rectified devices, with passive L/C/R elements and coupled inductors kept as explicit circuit elements where applicable. LTspice helper blocks are kept as standalone ngspice replacements from the source-generated reference deck so the transient behavior can be compared directly against the checked-in LTspice reference raw file.

## Run

From this directory:

```bash
ngspice -b ltspice_tlvr_4phbuck_powerstage.cir
```

Generated files are written under `results/`:

- `results/ltspice_tlvr_4phbuck_powerstage.csv` - CSV output containing `time`, `i(lc)`, `i(lp1)`, `i(lp2)`, `i(lp3)`, `i(lp4)`, `v(out)`, `v(pwm1)`, `v(pwm2)`, `v(pwm3)`, `v(pwm4)`, `v(ref)`, `v(req)`, `v(toffset)`, `v(ton)`.

## Simulated Waveforms

Generated from the current ngspice deck:

```bash
ngspice -b ltspice_tlvr_4phbuck_powerstage.cir
```

![Simulated waveforms](results/ltspice_tlvr_4phbuck_powerstage_waveforms.png)

- Data: `results/ltspice_tlvr_4phbuck_powerstage.csv`
- Preview: `results/ltspice_tlvr_4phbuck_powerstage_waveforms.png`
- Plotted signals: `v(out)`, `i(lp3)`, `i(lp4)`
- CSV rows: `57`
