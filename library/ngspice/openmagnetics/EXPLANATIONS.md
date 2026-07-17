# OpenMagnetics ngspice Simulation Explanations

This index links the per-deck interpretation notes for the OpenMagnetics-generated ngspice simulations. Each `EXPLANATION.md` describes what the corresponding `.cir` file models, how the main elements map to the topology, which saved waveforms matter, and what limitations to keep in mind.

I sanity-ran all 25 decks in batch mode with local `ngspice -b`; each completed successfully and wrote a raw file under `/tmp/openmagnetics_ngspice_check`. The raw files are not checked in.

## Decks

| Deck | Circuit | Explanation | Focus |
| --- | --- | --- | --- |
| Active Clamp Forward Converter | [`active_clamp_forward_converter.cir`](openmagnetics_active_clamp_forward_converter/active_clamp_forward_converter.cir) | [`EXPLANATION.md`](openmagnetics_active_clamp_forward_converter/EXPLANATION.md) | Forward converter with active clamp reset and one secondary output. |
| Asymmetric Half Bridge Converter | [`asymmetric_half_bridge_converter.cir`](openmagnetics_asymmetric_half_bridge_converter/asymmetric_half_bridge_converter.cir) | [`EXPLANATION.md`](openmagnetics_asymmetric_half_bridge_converter/EXPLANATION.md) | AHB isolated converter with series blocking capacitor and center-tapped rectifier. |
| Boost Converter | [`boost_converter.cir`](openmagnetics_boost_converter/boost_converter.cir) | [`EXPLANATION.md`](openmagnetics_boost_converter/EXPLANATION.md) | Non-isolated open-loop boost converter. |
| Buck Converter | [`buck_converter.cir`](openmagnetics_buck_converter/buck_converter.cir) | [`EXPLANATION.md`](openmagnetics_buck_converter/EXPLANATION.md) | Non-isolated open-loop asynchronous buck converter. |
| CLLC Resonant Converter | [`cllc_resonant_converter.cir`](openmagnetics_cllc_resonant_converter/cllc_resonant_converter.cir) | [`EXPLANATION.md`](openmagnetics_cllc_resonant_converter/EXPLANATION.md) | Bidirectional CLLC resonant tank with active primary and synchronous secondary bridge. |
| CLLLC Resonant Converter | [`clllc_resonant_converter.cir`](openmagnetics_clllc_resonant_converter/clllc_resonant_converter.cir) | [`EXPLANATION.md`](openmagnetics_clllc_resonant_converter/EXPLANATION.md) | Symmetric bidirectional CLLLC resonant converter with HV and LV active bridges. |
| Common Mode Choke EMI Test Circuit | [`common_mode_choke.cir`](openmagnetics_common_mode_choke/common_mode_choke.cir) | [`EXPLANATION.md`](openmagnetics_common_mode_choke/EXPLANATION.md) | LISN-style common-mode noise attenuation test. |
| Cuk Converter | [`cuk_converter.cir`](openmagnetics_cuk_converter/cuk_converter.cir) | [`EXPLANATION.md`](openmagnetics_cuk_converter/EXPLANATION.md) | Inverting non-isolated Cuk converter with input and output inductors. |
| Differential Mode Choke LC Filter Test Circuit | [`differential_mode_choke.cir`](openmagnetics_differential_mode_choke/differential_mode_choke.cir) | [`EXPLANATION.md`](openmagnetics_differential_mode_choke/EXPLANATION.md) | Differential-mode LC filter response with injected high-frequency noise. |
| Dual Active Bridge Converter | [`dual_active_bridge_converter.cir`](openmagnetics_dual_active_bridge_converter/dual_active_bridge_converter.cir) | [`EXPLANATION.md`](openmagnetics_dual_active_bridge_converter/EXPLANATION.md) | Isolated bidirectional DAB with phase-shifted primary and secondary bridges. |
| Flyback Converter | [`flyback_converter.cir`](openmagnetics_flyback_converter/flyback_converter.cir) | [`EXPLANATION.md`](openmagnetics_flyback_converter/EXPLANATION.md) | Isolated flyback converter with one secondary output. |
| Four-Switch Buck-Boost Converter | [`four_switch_buck_boost_converter.cir`](openmagnetics_four_switch_buck_boost_converter/four_switch_buck_boost_converter.cir) | [`EXPLANATION.md`](openmagnetics_four_switch_buck_boost_converter/EXPLANATION.md) | Non-isolated 4-switch buck-boost operating in boost region. |
| Isolated Buck-Boost Converter | [`isolated_buck_boost_converter.cir`](openmagnetics_isolated_buck_boost_converter/isolated_buck_boost_converter.cir) | [`EXPLANATION.md`](openmagnetics_isolated_buck_boost_converter/EXPLANATION.md) | Multi-output isolated buck-boost/flyback-style coupled-inductor converter. |
| Isolated Buck Converter | [`isolated_buck_converter.cir`](openmagnetics_isolated_buck_converter/isolated_buck_converter.cir) | [`EXPLANATION.md`](openmagnetics_isolated_buck_converter/EXPLANATION.md) | Flybuck-style isolated buck with synchronous primary switch pair. |
| LLC Resonant Converter | [`llc_resonant_converter.cir`](openmagnetics_llc_resonant_converter/llc_resonant_converter.cir) | [`EXPLANATION.md`](openmagnetics_llc_resonant_converter/EXPLANATION.md) | Full-bridge LLC resonant converter with integrated leakage inductance. |
| Phase-Shifted Full Bridge Converter | [`phase_shifted_full_bridge_converter.cir`](openmagnetics_phase_shifted_full_bridge_converter/phase_shifted_full_bridge_converter.cir) | [`EXPLANATION.md`](openmagnetics_phase_shifted_full_bridge_converter/EXPLANATION.md) | PSFB isolated converter with output inductor and diode bridge rectifier. |
| Phase-Shifted Half Bridge Converter | [`phase_shifted_half_bridge_converter.cir`](openmagnetics_phase_shifted_half_bridge_converter/phase_shifted_half_bridge_converter.cir) | [`EXPLANATION.md`](openmagnetics_phase_shifted_half_bridge_converter/EXPLANATION.md) | Three-level NPC phase-shifted half bridge with isolated rectified output. |
| Power Factor Correction Boost Stage | [`power_factor_correction.cir`](openmagnetics_power_factor_correction/power_factor_correction.cir) | [`EXPLANATION.md`](openmagnetics_power_factor_correction/EXPLANATION.md) | Open-loop boost PFC-like power stage at a fixed line/input point. |
| Push-Pull Converter | [`push_pull_converter.cir`](openmagnetics_push_pull_converter/push_pull_converter.cir) | [`EXPLANATION.md`](openmagnetics_push_pull_converter/EXPLANATION.md) | Center-tapped push-pull converter with alternating primary switches. |
| SEPIC Converter | [`sepic_converter.cir`](openmagnetics_sepic_converter/sepic_converter.cir) | [`EXPLANATION.md`](openmagnetics_sepic_converter/EXPLANATION.md) | Non-inverting SEPIC converter with uncoupled inductors. |
| Series Resonant Converter | [`series_resonant_converter.cir`](openmagnetics_series_resonant_converter/series_resonant_converter.cir) | [`EXPLANATION.md`](openmagnetics_series_resonant_converter/EXPLANATION.md) | Full-bridge SRC with explicit series Lr-Cr tank and diode rectifier. |
| Single-Switch Forward Converter | [`single_switch_forward_converter.cir`](openmagnetics_single_switch_forward_converter/single_switch_forward_converter.cir) | [`EXPLANATION.md`](openmagnetics_single_switch_forward_converter/EXPLANATION.md) | Forward converter with demagnetizing winding reset. |
| Two-Switch Forward Converter | [`two_switch_forward_converter.cir`](openmagnetics_two_switch_forward_converter/two_switch_forward_converter.cir) | [`EXPLANATION.md`](openmagnetics_two_switch_forward_converter/EXPLANATION.md) | Forward converter with two primary switches and passive reset diodes. |
| Weinberg Converter | [`weinberg_converter.cir`](openmagnetics_weinberg_converter/weinberg_converter.cir) | [`EXPLANATION.md`](openmagnetics_weinberg_converter/EXPLANATION.md) | Classic Weinberg boost-derived push-pull converter with coupled input inductor. |
| Zeta Converter | [`zeta_converter.cir`](openmagnetics_zeta_converter/zeta_converter.cir) | [`EXPLANATION.md`](openmagnetics_zeta_converter/EXPLANATION.md) | Non-isolated non-inverting zeta converter. |

## Common Reading Notes

- These are mostly fixed-duty, open-loop transient decks. A correct-looking waveform means the power-stage timing is plausible; it does not prove closed-loop regulation.
- Most switch models are ideal `SW` devices with simple Ron/Roff values, often paired with ideal diodes and RC snubbers for convergence.
- The `.save` statements intentionally keep only selected nodes and currents. Add more `.save` probes before rerunning if a device or internal state is not visible in the raw file.
- Many converter decks use `.ic`, `.nodeset`, or `UIC` to start near steady state. That makes ripple and stress inspection easier, but it means startup behavior is usually not represented.
- Current probes are zero-volt voltage sources. Always check the source terminal order before interpreting current sign.
