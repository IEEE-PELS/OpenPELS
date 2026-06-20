# Source Notes

Source file: `Nvidia-ChenKudva.pdf`

Figure 1 is on page 4. The PDF describes the left panel as an XBFLY standard switching cell with eight active switches and the right panel as one implementation with device choices, self-bootstrapping, level shifting, and midpoint clamping.

Relevant extracted context:

- The text identifies the architecture as an Autonomously Cross-Balanced Flying-Capacitor converter using cross-connected flying capacitors and coupled inductors.
- The Figure 1 left cell contains two switch branches, two x-linked flying capacitors, and coupled inductors.
- The right-panel embodiment implements S1a/S2a as PMOS devices and the remaining devices as NMOS devices.
- The right-panel text states that S1b/S2b gate terminals are connected to cross-linked capacitor switch-node voltage for self-balancing of stacked switch stress.
- The text says Figure 1 uses midpoint clamping around 1/2 Vin, and later describes the architecture as a 4:1 dc-dc converter benchmark.

Simulation interpretation:

- Model the left panel as the power topology.
- Record right-panel driver and clamp details as metadata rather than adding gate-driver subcircuits.
- Use 12 V to nominal 1.8 V, 10 A, 500 kHz as a 30% duty topology-validation operating point because Figure 1 does not provide numeric specs.
- Treat S1b and S2b as effective ideal switches that close with S1c/S2c for the power path. This approximates the conduction path while preserving the graph distinction that these devices are self-driven in the implementation.
- Model the coupled inductor with positive `K=0.7` and opposite physical dots: `LX1` dotted at the left switch-node side, `LX2` dotted at the output side. This follows the Figure 1 dot placement and makes interleaved ripple cancel.
