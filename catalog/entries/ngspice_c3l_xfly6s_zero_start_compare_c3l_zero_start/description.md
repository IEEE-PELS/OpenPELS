# C3L vs Xfly6S Zero-Start Comparison

This folder compares the same transistor-level NMOS operating point as the nominal comparison, but with cold-start initial conditions:

- Flying capacitors start at `0 V`.
- `L1` and `L2` start at `0 A`.
- `Cout` starts at `0 V`.

The derived decks are generated from the validated standalone decks so topology, timing, passives, coupling, and device models remain matched.

## Commands

```sh
python3 library/ngspice/studies/c3l_xfly6s_zero_start_compare/make_zero_start_decks.py
ngspice -b library/ngspice/studies/c3l_xfly6s_zero_start_compare/xfly6s_zero_start.cir
ngspice -b library/ngspice/studies/c3l_xfly6s_zero_start_compare/c3l_zero_start.cir
python3 library/ngspice/studies/c3l_xfly6s_zero_start_compare/compare_zero_start.py
```

## Matched Conditions

- `VIN = 12 V`
- `DUTY = 0.30`
- `RLOAD = 0.18 ohm`
- `LOUT = 1 uH` per phase
- `KCOUP = 0.70`
- `LDCR = 20 mOhm` per phase
- `CFLY = 100 uF`, `ESRFLY = 0.5 mOhm`
- `COUT = 1000 uF`, `ESROUT = 0.5 mOhm`
- Xfly6S switches at `500 kHz`
- C3L switches at `250 kHz`, with `A`, `B`, `C`, and `D` shifted by 90 degrees

## Latest 5 ms Zero-Start Result

Measured final window: `4.8 ms` to `5.0 ms`.

| Metric | Xfly6S | C3L |
| --- | ---: | ---: |
| `Vout_final_avg` | `1.67901 V` | `1.67136 V` |
| `Vout_final_pp` | `2.790 mV` | `10.778 mV` |
| `Vout_peak` | `1.94846 V` | `1.90334 V` |
| `Vout_90pct_time` | `24.12 us` | `24.59 us` |
| Sum inductor-current peak | `84.00 A` | `93.18 A` |
| Final sum inductor-current ripple | `4.860 A` | `16.374 A` |
| Final phase-current imbalance | `1.138 mA` | `1.133 mA` |
| Flying-cap final average | `6.008 V`, `6.008 V` | `4.355 V`, `2.085 V` |
| Flying-cap peak during startup | `6.115 V`, `6.145 V` | `11.088 V`, `11.855 V` |

Xfly6S rapidly charges both flying capacitors to the nominal `Vin/2` balance point. C3L reaches the expected output average, but the zero-cap start excites a slow flying-cap balancing transient; at `5 ms`, the flying-cap voltages are still far from the nominal `6 V` state and the output-current ripple remains much larger than in the precharged run.

The comparison JSON and plots are written to `output/c3l_xfly6s_zero_start_compare/`.
