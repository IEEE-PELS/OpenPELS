# CLLC Resonant Converter

Source: OpenMagnetics Design Wizards
Source URL: https://openmagnetics.com/wizards_landing
Wizard: CLLC Resonant Converter wizard
Topology key: `cllcResonantConverter`
Generator: `generate_cllc_ngspice_circuit`
Generated on: 2026-06-20

Files:
- `cllc_resonant_converter.cir`: generated ngspice circuit deck.

Run:

```sh
ngspice -b -r openmagnetics_cllc_resonant_converter.raw cllc_resonant_converter.cir
```

This deck is generated from the default OpenMagnetics wizard example payload. Edit the `.cir` file directly for local experiments, or regenerate a fresh deck from the OpenMagnetics wizard UI for a different design point.
