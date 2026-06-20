# SEPIC_PCM

- Simulator: LTspice
- Source model: `library/ltspice/example/02_DC_DC_Converters/02_Boost_BuckBoost/SEPIC_PCM/SEPIC_PCM.asc`

## Description

- Peak Current Mode Control SEPIC
- 2025-07-21
- 2025-02-11       Initial release\n2025-05-31       Changed FRA stimulus amplitude\n2025-07-21       Added .options command to specify integration method.

## Self-Contained Files

The `source/` folder contains the schematic/netlist files from the model directory plus the referenced PowerSim symbol and subcircuit files required by this schematic. Referenced PowerSim files are placed beside the main LTspice schematic so the bare symbol names resolve locally.
