# OpenMagnetics Wizard ngspice Exports

The `openmagnetics_*` directories contain ngspice circuit decks generated from the OpenMagnetics Design Wizards at https://openmagnetics.com/wizards_landing.

The landing page did not expose static downloadable ngspice archives. These files were produced with the same OpenMagnetics WebAssembly export functions used by the site's "SPICE Code" action.

Generated on: 2026-06-20
Observed app bundle version: `2026-06-18-wasm-mkf-6fa24c02`

Detailed interpretation notes are collected in [`openmagnetics/EXPLANATIONS.md`](openmagnetics/EXPLANATIONS.md), with a per-deck `EXPLANATION.md` beside each generated `.cir` file.

## Generated Decks

| Wizard | Topology | Generator | Deck |
| --- | --- | --- | --- |
| Common Mode Choke | `commonModeChoke` | `generate_cmc_ngspice_circuit` | [`common_mode_choke.cir`](openmagnetics_common_mode_choke/common_mode_choke.cir) |
| Differential Mode Choke | `differentialModeChoke` | `generate_dmc_ngspice_circuit` | [`differential_mode_choke.cir`](openmagnetics_differential_mode_choke/differential_mode_choke.cir) |
| Flyback Converter | `flybackConverter` | `generate_flyback_ngspice_circuit` | [`flyback_converter.cir`](openmagnetics_flyback_converter/flyback_converter.cir) |
| Buck Converter | `buckConverter` | `generate_buck_ngspice_circuit` | [`buck_converter.cir`](openmagnetics_buck_converter/buck_converter.cir) |
| Boost Converter | `boostConverter` | `generate_boost_ngspice_circuit` | [`boost_converter.cir`](openmagnetics_boost_converter/boost_converter.cir) |
| SEPIC Converter | `sepicConverter` | `generate_sepic_ngspice_circuit` | [`sepic_converter.cir`](openmagnetics_sepic_converter/sepic_converter.cir) |
| Isolated Buck Converter | `isolatedBuckConverter` | `generate_isolated_buck_ngspice_circuit` | [`isolated_buck_converter.cir`](openmagnetics_isolated_buck_converter/isolated_buck_converter.cir) |
| Isolated Buck-Boost Converter | `isolatedBuckBoostConverter` | `generate_isolated_buck_boost_ngspice_circuit` | [`isolated_buck_boost_converter.cir`](openmagnetics_isolated_buck_boost_converter/isolated_buck_boost_converter.cir) |
| Push-Pull Converter | `pushPullConverter` | `generate_push_pull_ngspice_circuit` | [`push_pull_converter.cir`](openmagnetics_push_pull_converter/push_pull_converter.cir) |
| Single-Switch Forward Converter | `singleSwitchForwardConverter` | `generate_forward_ngspice_circuit` | [`single_switch_forward_converter.cir`](openmagnetics_single_switch_forward_converter/single_switch_forward_converter.cir) |
| Two-Switch Forward Converter | `twoSwitchForwardConverter` | `generate_two_switch_forward_ngspice_circuit` | [`two_switch_forward_converter.cir`](openmagnetics_two_switch_forward_converter/two_switch_forward_converter.cir) |
| Active Clamp Forward Converter | `activeClampForwardConverter` | `generate_active_clamp_forward_ngspice_circuit` | [`active_clamp_forward_converter.cir`](openmagnetics_active_clamp_forward_converter/active_clamp_forward_converter.cir) |
| Power Factor Correction | `powerFactorCorrection` | `generate_boost_ngspice_circuit` | [`power_factor_correction.cir`](openmagnetics_power_factor_correction/power_factor_correction.cir) |
| Dual Active Bridge Converter | `dualActiveBridgeConverter` | `generate_dab_ngspice_circuit` | [`dual_active_bridge_converter.cir`](openmagnetics_dual_active_bridge_converter/dual_active_bridge_converter.cir) |
| LLC Resonant Converter | `llcResonantConverter` | `generate_llc_ngspice_circuit` | [`llc_resonant_converter.cir`](openmagnetics_llc_resonant_converter/llc_resonant_converter.cir) |
| CLLC Resonant Converter | `cllcResonantConverter` | `generate_cllc_ngspice_circuit` | [`cllc_resonant_converter.cir`](openmagnetics_cllc_resonant_converter/cllc_resonant_converter.cir) |
| Phase-Shifted Full Bridge Converter | `phaseShiftedFullBridgeConverter` | `generate_psfb_ngspice_circuit` | [`phase_shifted_full_bridge_converter.cir`](openmagnetics_phase_shifted_full_bridge_converter/phase_shifted_full_bridge_converter.cir) |
| Phase-Shifted Half Bridge Converter | `phaseShiftedHalfBridgeConverter` | `generate_pshb_ngspice_circuit` | [`phase_shifted_half_bridge_converter.cir`](openmagnetics_phase_shifted_half_bridge_converter/phase_shifted_half_bridge_converter.cir) |
| Asymmetric Half Bridge Converter | `asymmetricHalfBridgeConverter` | `generate_ahb_ngspice_circuit` | [`asymmetric_half_bridge_converter.cir`](openmagnetics_asymmetric_half_bridge_converter/asymmetric_half_bridge_converter.cir) |
| Cuk Converter | `cukConverter` | `generate_cuk_ngspice_circuit` | [`cuk_converter.cir`](openmagnetics_cuk_converter/cuk_converter.cir) |
| Zeta Converter | `zetaConverter` | `generate_zeta_ngspice_circuit` | [`zeta_converter.cir`](openmagnetics_zeta_converter/zeta_converter.cir) |
| Four-Switch Buck-Boost Converter | `fourSwitchBuckBoostConverter` | `generate_four_switch_buck_boost_ngspice_circuit` | [`four_switch_buck_boost_converter.cir`](openmagnetics_four_switch_buck_boost_converter/four_switch_buck_boost_converter.cir) |
| Weinberg Converter | `weinbergConverter` | `generate_weinberg_ngspice_circuit` | [`weinberg_converter.cir`](openmagnetics_weinberg_converter/weinberg_converter.cir) |
| CLLLC Resonant Converter | `clllcResonantConverter` | `generate_clllc_ngspice_circuit` | [`clllc_resonant_converter.cir`](openmagnetics_clllc_resonant_converter/clllc_resonant_converter.cir) |
| Series Resonant Converter | `seriesResonantConverter` | `generate_src_ngspice_circuit` | [`series_resonant_converter.cir`](openmagnetics_series_resonant_converter/series_resonant_converter.cir) |

## Not Exported

- Vienna Rectifier: The current OpenMagnetics task queue exposes a wizard but no ngspice export function mapping.
- Current Transformer: The WebAssembly bundle exposes process_current_transformer, but no current-transformer ngspice generator.

## Source Notes

- Source landing page: https://openmagnetics.com/wizards_landing
- These checked-in folders keep only runnable ngspice decks and short usage notes.
- Temporary OpenMagnetics WASM export metadata was removed to keep `library/ngspice/` focused as a simulation library.

## Batch Validation

The exported decks use `.save` statements. For ngspice batch runs, provide a raw output target:

```sh
ngspice -b -r /tmp/buck_converter.raw openmagnetics_buck_converter/buck_converter.cir
```
