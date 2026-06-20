---
name: ngspice-windows
description: Run ngspice simulations on Windows, capture logs and CSV outputs, batch-test .cir decks with timeouts, and plot CSV results as PNG files. Use when the user asks to run ngspice, simulate .cir decks, batch ngspice examples, inspect logs, export results, or plot ngspice output on Windows.
---

# ngspice Windows

## Quick Start

Use `scripts/run_ngspice_plot.py` for the standard workflow:

```powershell
python scripts/run_ngspice_plot.py path/to/deck.cir --timeout 5 --png results/plot.png
```

Batch a folder of decks and write a summary:

```powershell
python scripts/run_ngspice_plot.py path/to/ngspice/examples --timeout 5 --summary results/summary.csv
```

If ngspice is not found automatically, set it explicitly:

```powershell
$env:NGSPICE_EXE = "C:/Users/name/AppData/Local/Programs/ngspice-46/Spice64/bin/ngspice.exe"
python scripts/run_ngspice_plot.py path/to/deck.cir --signals "v(out)" "i(L1)"
```

## Workflow

1. Confirm the input deck has a `.control` block or batch-safe commands such as `run`, `wrdata`, and `quit`.
2. Run each deck from its own directory, because repo decks commonly write relative paths like `results/model.csv`.
3. Create the deck-local `results/` directory before running.
4. Capture the ngspice console log with `-o results/<deck>.log`.
5. Treat a run as successful only when ngspice exits with code `0`, the log has no obvious error text, and a fresh CSV was written.
6. For batch work, use a short timeout first. Rerun timed-out decks individually with a longer timeout only when needed.

## Utility Script

`scripts/run_ngspice_plot.py`:

- Finds ngspice from `--ngspice`, `NGSPICE_EXE`, `PATH`, or common Windows install paths.
- Runs one `.cir` deck or all `.cir` decks under a directory.
- Enforces `--timeout` per deck and marks slow runs as `TIMEOUT`.
- Writes a CSV summary for batch runs.
- Plots the newest generated CSV from a single deck, or all passing decks with `--plot-all`.
- Handles whitespace-delimited ngspice `wrdata` CSV files.

Install plotting support when needed:

```powershell
python -m pip install matplotlib
```

## Examples

Run one deck, capture a log, and plot common signals:

```powershell
python scripts/run_ngspice_plot.py library/ngspice/converted/plecs/plecs_synchronous_buck_converter/plecs_synchronous_buck_converter.cir --signals "v(out)" "i(L1)"
```

Run every deck under `library/ngspice` with a five-second cap:

```powershell
python scripts/run_ngspice_plot.py library/ngspice --timeout 5 --summary library/ngspice/results-ngspice-all-5s/summary.csv
```

Plot an existing CSV without rerunning ngspice:

```powershell
python scripts/run_ngspice_plot.py library/ngspice/example/results/example.csv --signals "v(out)" "i(L1)" --png library/ngspice/example/results/example.png
```

## Troubleshooting

- If `ngspice` is not on `PATH`, pass `--ngspice` or set `NGSPICE_EXE`.
- If no CSV appears, inspect the deck's `.control` block and `wrdata` path.
- If includes fail, run from the deck directory and verify relative `.include` and `.lib` paths.
- If a deck times out, rerun that deck alone with a higher `--timeout`.
- If a plot looks wrong, inspect the CSV header. Some ngspice `wrdata` outputs duplicate the `time` column; skip duplicate time columns when choosing plotted signals.
