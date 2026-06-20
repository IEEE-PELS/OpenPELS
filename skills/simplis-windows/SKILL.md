---
name: simplis-windows
description: Run SIMetrix/SIMPLIS .sxsch schematics on Windows through SIMetrix embedded Python, batch top-level schematics, capture run status and data groups, and write CSV summaries. Use when the user asks to run SIMPLIS, SIMetrix/SIMPLIS, .sxsch models, or batch SIMPLIS schematics on Windows.
---

# SIMPLIS Windows

## Quick Start

Use `scripts/run_simplis_models.py` for the standard workflow:

```powershell
python scripts/run_simplis_models.py path/to/simplis --summary path/to/simplis/results/simplis_run_summary.csv
```

Run one schematic:

```powershell
python scripts/run_simplis_models.py "path/to/model.sxsch"
```

## Requirements

- SIMetrix/SIMPLIS must be installed, typically under `C:/Program Files/SIMetrix940`.
- The SIMetrix embedded Python environment must be able to import `simetrix`.
- Install Python integration packages for the Python version detected by SIMetrix when needed:

```powershell
py -3.12 -m pip install --user "simetrix~=9.4.0" numpy
```

If packages were installed while SIMetrix was already open, restart SIMetrix before running scripts.

## Workflow

1. Prefer running `.sxsch` schematics through SIMetrix embedded Python and `Schematic.run()`. This preserves schematic netlisting, SIMPLIS preprocessing, POP trigger resolution, and GUI-equivalent run behavior.
2. Use `SxCommand.exe` to invoke embedded Python. If `SxCommand.exe` cannot connect, start `SIMetrix.exe` and retry.
3. Run top-level `.sxsch` files from the model directory unless recursive traversal is explicitly needed.
4. Write batch summaries under a model-local `results/` directory.
5. Treat `RunStatus.success` as pass. Record other run statuses as failures with the exact SIMetrix status.
6. Expect SIMPLIS run artifacts under `SIMPLIS_Data`, including generated `.net`, `.deck`, and data group files.

## Utility Script

`scripts/run_simplis_models.py`:

- Finds `SxCommand.exe` from `--sxcommand`, `SXCOMMAND_EXE`, or common SIMetrix install paths.
- Starts `SIMetrix.exe` automatically if `SxCommand.exe` reports `Cannot connect to SIMetrix process`.
- Writes a temporary embedded Python script and runs it with `PythonExecFile(...)`.
- Opens each schematic with `sx.openSchematic(..., [sx.SchematicOptions.VISIBLE])`.
- Runs each schematic with `schem.run()`.
- Writes `status`, `schematic`, `elapsed_s`, `simulator_mode`, `run_status`, `run_success`, `data_groups`, and `error` to a summary CSV.
- Writes live progress details beside the summary CSV.

## Examples

Run every top-level schematic in this repo's `library/simplis` folder:

```powershell
python skills/simplis-windows/scripts/run_simplis_models.py library/simplis --summary library/simplis/results/simplis_run_summary.csv
```

Run recursively under a folder:

```powershell
python skills/simplis-windows/scripts/run_simplis_models.py library/simplis --recursive
```

Use explicit SIMetrix paths:

```powershell
python skills/simplis-windows/scripts/run_simplis_models.py library/simplis --sxcommand "C:/Program Files/SIMetrix940/bin64/SxCommand.exe" --simetrix "C:/Program Files/SIMetrix940/bin64/SIMetrix.exe"
```

## Expected Success Signal

For a successful 4-phase buck run, the summary should include:

```text
status=PASS
simulator_mode=Simulator.SIMPLIS
run_status=RunStatus.success
run_success=True
data_groups=simplis_ac1;simplis_tran1
```

## Troubleshooting

- `Cannot connect to SIMetrix process`: start SIMetrix, then retry `SxCommand.exe`.
- `ImportError: initialization failed`: install `simetrix~=9.4.0` and `numpy` for the Python version SIMetrix reports, then restart SIMetrix.
- `ImportError: generic_type: type "empty" is already registered!`: restart SIMetrix after installing or changing Python packages.
- `RunStatus.simplis_unsupported_system_designer`: the embedded Python `Schematic.run()` path does not support that SystemDesigner schematic; record it as a run failure unless a model-specific GUI workflow is required.
- `simplis.exe /?` may hang because it starts the SIMPLIS engine directly; prefer the embedded Python `Schematic.run()` flow.
