# C3L vs Xfly6S vs Xfly8S, With and Without DCR Mismatch

This folder contains the post-processing script for comparing the three validated transistor-level decks under:

- no coupled-inductor DCR mismatch: `Rl1 = Rl2 = 20 mOhm`
- DCR mismatch: `Rl1 = 20 mOhm`, `Rl2 = 25 mOhm`

The script reads:

- `output/c3l_xfly6s_same_op_compare/same_operating_point_comparison.json`
- `output/c3l_xfly6s_dcr_imbalance_compare/dcr_imbalance_comparison.json`

Run:

```sh
python3 library/ngspice/studies/c3l_xfly6s_xfly8s_mismatch_compare/compare_with_without_dcr_mismatch.py
python3 library/ngspice/studies/c3l_xfly6s_xfly8s_mismatch_compare/plot_steady_state_waveforms.py
```

Outputs are written to `output/c3l_xfly6s_xfly8s_mismatch_compare/`.
