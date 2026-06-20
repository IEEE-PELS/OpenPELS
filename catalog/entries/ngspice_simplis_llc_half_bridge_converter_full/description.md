# simplis_llc_half_bridge_converter_full

Source SIMPLIS schematic: `../../../../simplis/LLC Half Bridge Converter - full.sxsch`

## Function

LLC half-bridge resonant converter.

## ngspice Approximation

- Uses a behavioral half-bridge source to excite an Lr-Cr-Lm tank and coupled secondary.
- Rectifier and output filter are native ngspice components.
- Exports tank drive, tank node, output voltage, and resonant inductor current.

## Run

```powershell
ngspice -b simplis_llc_half_bridge_converter_full.cir
```

The deck writes `results/simplis_llc_half_bridge_converter_full.csv` with the key transient waveforms.
