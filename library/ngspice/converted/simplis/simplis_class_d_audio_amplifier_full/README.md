# simplis_class_d_audio_amplifier_full

Source SIMPLIS schematic: `../../../../simplis/Class-D Audio Amplifier - full.sxsch`

## Function

PWM class-D audio output stage.

## ngspice Approximation

- Models the audio input as a sine compared against a high-frequency carrier.
- Uses a native switch half-bridge and LC speaker filter.
- Exports audio command, switch node, filtered output voltage, and filter current.

## Run

```powershell
ngspice -b simplis_class_d_audio_amplifier_full.cir
```

The deck writes `results/simplis_class_d_audio_amplifier_full.csv` with the key transient waveforms.
