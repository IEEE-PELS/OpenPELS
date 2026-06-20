# simplis_zvs_full_bridge_w_synchronous_rectified_output

Source SIMPLIS schematic: `../../../../simplis/ZVS Full Bridge w Synchronous Rectified Output.sxsch`

## Function

ZVS-style full-bridge isolated converter.

## ngspice Approximation

- Approximates the full bridge as a bipolar square-wave source feeding a resonant transition network and coupled secondary.
- Uses diode rectification rather than a detailed synchronous-rectifier controller.
- Exports bridge voltage, resonant tank node, output voltage, and resonant current.

## Run

```powershell
ngspice -b simplis_zvs_full_bridge_w_synchronous_rectified_output.cir
```

The deck writes `results/simplis_zvs_full_bridge_w_synchronous_rectified_output.csv` with the key transient waveforms.
