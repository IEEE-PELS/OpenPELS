# Power Factor Correction

Source: OpenMagnetics Design Wizards
Source URL: https://openmagnetics.com/wizards_landing
Wizard: PFC wizard
Topology key: `powerFactorCorrection`
Generator: `generate_boost_ngspice_circuit`
Generated on: 2026-06-20

Files:
- `power_factor_correction.cir`: generated ngspice circuit deck.

Run:

```sh
ngspice -b -r openmagnetics_power_factor_correction.raw power_factor_correction.cir
```

This deck is generated from the default OpenMagnetics wizard example payload. Edit the `.cir` file directly for local experiments, or regenerate a fresh deck from the OpenMagnetics wizard UI for a different design point.

Notes:
- The OpenMagnetics UI maps this wizard to the boost ngspice generator.
