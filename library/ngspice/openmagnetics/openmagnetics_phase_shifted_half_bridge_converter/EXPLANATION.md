# Phase-Shifted Half Bridge Converter Explanation

This note explains `phase_shifted_half_bridge_converter.cir`, the OpenMagnetics-generated ngspice deck in this folder.

## Design Point

- `Phase-Shifted Half Bridge (PSHB) - three-level Pinheiro-Barbi NPC`
- `Vin=400V (primary swings +Vin/2 / 0 / -Vin/2 via 3-level NPC), Vo=12V, Fs=100kHz, Deff=0.4, outputs=1`
- `n=8.33333, Lr=2uH, Lm=1000uH, Lo=14.6818uH, rect=2`
- `Bridge: single 3-level NPC leg (4 stacked S-switches + 2 NPC clamp diodes`
- `+ per-switch RC snubbers). Same modeling approach as DAB/PSFB (real S-switches`
- `with PWM gates and DIDEAL antiparallel body diodes). DC1/DC2 anchor the inner`
- `nodes to mid_cap (Vin/2) during the freewheel intervals when only one inner`
- `switch conducts. Transformer primary connects between point 'a' (leg midpoint)`
- `and 'b' (split-cap midpoint), so vab swings +Vin/2 / 0 / -Vin/2 / 0.`
- `Reference: Pinheiro & Barbi, IEEE TPE 8(4) 1993; Barbi & Pottker, Springer 2018.`

## What It Models

This deck models a three-level neutral-point-clamped phase-shifted half bridge. A split 400 V bus
creates a midpoint, four stacked switches generate +Vin/2, 0, and -Vin/2 primary states, and a
transformer plus diode bridge feeds a 12 V output filter.

## Circuit Walkthrough

- `C_split_hi` and `C_split_lo` establish the midpoint `mid_cap` at about 200 V.
- `S1` through `S4` are the stacked NPC switches; `DC1` and `DC2` are clamp diodes to the midpoint.
- `Evab` reports primary applied voltage between `bridge_a` and `mid_cap`.
- `L_series`, `L_pri`, `L_sec_o1`, and `K1` model leakage/transformer behavior.
- `D_r1_o1` through `D_r4_o1` and `L_out_o1`/`C_out_o1` form the rectified 12 V output.

## Interpreting The Saved Waveforms

- `v(vab)` shows the three-level primary waveform.
- `v(mid_cap)`, `v(nH)`, and `v(nL)` show neutral-point and clamp-node behavior.
- `i(Vpri_sense)` is the primary current through the series inductance.
- `v(vsec_w_o1)` and secondary sense currents show transformer/rectifier conduction.
- `v(out_node_o1)` is the output voltage.

The primary waveform should step among positive, zero, and negative half-bus levels rather than
full-bus square-wave levels. The output is precharged near 12 V and uses nodesets to help
convergence.

## Simulation Setup

- Transient command:

```spice
.tran 5.000000e-08 1.000000e-04 5.000000e-05
```

- Saved waveform set:

```spice
.save v(vin_dc) v(vab) v(bridge_a) v(mid_cap) v(nH) v(nL) v(vpri_w) i(Vpri_sense) i(Vdc) i(Vq1_sense) v(out_node_o1) v(vsec_w_o1) i(Vsec1_sense_o1) i(Vsec2_sense_o1) i(Vout_sense_o1)
```

- Startup aids and initial conditions:

```spice
.ic v(mid_cap)=2.000000e+02 v(out_node_o1)=1.200000e+01
.nodeset v(rec_a_o1)=1.270000e+01 v(rec_b_o1)=1.270000e+01 v(out_rect_o1)=1.200000e+01 v(sec_a_o1)=1.270000e+01 v(sec_b_o1)=1.270000e+01
```

- Solver options are tuned for switching transients, usually with relaxed tolerances and Gear integration where the generated deck needs damping.

## Modeling Notes

The deck is a power-stage timing model with ideal switches and clamp diodes. Neutral-point balance
is represented by large split capacitors, not an active balancing controller.

The inserted zero-volt sources named `V*_sense` are current probes. In ngspice, current through a voltage source follows the source terminal ordering, so a plotted current may have the opposite sign from an intuitive power-flow arrow.

## Run It

Run from this folder with:

```sh
ngspice -b -r /tmp/phase_shifted_half_bridge_converter.raw phase_shifted_half_bridge_converter.cir
```
