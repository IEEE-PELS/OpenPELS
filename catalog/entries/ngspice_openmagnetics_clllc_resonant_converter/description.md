# CLLLC Resonant Converter

Source: OpenMagnetics Design Wizards
Source URL: https://openmagnetics.com/wizards_landing
Wizard: CLLLC Resonant Converter wizard
Topology key: `clllcResonantConverter`
Generator: `generate_clllc_ngspice_circuit`
Generated on: 2026-06-20

Files:
- `clllc_resonant_converter.cir`: generated ngspice circuit deck.

Run:

```sh
ngspice -b -r openmagnetics_clllc_resonant_converter.raw clllc_resonant_converter.cir
```

This deck is generated from the default OpenMagnetics wizard example payload. Edit the `.cir` file directly for local experiments, or regenerate a fresh deck from the OpenMagnetics wizard UI for a different design point.
