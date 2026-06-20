# simplis_buck_converter_w_soft_saturation_full

Source SIMPLIS schematic: `../../../../simplis/SIMPLIS Buck Converter w Soft Saturation - full.sxsch`

## Function

buck converter using a reduced effective inductance to mimic soft saturation under load.

## ngspice Approximation

- Uses 1 interleaved native switch half-bridges feeding a shared output capacitor and load.
- The SIMPLIS controller hierarchy is reduced to fixed-duty PWM so the power-stage waveforms are reproducible in batch ngspice.
- Exports output voltage, representative switch nodes, and phase inductor currents.

## Run

```powershell
ngspice -b simplis_buck_converter_w_soft_saturation_full.cir
```

The deck writes `results/simplis_buck_converter_w_soft_saturation_full.csv` with the key transient waveforms.
