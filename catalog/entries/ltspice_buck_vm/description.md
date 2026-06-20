# BUCK_VM

- Simulator: LTspice
- Source model: `library/ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_VM/BUCK_VM.asc`

## Description

- Voltage Mode Synchronous Buck
- 2025-07-21
- Vin=5V, Vout=1V/1A, fsw=2MHz
- <Revision History>\n2024-12-29: Initial version\n2025-07-21: \n - Specified integration method using .options\n - fixed duplication of fp1/2 definition at X5(TYPE3)

## Self-Contained Files

The `source/` folder contains the schematic/netlist files from the model directory plus the referenced PowerSim symbol and subcircuit files required by this schematic. Referenced PowerSim files are placed beside the main LTspice schematic so the bare symbol names resolve locally.
