# Skill: Run LTspice Schematics

Use this process to run LTspice `.asc` schematics or `.net` netlists from PowerShell.

## Prerequisites

- LTspice is installed. On this machine it was found at:

```powershell
C:\Users\minjiec\AppData\Local\Programs\ADI\LTspice\LTspice.exe
```

- Run commands from the schematic directory when possible. LTspice examples often use relative model, symbol, library, or plot paths.

## Batch Run

For a schematic:

```powershell
$ltspice = "C:\Users\minjiec\AppData\Local\Programs\ADI\LTspice\LTspice.exe"
$asc = "c:\Users\minjiec\Documents\GitHub\OpenPELS\ltspice\example\02_DC_DC_Converters\01_BuckFamily\BUCK_VM\BUCK_VM.asc"

Push-Location (Split-Path -Parent $asc)
& $ltspice -b $asc
Pop-Location
```

For a netlist:

```powershell
$ltspice = "C:\Users\minjiec\AppData\Local\Programs\ADI\LTspice\LTspice.exe"
$net = "c:\Users\minjiec\Documents\GitHub\OpenPELS\ltspice\example\02_DC_DC_Converters\01_BuckFamily\BUCK_VM\BUCK_VM.net"

Push-Location (Split-Path -Parent $net)
& $ltspice -b $net
Pop-Location
```

The batch run writes generated files next to the schematic/netlist, typically `.raw`, `.log`, and sometimes updated `.net` output.

## Netlist Export

To generate or refresh a netlist from a schematic:

```powershell
$ltspice = "C:\Users\minjiec\AppData\Local\Programs\ADI\LTspice\LTspice.exe"
$asc = "c:\path\to\circuit.asc"

Push-Location (Split-Path -Parent $asc)
& $ltspice -netlist $asc
Pop-Location
```

## Verify Success

- Check that LTspice exits without a PowerShell error.
- Read the generated `.log` file for convergence or missing-library errors.
- Confirm `.raw` exists when waveform data is expected.
- If the schematic generated a `.net`, confirm it is in the same folder as the `.asc`.

## Troubleshooting

- If LTspice cannot find symbols or libraries, run from the schematic directory and verify any `.include`, `.lib`, or custom symbol paths.
- If a run hangs, stop the LTspice process, inspect the `.log`, and retry with a shorter transient stop time if needed.
- If `LTspice.exe` is not at the path above, search common install locations:

```powershell
Get-ChildItem "C:\Program Files","C:\Program Files (x86)","$env:LOCALAPPDATA\Programs" -Recurse -Filter LTspice.exe -ErrorAction SilentlyContinue
```

- Older LTspice installations may use `XVIIx64.exe` or `scad3.exe`; the same `-b` batch flag is the usual starting point.
