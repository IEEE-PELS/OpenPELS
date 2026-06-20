# Dual Active Bridge Converter

Source: OpenMagnetics Design Wizards
Source URL: https://openmagnetics.com/wizards_landing
Wizard: Dual Active Bridge wizard
Topology key: `dualActiveBridgeConverter`
Generator: `generate_dab_ngspice_circuit`
Generated on: 2026-06-20

Files:
- `dual_active_bridge_converter.cir`: generated ngspice circuit deck.

Run:

```sh
ngspice -b -r openmagnetics_dual_active_bridge_converter.raw dual_active_bridge_converter.cir
```

This deck is generated from the default OpenMagnetics wizard example payload. Edit the `.cir` file directly for local experiments, or regenerate a fresh deck from the OpenMagnetics wizard UI for a different design point.
