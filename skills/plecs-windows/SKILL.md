---
name: plecs-windows
description: Run PLECS Standalone .plecs models on Windows through XML-RPC, export returned simulation Time/Values to CSV, and plot PNG results. Use when the user asks to run PLECS, simulate .plecs files, batch PLECS circuits, export PLECS results, or plot PLECS outputs on Windows.
---

# PLECS Windows

## Quick Start

Use `scripts/run_plecs_plot.py` for the standard XML-RPC workflow:

```powershell
python scripts/run_plecs_plot.py path/to/model.plecs --start 0.001 --stop 0.002 --points 501
```

Run all `.plecs` models under a folder:

```powershell
python scripts/run_plecs_plot.py library/plecs --timeout 30 --summary library/plecs/results-plecs-xmlrpc/summary.csv
```

## Requirements

- PLECS Standalone must be running.
- XML-RPC must be enabled and reachable at `http://localhost:1080/RPC2`.
- Install plotting support when needed:

```powershell
python -m pip install matplotlib
```

## Workflow

1. Probe XML-RPC before running models:

```powershell
python -c "import xmlrpc.client; s=xmlrpc.client.ServerProxy('http://localhost:1080/RPC2'); print(s.system.listMethods()[:10])"
```

2. Load the `.plecs` model with an absolute file path.
3. Simulate using `plecs.simulate(modelName, {"SolverOpts": {"OutputTimes": [...]}})`.
4. If the result contains non-empty `Time` and `Values`, write CSV and PNG outputs to the model-local `results/` folder.
5. If `Time` or `Values` is empty, mark the model as `NO_DATA`. This usually means the model does not have top-level output ports configured for XML-RPC simulation output.
6. Close each model after simulation with `plecs.close(modelName)`.

## Utility Script

`scripts/run_plecs_plot.py`:

- Runs one `.plecs` file or every `.plecs` file under a directory.
- Connects to PLECS XML-RPC at `--url` (default `http://localhost:1080/RPC2`).
- Overrides output sample times with `--start`, `--stop`, and `--points`.
- Supports model variables through repeated `--var name=value`.
- Writes model-local `results/<model>_xmlrpc.csv` and `results/<model>_xmlrpc.png`.
- Writes a summary CSV for batch runs.

## Known Limitation

PLECS XML-RPC only returns plottable `Time`/`Values` when the simulated model has top-level output ports. Many example models only send signals to Scope blocks, so they simulate but return no data through `plecs.simulate`; record those as `NO_DATA`.

Some PLECS scripting docs mention `plecs.scope(..., "ExportCSV", ...)`, but this command may not be available through every XML-RPC server version. Prefer plotting returned `Time`/`Values` unless scope export is verified locally.

## Example

This repo has a known plottable PLECS example:

```powershell
python scripts/run_plecs_plot.py library/plecs/buck_converter_with_parameter_sweep/buck_converter_with_parameter_sweep.plecs --start 0.001 --stop 0.002 --points 501 --var varL=100e-6
```

Expected outputs:

- `library/plecs/buck_converter_with_parameter_sweep/results/buck_converter_with_parameter_sweep_xmlrpc.csv`
- `library/plecs/buck_converter_with_parameter_sweep/results/buck_converter_with_parameter_sweep_xmlrpc.png`

## Troubleshooting

- `Connection refused`: start PLECS Standalone and enable XML-RPC on port `1080`.
- `simulate returned no Time/Values`: add top-level output ports to the model or use a model-specific script that exports scope traces.
- `method execution error`: verify the model loaded successfully and use the model basename as the XML-RPC model name.
- Long-running simulations block the XML-RPC server; run with shorter output windows first.
