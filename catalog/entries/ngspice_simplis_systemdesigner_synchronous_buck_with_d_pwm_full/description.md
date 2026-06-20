# simplis_systemdesigner_synchronous_buck_with_d_pwm_full

Source SIMPLIS schematic: `../../../../simplis/SystemDesigner Synchronous Buck with DPWM - full.sxsch`

## Function

SystemDesigner DPWM buck behavior approximated with a quantized PWM power stage.

## ngspice Approximation

- Uses 1 interleaved native switch half-bridges feeding a shared output capacitor and load.
- The SIMPLIS controller hierarchy is reduced to fixed-duty PWM so the power-stage waveforms are reproducible in batch ngspice.
- Exports output voltage, representative switch nodes, and phase inductor currents.

## Run

```powershell
ngspice -b simplis_systemdesigner_synchronous_buck_with_d_pwm_full.cir
```

The deck writes `results/simplis_systemdesigner_synchronous_buck_with_d_pwm_full.csv` with the key transient waveforms.
