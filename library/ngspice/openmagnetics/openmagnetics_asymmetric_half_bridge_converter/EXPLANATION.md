# Asymmetric Half Bridge Converter Explanation

This note explains `asymmetric_half_bridge_converter.cir`, the OpenMagnetics-generated ngspice deck in this folder.

## Design Point

- `Asymmetric Half Bridge (AHB) - Imbertson-Mohan / TI SLUP223 / ON-Semi AN-4153`
- `Vin=4.000000e+02 V, Vo=1.200000e+01 V, Io=1.666667e+01 A, fsw=1.000000e+02 kHz, D=4.000000e-01, n=3.333333e+01, rect=1`
- `Lm=5.000000e+02 uH, Llk=1.000000e+00 uH, Lo=1.248000e+01 uH, Cb=4.583333e-01 uF, Co=5.208333e+01 uF`
- `IC: V_Cb=2.400000e+02 V, i_Lm=-8.600000e-01 A, i_Lo=1.666667e+01 A, V_Co=1.200000e+01 V`

## What It Models

This deck models an asymmetric half-bridge supply. Two primary switches drive a transformer through
a series blocking capacitor so the applied volt-seconds alternate asymmetrically. The secondary uses
a center-tapped rectifier and an output LC filter for a low-voltage, high-current output.

## Circuit Walkthrough

- `Vdc` is the 400 V input bus, and `S1`/`S2` are the complementary half-bridge switches driven by `Vpwm_Q1` and `Vpwm_Q2`.
- `C_b` is the blocking/energy-transfer capacitor. Its initial voltage is part of the steady-state starting point.
- `L_lk` represents primary leakage inductance, while `L_pri`, `L_sec_a`, `L_sec_b`, and the `K` statements form the transformer.
- `D_ra` and `D_rb` rectify the two secondary halves into `out_rect`; `L_o`, `C_o`, and `R_load` create the output filter/load.
- `Evab`, `Evpri_w`, and the secondary voltage-controlled sources are probe-only elements for differential winding voltages.

## Interpreting The Saved Waveforms

- `v(vab)` is the primary applied bridge voltage across the blocking-capacitor/transformer path.
- `v(sw)` and `v(pri_top)` separate the switch node from the capacitor-fed primary node.
- `i(Vcb_sense)` is useful for seeing the blocking-capacitor energy exchange.
- `v(out_node)` is the output-filter node; `i(Vout_sense)` is the output return probe.

A useful result shows alternating primary voltage pulses, a blocking capacitor voltage that remains
near its initialized bias, alternating secondary diode currents, and an output node near the
intended 12 V operating point.

## Simulation Setup

- Transient command:

```spice
.tran 5.000000e-08 2.500000e-04 2.000000e-04 uic
```

- Saved waveform set:

```spice
.save v(vab) v(sw) v(pri_top) v(out_node) v(vin_dc) v(vpri_w) v(vsec_a_w) v(vsec_b_w) i(Vpri_sense) i(Vcb_sense) i(Vsec_a_sense) i(Vsec_b_sense) i(Vout_sense) i(Vdc) i(Vq1_sense)
```

- Startup aids and initial conditions:

```spice
.nodeset v(co_top)=1.200000e+01 v(pri_top)=1.600000e+02 v(out_rect)=1.270000e+01 v(sec_a_d)=1.270000e+01 v(sec_b_d)=1.270000e+01
```

- Solver options are tuned for switching transients, usually with relaxed tolerances and Gear integration where the generated deck needs damping.

## Modeling Notes

The model uses ideal switches and diodes plus snubbers. It starts from calculated initial currents
and capacitor voltage, so it is better for viewing steady-state behavior than for cold-start
behavior.

The inserted zero-volt sources named `V*_sense` are current probes. In ngspice, current through a voltage source follows the source terminal ordering, so a plotted current may have the opposite sign from an intuitive power-flow arrow.

## Run It

Run from this folder with:

```sh
ngspice -b -r /tmp/asymmetric_half_bridge_converter.raw asymmetric_half_bridge_converter.cir
```
