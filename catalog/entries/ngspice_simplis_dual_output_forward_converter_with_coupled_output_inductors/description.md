# simplis_dual_output_forward_converter_with_coupled_output_inductors

Source SIMPLIS schematic: `../../../../simplis/Dual-Output Forward Converter with Coupled Output Inductors.sxsch`

## Function

Forward converter producing two regulated output rails.

## ngspice Approximation

- Primary transformer action is represented by gated secondary voltage sources rather than a direct SIMPLIS netlist translation.
- Native diodes and coupled output inductors preserve the key dual-output energy-transfer behavior.
- Exports both output rails and both inductor currents.

## Run

```powershell
ngspice -b simplis_dual_output_forward_converter_with_coupled_output_inductors.cir
```

The deck writes `results/simplis_dual_output_forward_converter_with_coupled_output_inductors.csv` with the key transient waveforms.
