# Single-Switch Forward Converter

Source: OpenMagnetics Design Wizards
Source URL: https://openmagnetics.com/wizards_landing
Wizard: Single-Switch Forward Converter wizard
Topology key: `singleSwitchForwardConverter`
Generator: `generate_forward_ngspice_circuit`
Generated on: 2026-06-20

Files:
- `single_switch_forward_converter.cir`: generated ngspice circuit deck.

Run:

```sh
ngspice -b -r openmagnetics_single_switch_forward_converter.raw single_switch_forward_converter.cir
```

This deck is generated from the default OpenMagnetics wizard example payload. Edit the `.cir` file directly for local experiments, or regenerate a fresh deck from the OpenMagnetics wizard UI for a different design point.
