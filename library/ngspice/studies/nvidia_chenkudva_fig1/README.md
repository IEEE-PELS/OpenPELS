# Nvidia-ChenKudva Figure 1 XBFLY-8S Cell

This folder applies the `patent-schematic-to-ngspice` workflow to `Nvidia-ChenKudva.pdf` Figure 1.

Figure 1 contains:

- Left: XBFLY-8S power cell with eight active switches, two cross-linked flying capacitors, and two coupled output inductors.
- Right: one device/driver/clamping implementation. The simulation models the left power cell only.

The source text does not specify a full numeric operating point or gate timing table for Figure 1. The NGSpice deck therefore uses a documented topology-validation case:

- Vin = 12 V
- Duty ratio = 30%
- Nominal Vout = DUTY * Vin/2 = 1.8 V
- Load = 10 A
- fsw = 500 kHz
- A/B interleaved phases with 30% duty and 2 ns non-overlap
- CFLY1 = CFLY2 = Vin/2 initial voltage
- Inductor DCR = 20 mOhm per phase
- Coupled output inductors use `K=+0.7`; `LX1` is dotted at the switch-node side and `LX2` is dotted at the output side, matching the opposite-dot relationship in Figure 1 for ripple cancellation.

The middle stacked devices `S1b` and `S2b` are self-driven/clamping devices in the implementation panel. In this ideal power-stage simulation, they are closed with their effective same-stack series partners to represent the power path.

Validated run:

- Command: `ngspice -b library/ngspice/studies/nvidia_chenkudva_fig1/nvidia_chenkudva_fig1_xbfly8s.cir`
- Transient: 0 to 978 us, `uic`, max step 5 ns, with saved output from 900 us onward
- Measurement window: 900 us to 978 us
- Vout average: 1.69257 V
- Vout min/max: 1.69140 V / 1.69389 V
- Output load current average: 9.40315 A into 0.18 ohm
- LX1/LX2 average currents: 4.70248 A / 4.70055 A

The late-window output plot is flat aside from switching ripple, so the inferred ideal-switch model is treated as settled by the 900-978 us window. With 20 mOhm DCR, the phases current-share closely, but the open-loop output voltage drops below the ideal 1.8 V target because the added winding resistance is not compensated by duty adjustment.
