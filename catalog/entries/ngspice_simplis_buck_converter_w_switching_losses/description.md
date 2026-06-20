# simplis_buck_converter_w_switching_losses

Source SIMPLIS schematic: `../../../../simplis/SIMPLIS Buck Converter w Switching Losses.sxsch`

## Function

buck converter with finite switch resistance, body diodes, and switch-node snubber for switching-loss-oriented waveforms.

## ngspice Approximation

- Uses 1 interleaved native switch half-bridges feeding a shared output capacitor and load.
- The SIMPLIS controller hierarchy is reduced to fixed-duty PWM so the power-stage waveforms are reproducible in batch ngspice.
- Exports output voltage, representative switch nodes, and phase inductor currents.

## Run

```powershell
ngspice -b simplis_buck_converter_w_switching_losses.cir
```

The deck writes `results/simplis_buck_converter_w_switching_losses.csv` with the key transient waveforms.
