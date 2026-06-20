# SEPIC Converter

Source: OpenMagnetics Design Wizards
Source URL: https://openmagnetics.com/wizards_landing
Wizard: SEPIC Converter wizard
Topology key: `sepicConverter`
Generator: `generate_sepic_ngspice_circuit`
Generated on: 2026-06-20

Files:
- `sepic_converter.cir`: generated ngspice circuit deck.

Run:

```sh
ngspice -b -r openmagnetics_sepic_converter.raw sepic_converter.cir
```

This deck is generated from the default OpenMagnetics wizard example payload. Edit the `.cir` file directly for local experiments, or regenerate a fresh deck from the OpenMagnetics wizard UI for a different design point.
