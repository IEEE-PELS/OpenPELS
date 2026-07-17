# Series Resonant Converter Explanation

This note explains `series_resonant_converter.cir`, the OpenMagnetics-generated ngspice deck in this folder.

## Design Point

- `SRC Series Resonant Converter v0.1 (Behavioural PULSE bridge, separate Lr)`
- `Full-Bridge, full-bridge diode rectifier`
- `Vin=400V  fsw=100kHz  outputs=1`
- `Lr=412.82uH  Cr=6.13592nF  Lpri=4128.2uH`
- `output 0: Vout=48V Iout=10.4167A n=8.33`

## What It Models

This deck models a full-bridge series resonant converter. A square-wave bridge excites an explicit
series resonant capacitor and inductor before the transformer, and a secondary diode bridge
rectifies into a 48 V output load.

## Circuit Walkthrough

- `Vbridge` is a behavioral full-bridge source swinging between -400 V and +400 V.
- `Cr` and `Lr` are the explicit series resonant tank elements.
- `Lpri`, `Lsec_o1`, and `K1` provide the transformer coupling.
- `Dh*` and `Dl*` are the full-bridge secondary rectifier diodes.
- `Cout_o1`, `Resr_o1`, and `Rload_o1` form the output stage.

## Interpreting The Saved Waveforms

- `v(bridge_a)`/`v(bridge_b)` show the square-wave excitation.
- `i(Vpri_sense)` shows the series resonant tank current.
- `v(pri_top)` and `v(pri_bot)` show primary winding terminals.
- `v(sec_pos_o1)`/`v(sec_neg_o1)` show rectifier input nodes.
- `v(vout_cap_o1)` is the output capacitor/load voltage.

The tank current should ring at the series resonance shaped by load and switching frequency. The
output is initialized near 48 V so the saved window focuses on steady-state rectification.

## Simulation Setup

- Transient command:

```spice
.tran 5.000000e-08 1.500000e-04 1.000000e-04 5.000000e-08 UIC
```

- Saved waveform set:

```spice
.save v(vdc_supply) i(Vdc_supply) v(pri_top) v(pri_bot) i(Vpri_sense) v(bridge_a) v(bridge_b) v(sec_pos_o1) v(sec_neg_o1) v(vout_pos_o1) v(vout_cap_o1) i(Vsec_sense_o1)
```

- Startup aids and initial conditions:

```spice
.ic v(vout_cap_o1)=4.800000e+01 v(cr_lr)=0
```

- Solver options are tuned for switching transients, usually with relaxed tolerances and Gear integration where the generated deck needs damping.

## Modeling Notes

The full bridge is a voltage source, not device-level switches. Use this for tank/current
interpretation rather than switching-loss or ZVS analysis.

The inserted zero-volt sources named `V*_sense` are current probes. In ngspice, current through a voltage source follows the source terminal ordering, so a plotted current may have the opposite sign from an intuitive power-flow arrow.

## Run It

Run from this folder with:

```sh
ngspice -b -r /tmp/series_resonant_converter.raw series_resonant_converter.cir
```
