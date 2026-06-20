# Push-Pull Converter

Source: OpenMagnetics Design Wizards
Source URL: https://openmagnetics.com/wizards_landing
Wizard: Push-Pull Converter wizard
Topology key: `pushPullConverter`
Generator: `generate_push_pull_ngspice_circuit`
Generated on: 2026-06-20

Files:
- `push_pull_converter.cir`: generated ngspice circuit deck.

Run:

```sh
ngspice -b -r openmagnetics_push_pull_converter.raw push_pull_converter.cir
```

This deck is generated from the default OpenMagnetics wizard example payload. Edit the `.cir` file directly for local experiments, or regenerate a fresh deck from the OpenMagnetics wizard UI for a different design point.
