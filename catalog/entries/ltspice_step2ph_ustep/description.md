# STEP2PH_uSTEP

- Simulator: LTspice
- Source model: `library/ltspice/example/05_MotorDriveAndControl/01_StepperMotorDrives/STEP2PH_uSTEP/STEP2PH_uSTEP.asc`

## Description

- 2 Phase Stepper Motor, 256 micro step open loop control
- Stepper Motor
- 2025.09.04
- Power Stage
- Clock
- Power
- Micro step control
- <Revision History>\n2025-07-21: Initial version\n2025-09-04: \n - Reloaded updated 2PH STEPPER model.\n - Increased rotor friction B of STEPPER to damp mechanical oscillation.

## Self-Contained Files

The `source/` folder contains the schematic/netlist files from the model directory plus the referenced PowerSim symbol and subcircuit files required by this schematic. Referenced PowerSim files are placed beside the main LTspice schematic so the bare symbol names resolve locally.
