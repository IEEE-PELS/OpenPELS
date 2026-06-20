# simplis_buck_converter

Source SIMPLIS schematic: `../../../../simplis/SIMPLIS Buck Converter.sxsch`

## Function

basic fixed-duty buck converter.

## ngspice Approximation

- Uses 1 interleaved native switch half-bridges feeding a shared output capacitor and load.
- The SIMPLIS controller hierarchy is reduced to fixed-duty PWM so the power-stage waveforms are reproducible in batch ngspice.
- Exports output voltage, representative switch nodes, and phase inductor currents.

## Run

```powershell
ngspice -b simplis_buck_converter.cir
```

The deck writes `results/simplis_buck_converter.csv` with the key transient waveforms.
