# US12334806B2 Figure 14 3/D Converter

This folder reconstructs the hybrid dual-phase step-down converter shown in Figure 14 of US Patent US12334806B2 and simulates it at:

- Vin = 12 V
- Vout = 1 V
- Iout = 10 A
- fsw = 500 kHz

The graph in `fig14_graph.json` follows the Figure 14 drawing and the patent text describing the two phase legs:

- A leg: Q4A, Q3A, Q2A, Q1A in series from `vin` to ground.
- B leg: Q4B, Q3B, Q2B, Q1B in series from `vin` to ground.
- C2A from `a_q4_q3` to `swa`.
- C1A from `a_q3_q2` to `swb`.
- C2B from `b_q4_q3` to `swb`.
- C1B from `b_q3_q2` to `swa`.
- LA from `swa` to `vout`; LB from `swb` to `vout`.

The six-state timing follows Figures 17 and 18:

| State | Switches on |
| --- | --- |
| T1A | Q1A, Q3A |
| T1 | Q1A, Q2B, Q3A, Q4B |
| T1B | Q1A, Q1B |
| T3A | Q1B, Q3B |
| T3 | Q1B, Q2A, Q3B, Q4A |
| T3B | Q1A, Q1B |

For the ideal target ratio, `D_window = 3*Vout/Vin = 0.25`. Figure 18 shows each `D*Ts` interval as an equalization slice plus a main power slice. The patent text gives the equalization-to-power ratio as 1:5, so the deck uses `T1A = T3A = D_window*Ts/6` and `T1 = T3 = 5*D_window*Ts/6`.

The simulated deck includes a small feed-forward duty compensation (`DCOMP`) for the explicitly modeled Ron, inductor DCR, and capacitor ESR. With the current parasitic assumptions, `D_window = 0.25165` regulates the loaded output to approximately 1 V.
