# BUCK_COT_ADP

- Simulator: LTspice
- Source model: `library/ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_COT_ADP/BUCK_COT_ADP.asc`

## Description

- Adaptive Constant Off-time \nPeak Current Mode Control Buck
- 2025-05-31
- Vin=5V, Vout=1V/1A
- PLL
- Reference Clock
- 2025-02-23     Initial release\n2025-05-31    Changed FRA stimulus amplitude

## Self-Contained Files

The `source/` folder contains the schematic/netlist files from the model directory plus the referenced PowerSim symbol and subcircuit files required by this schematic. Referenced PowerSim files are placed beside the main LTspice schematic so the bare symbol names resolve locally.
