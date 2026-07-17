# Xfly6S, Xfly8S, and C3L Scaled Comparison

This folder collects the NGSpice decks, plotting scripts, measurement notes, and plots used to compare the simplified transistor-level Xfly6S, Xfly8S, and C3L topologies.

![Topology comparison workflow](plots/workflow/topology_comparison_workflow.svg)

## Operating Point

| Parameter | Value |
|---|---:|
| Vin | 3.6 V |
| Vout target | 0.65 V |
| Output current target | 4 A |
| Load resistance | 0.1625 ohm |
| Static deck duty ratio | 0.40; the GUI infers per-topology duty from the Vout target |
| Xfly6S switching frequency | 100 MHz |
| C3L / Xfly8S switching frequency | 50 MHz |
| Flying capacitors | 100 nF |
| Output capacitance | 100 nF |
| Phase inductance | 3 nH |
| Coupling coefficient | 0.7 |
| Nominal inductor DCR | 20 mohm per phase |
| Mismatch case | L1 DCR = 20 mohm, L2 DCR = 25 mohm |
| Flying-cap startup | Uncharged; no `IC={VHIGH}` precharge |

## Nominal Comparison

The nominal case uses matched 20 mohm DCR in both coupled-inductor phases.

| Topology | Vout avg | Iout avg | IL1 avg | IL2 avg | Phase delta | Sum ripple | Flying cap average | Flying cap ripple |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Xfly6S | 0.65595 V | 4.0366 A | 2.0181 A | 2.0185 A | 0.00041 A | 1.739 A | 1.803 / 1.804 V | 41.4 / 41.4 mV |
| C3L | 0.64800 V | 3.9877 A | 1.9938 A | 1.9940 A | 0.00016 A | 1.797 A | 1.800 / 1.800 V | 85.6 / 72.9 mV |
| Xfly8S | 0.65027 V | 4.0017 A | 2.0040 A | 1.9977 A | 0.00628 A | 1.754 A | 1.816 / 1.815 V | 67.5 / 95.6 mV |

Notes:

- All three topologies regulate near the 0.65 V, 4 A operating point in the simplified open-loop decks.
- The decks now start the flying capacitors uncharged, so startup-envelope plots show natural capacitor charging instead of Vin/2 precharge.
- Xfly6S has the best nominal phase-current balance and the lowest flying-cap ripple.
- C3L needs the longer startup run to see the flying-cap common-mode settle. After the 20 us run, both C3L flying caps settle very close to 1.8 V.
- Xfly8S reaches the target output, but the two flying capacitors settle above the expected 1.8 V midpoint and show larger unequal ripple than Xfly6S.

## Resistance Mismatch Comparison

The mismatch case sets phase 1 DCR to 20 mohm and phase 2 DCR to 25 mohm.

| Topology | Vout avg | Iout avg | IL1 avg | IL2 avg | Current share | Phase delta | Sum ripple | Flying cap average | Flying cap ripple |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Xfly6S | 0.65133 V | 4.0082 A | 2.0060 A | 2.0022 A | 50.05 / 49.95 % | 0.0037 A | 1.796 A | 1.816 / 1.791 V | 40.8 / 40.9 mV |
| C3L | 0.64382 V | 3.9620 A | 2.1448 A | 1.8172 A | 54.13 / 45.87 % | 0.3276 A | 1.800 A | 1.800 / 1.800 V | 85.6 / 72.9 mV |
| Xfly8S | 0.64585 V | 3.9745 A | 2.0494 A | 1.9251 A | 51.56 / 48.44 % | 0.1244 A | 2.185 A | 1.863 / 1.845 V | 67.1 / 95.1 mV |

Notes:

- Xfly6S is most robust to the DCR mismatch in phase-current sharing, with only about 3.7 mA DC imbalance.
- C3L keeps its flying-cap voltages balanced, but the inductor phase currents split strongly under DCR mismatch.
- Xfly8S is intermediate for current imbalance, but it has the largest summed inductor-current ripple in this mismatch run and its flying-cap voltages shift high.
- The no-mismatch Xfly8S deck uses equal phase DCR. The imbalance is only present in the `xfly8s_scaled_mismatch_long.cir` deck.

## Folder Contents

| Path | Contents |
|---|---|
| `netlists/` | Standalone, long-settling, and mismatch NGSpice decks plus topology graph JSONs. |
| `scripts/` | Plot and deck-generation scripts used for nominal, long-settling, and mismatch comparisons. |
| `gui/` | Local browser UI for choosing input/output voltage and current targets, Cfly/L values, DCR mismatch, coupling coefficient, switch Ron/Coss, running NGSpice, and viewing inferred duty, waveforms, and operating-point efficiency. |
| `plots/workflow/` | Workflow figure describing the comparison process from source topology evidence through nominal and mismatch outputs. |
| `plots/nominal/` | Nominal current, flying-cap, startup, and long-settling figures. |
| `plots/mismatch/` | Resistance-mismatch comparison figure. |
| `source_figures/` | User-provided schematic and timing screenshots used to define Xfly6S, Xfly8S, and C3L. |

## Most Useful Plots

- Workflow overview: `plots/workflow/topology_comparison_workflow.svg`
- Nominal 3x3 current/cap/startup plot: `plots/nominal/current_voltage_3x3_with_cfly_startup_zoomed_100ns_10us.png`
- Mismatch 3x3 current/cap/startup plot: `plots/mismatch/scaled_mismatch_current_voltage_3x3_100ns_10us.png`
- C3L long-term flying-cap settling: `plots/nominal/c3l_flying_cap_settling_20us.png`

## Reproducing

From the repository root:

```sh
python3 launch_xfly_compare.py
python3 library/ngspice/studies/xfly6s_xfly8s_c3l_scaled_comparison/scripts/plot_topology_comparison_workflow.py
python3 library/ngspice/studies/xfly6s_xfly8s_c3l_scaled_comparison/scripts/plot_current_voltage_2x3.py
python3 library/ngspice/studies/xfly6s_xfly8s_c3l_scaled_comparison/scripts/plot_scaled_mismatch_3x3.py
```

The scripts write regenerated waveform data under the repository-level `output/` folder.
