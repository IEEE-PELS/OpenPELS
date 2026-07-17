# LLC Resonant Converter Explanation

This note explains `llc_resonant_converter.cir`, the OpenMagnetics-generated ngspice deck in this folder.

## Design Point

- `LLC Resonant Converter v3.3 (Integrated Ls)`
- `Full-Bridge`
- `Vin=400V  fsw=100kHz  outputs=1`
- `Ls=165.128uH  Cr=15.3398nF  Lm=825.639uH`
- `output 0: Vout=48V Iout=10.4167A n=8.33`

## What It Models

This deck models a full-bridge LLC converter from a 400 V input to a 48 V output. The resonant
capacitor is explicit, while the resonant inductance is represented through transformer leakage by
using an imperfect coupling coefficient.

## Circuit Walkthrough

- `Vbridge` is a behavioral full-bridge square-wave source from -400 V to +400 V.
- `Cr` is the series resonant capacitor in the primary tank.
- `Lpri`, `Lsec_o1`, and `K1` model magnetizing inductance plus leakage-derived resonant inductance.
- `Dh*` and `Dl*` form a full-bridge diode rectifier on the secondary.
- `Resr_o1`, `Cout_o1`, and `Rload_o1` create the 48 V output filter and load.

## Interpreting The Saved Waveforms

- `v(bridge_a)`/`v(bridge_b)` show the applied bridge drive.
- `v(vpri_w)` and `i(Vpri_sense)` show tank/primary winding voltage and current.
- `v(vsec_w_o1)` and `i(Vsec_sense_o1)` show secondary winding behavior.
- `v(vout_cap_o1)` is the output capacitor/load voltage.

The primary current should be resonant rather than triangular, and the output rectifier currents
should occur around the tank current peaks. The deck starts from a 48 V output initial condition.

## Simulation Setup

- Transient command:

```spice
.tran 5.000000e-08 8.000000e-05 3.000000e-05 5.000000e-08 UIC
```

- Saved waveform set:

```spice
.save v(vin_dc) i(Vin) v(vpri_w) v(pri_top) v(pri_bot) i(Vpri_sense) v(bridge_a) v(bridge_b) v(sec_pos_o1) v(sec_neg_o1) v(vsec_w_o1) v(vout_pos_o1) v(vout_cap_o1) i(Vsec_sense_o1)
```

- Startup aids and initial conditions:

```spice
.ic v(vout_cap_o1)=4.800000e+01
```

- Solver options are tuned for switching transients, usually with relaxed tolerances and Gear integration where the generated deck needs damping.

## Modeling Notes

The bridge is represented by a PULSE voltage source rather than four explicit switches. That makes
tank behavior easy to inspect but hides individual device stress and dead-time effects.

The inserted zero-volt sources named `V*_sense` are current probes. In ngspice, current through a voltage source follows the source terminal ordering, so a plotted current may have the opposite sign from an intuitive power-flow arrow.

## Run It

Run from this folder with:

```sh
ngspice -b -r /tmp/llc_resonant_converter.raw llc_resonant_converter.cir
```
