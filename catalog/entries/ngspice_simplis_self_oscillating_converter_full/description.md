# simplis_self_oscillating_converter_full

Source SIMPLIS schematic: `../../../../simplis/Self Oscillating Converter - full.sxsch`

## Function

Self-oscillating hysteretic buck converter.

## ngspice Approximation

- The oscillator is represented by output-voltage hysteresis instead of a fixed external clock.
- The native switch buck stage makes pulse bursts visible in transient output.
- Exports gate, switch node, output, and inductor current.

## Run

```powershell
ngspice -b simplis_self_oscillating_converter_full.cir
```

The deck writes `results/simplis_self_oscillating_converter_full.csv` with the key transient waveforms.
