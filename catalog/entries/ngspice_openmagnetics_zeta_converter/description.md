# Zeta Converter

Source: OpenMagnetics Design Wizards
Source URL: https://openmagnetics.com/wizards_landing
Wizard: Zeta Converter wizard
Topology key: `zetaConverter`
Generator: `generate_zeta_ngspice_circuit`
Generated on: 2026-06-20

Files:
- `zeta_converter.cir`: generated ngspice circuit deck.

Run:

```sh
ngspice -b -r openmagnetics_zeta_converter.raw zeta_converter.cir
```

This deck is generated from the default OpenMagnetics wizard example payload. Edit the `.cir` file directly for local experiments, or regenerate a fresh deck from the OpenMagnetics wizard UI for a different design point.
