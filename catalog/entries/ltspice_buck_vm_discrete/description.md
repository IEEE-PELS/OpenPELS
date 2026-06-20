# BUCK_VM_discrete

- Simulator: LTspice
- Source model: `library/ltspice/example/02_DC_DC_Converters/01_BuckFamily/BUCK_VM_discrete/BUCK_VM_discrete.asc`

## Description

- Discrete Time Voltage Mode Synchronous Buck
- 2025-08-23
- Vin=5V, Vout=1V/1A, fsw=2MHz
- discrete PID
- A/D
- DPWM
- 2025-03-23      Initial release\n2025-05-31      Added .option to specify solver and integration method\n2025-08-23      Change the frequency parameter of the SAW model to be defined using f instead of se.

## Self-Contained Files

The `source/` folder contains the schematic/netlist files from the model directory plus the referenced PowerSim symbol and subcircuit files required by this schematic. Referenced PowerSim files are placed beside the main LTspice schematic so the bare symbol names resolve locally.
