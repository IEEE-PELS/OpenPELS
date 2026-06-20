# BUCK-BOOST_VM

- Simulator: LTspice
- Source model: `library/ltspice/example/02_DC_DC_Converters/02_Boost_BuckBoost/BUCK_BOOST_VM/BUCK-BOOST_VM.asc`

## Description

- Voltage Mode Buck-Boost Converter
- 2025-08-31
- 2024-12-29      Initial release\n2025-08-24      Changed from PWM to SAW+CMP to enable phase shift between buck and boost.\n2025-08-31      Changed error amp to TYPE2_gm to improve softstart behaviour.
- softstart
- gm

## Self-Contained Files

The `source/` folder contains the schematic/netlist files from the model directory plus the referenced PowerSim symbol and subcircuit files required by this schematic. Referenced PowerSim files are placed beside the main LTspice schematic so the bare symbol names resolve locally.
