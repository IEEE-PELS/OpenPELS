# BUCK_PCM_discrete

- Simulator: LTspice
- Source model: `library/ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_PCM_discrete/BUCK_PCM_discrete.asc`

## Description

- Discrete Peak Current Mode Control Buck
- 2025-3-23
- Vin=5V, Vout=1V/1A
- A/D
- discrete PI
- D/A
- D/A

## Self-Contained Files

The `source/` folder contains the schematic/netlist files from the model directory plus the referenced PowerSim symbol and subcircuit files required by this schematic. Referenced PowerSim files are placed beside the main LTspice schematic so the bare symbol names resolve locally.
