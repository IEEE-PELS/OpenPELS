---
name: ltspice-windows
description: Run LTspice simulations on Windows, export simulated LTspice .raw results to CSV, and plot selected signals as PNG files. Use when the user asks to run LTspice, simulate .asc/.cir/.net files, export LTspice results, or create plots from LTspice output on Windows.
---

# LTspice Windows

## Quick Start

Use `scripts/run_ltspice_plot.py` for the standard workflow:

```powershell
python scripts/run_ltspice_plot.py path/to/circuit.cir --signals "V(out)" "I(R1)" --png results/plot.png --csv results/data.csv
```

If LTspice is not found automatically, set the executable explicitly:

```powershell
$env:LTSPICE_EXE = "C:/Program Files/ADI/LTspice/LTspice.exe"
python scripts/run_ltspice_plot.py path/to/circuit.cir --signals "V(out)" --png results/out.png
```

## Workflow

1. Confirm the circuit file exists and has a simulation directive such as `.tran`, `.ac`, `.dc`, or `.op`.
2. Prefer `.cir`, `.net`, or `.spice` files for unattended batch runs. `.asc` files are supported, but LTspice may open its GUI while producing the `.raw` file.
3. Add `.save` directives for only the traces that need plotting, especially for large circuits.
4. Run the helper script from this skill directory or pass the full path to `scripts/run_ltspice_plot.py`.
5. Verify that the run produced `.raw`, `.csv`, and `.png` outputs.

## Utility Script

`scripts/run_ltspice_plot.py`:

- Finds LTspice from `--ltspice`, `LTSPICE_EXE`, `PATH`, or common Windows install paths.
- Runs netlists with `-b -ascii` so the generated `.raw` file can be parsed.
- Runs schematics with `-ascii -Run` and waits for the `.raw` file.
- Converts ASCII LTspice `.raw` data to CSV.
- Plots selected signals to a PNG with matplotlib.

Install the plotting dependency when needed:

```powershell
python -m pip install matplotlib
```

## Common Commands

Run a netlist and plot selected signals:

```powershell
python scripts/run_ltspice_plot.py examples/filter.cir --signals "V(in)" "V(out)" --png results/filter.png
```

Plot an existing ASCII `.raw` file without rerunning LTspice:

```powershell
python scripts/run_ltspice_plot.py results/filter.raw --signals "V(out)" --png results/filter.png
```

Choose the x-axis manually:

```powershell
python scripts/run_ltspice_plot.py examples/ac.cir --x frequency --signals "V(out)" --png results/ac.png
```

## Troubleshooting

- If parsing fails with a binary `.raw` message, rerun with this helper so LTspice uses `-ascii`, or configure LTspice to save ASCII raw files.
- If LTspice cannot be found, pass `--ltspice "C:/path/to/LTspice.exe"` or set `LTSPICE_EXE`.
- If a signal name is missing, inspect the generated CSV header or rerun LTspice with a `.save` directive for that signal.
- Quote signal names in PowerShell because names like `V(out)` contain parentheses.
