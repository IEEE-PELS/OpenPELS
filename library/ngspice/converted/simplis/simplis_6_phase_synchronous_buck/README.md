# simplis_6_phase_synchronous_buck

Source SIMPLIS schematic: `../../../../simplis/6-phase Synchronous Buck.sxsch`

## Function

six-phase interleaved synchronous buck regulator.

## ngspice Approximation

- Uses 6 interleaved native switch half-bridges feeding a shared output capacitor and load.
- The SIMPLIS controller hierarchy is reduced to fixed-duty PWM so the power-stage waveforms are reproducible in batch ngspice.
- Exports output voltage, representative switch nodes, and phase inductor currents.

## Run

```powershell
ngspice -b simplis_6_phase_synchronous_buck.cir
```

The deck writes `results/simplis_6_phase_synchronous_buck.csv` with the key transient waveforms.
