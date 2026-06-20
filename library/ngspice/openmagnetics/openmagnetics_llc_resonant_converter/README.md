# LLC Resonant Converter

Source: OpenMagnetics Design Wizards
Source URL: https://openmagnetics.com/wizards_landing
Wizard: LLC Resonant Converter wizard
Topology key: `llcResonantConverter`
Generator: `generate_llc_ngspice_circuit`
Generated on: 2026-06-20

Files:
- `llc_resonant_converter.cir`: generated ngspice circuit deck.

Run:

```sh
ngspice -b -r openmagnetics_llc_resonant_converter.raw llc_resonant_converter.cir
```

This deck is generated from the default OpenMagnetics wizard example payload. Edit the `.cir` file directly for local experiments, or regenerate a fresh deck from the OpenMagnetics wizard UI for a different design point.
