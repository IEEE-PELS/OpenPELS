# Differential Mode Choke

Source: OpenMagnetics Design Wizards
Source URL: https://openmagnetics.com/wizards_landing
Wizard: Differential Mode Choke wizard
Topology key: `differentialModeChoke`
Generator: `generate_dmc_ngspice_circuit`
Generated on: 2026-06-20

Files:
- `differential_mode_choke.cir`: generated ngspice circuit deck.

Run:

```sh
ngspice -b -r openmagnetics_differential_mode_choke.raw differential_mode_choke.cir
```

This deck is generated from the default OpenMagnetics wizard example payload. Edit the `.cir` file directly for local experiments, or regenerate a fresh deck from the OpenMagnetics wizard UI for a different design point.
