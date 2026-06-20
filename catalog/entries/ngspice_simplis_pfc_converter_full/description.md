# simplis_pfc_converter_full

Source SIMPLIS schematic: `../../../../simplis/PFC Converter - full.sxsch`

## Function

Single-phase boost power-factor-correction front end.

## ngspice Approximation

- Rectifies the line with a behavioral absolute-value source and boosts to a high-voltage DC bus.
- Uses carrier PWM with a simple proportional voltage correction to keep the bus near the SIMPLIS-style target.
- Exports line, rectified input, gate, output bus, and boost-inductor current.

## Run

```powershell
ngspice -b simplis_pfc_converter_full.cir
```

The deck writes `results/simplis_pfc_converter_full.csv` with the key transient waveforms.
