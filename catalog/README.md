# OpenPELS Catalog

This directory stores the OpenPELS simulation catalog and local manager app.

The primary catalog unit is one concrete simulation model, not one converter or topology type. Each entry represents a single runnable model from one simulator/source such as LTspice, ngspice, PLECS, or SIMPLIS.

The current generated index contains 299 model entries:

- 43 LTspice entries
- 151 ngspice entries
- 92 PLECS entries
- 13 SIMPLIS entries

## Layout

```text
catalog/
  index.json
  schema/
    manifest.schema.json
  entries/
    <entry_id>/
      manifest.yaml
      description.md
      schematic.png
      source/
      results/
      run/
```

## Entry Contract

Each entry should contain:

- `manifest.yaml`: metadata for indexing and validation.
- `description.md`: circuit description and source attribution.
- `schematic.png`: schematic drawing for quick inspection.
- `source/`: self-contained simulation files needed to run the model.
- `results/`: example simulation outputs, plots, and summary notes.
- `run/`: scripts or notes for reproducing the simulation.

## Entry IDs

Use stable IDs of the form:

```text
<simulator>_<normalized_model_name>
```

Examples:

```text
ltspice_buck_vm
ngspice_ltspice_buck_vm
plecs_boost_converter
simplis_4_phase_synchronous_buck
```

## Status Values

- `verified`: run script completes and expected outputs exist.
- `needs_verification`: entry has source files but has not been run end to end.
- `missing_dependency`: source exists but required simulator/library/model files are missing.
- `manual_export_required`: required assets must be exported with a GUI or other manual step.
- `failed`: attempted verification failed; see entry notes.

## Index

`index.json` is generated from the entry manifests. It is the machine-readable search layer for applications, websites, or downstream tooling.

## Build Policy

Run `python catalog/tools/build_entries.py` from the repository root to rebuild the copied catalog entries. The builder removes only entries previously marked as generated and leaves the original `library/ltspice`, `library/ngspice`, `library/plecs`, and `library/simplis` source folders untouched.

The generated entries copy only model files needed from the four source folders:

- LTspice: top-level example files plus referenced custom PowerSim `.asy` and `.asc` files colocated in `source/`.
- ngspice: one copied model folder per catalog `.cir`, excluding auxiliary study `decks/`, `netlists/`, `plots/`, `results/`, and `scripts/` folders. When the deck mirrors an LTspice, PLECS, or SIMPLIS model, `schematic.png` is copied from that referenced source model.
- PLECS: one copied model folder per `.plecs`, including companion data folders and explanation PDFs.
- SIMPLIS: top-level `.sxsch`, referenced child `.sxcmp` files, matching `SIMPLIS_Data` decks/netlists, generated descriptions, and GUI-exported schematic PNGs when present.

Simulator-provided standard libraries remain simulator installation dependencies.

To refresh LTspice schematic PNGs through the LTspice GUI export path, run:

```powershell
python catalog/tools/export_ltspice_schematics.py
```

The exporter opens each `library/ltspice/example/**/*.asc` schematic in LTspice, runs **Tools > Copy bitmap to Clipboard**, saves the clipboard bitmap as the matching `.png`, and replaces the source image only after all exports are staged successfully.

To refresh SIMPLIS schematic PNGs from the SIMetrix/SIMPLIS GUI export path, run:

```powershell
python catalog/tools/export_simplis_schematics.py --width 2400 --height 1600
python catalog/tools/build_entries.py
```

The exporter writes one `.png` beside each top-level `library/simplis/*.sxsch` file. The catalog builder then copies those images into the corresponding `catalog/entries/simplis_*/schematic.png`.

## Catalog Manager App

Run the local manager from the repository root:

```powershell
python catalog/app/server.py --host 127.0.0.1 --port 8765
```

Then open:

```text
http://127.0.0.1:8765/
```

## Schematic Analysis API

The catalog app includes an OpenPELS-local copy of the schematic recognizer code under `catalog/app/schematic_analysis.py` and its model files under `catalog/models/schematic_analysis/`. It does not need the sibling VibeCircuit checkout at runtime. The recognizer is exposed through the OpenPELS API:

- `GET /api/schematic-analysis/health` checks model files and Python ML dependencies.
- `GET /api/schematic-analysis/classes` returns the component label set.
- `POST /api/entries/{entry_id}/schematic-analysis` analyzes that entry's `schematic.png`, returns detected labels/connectivity/netlist, and saves `analysis/schematic_analysis.json` plus `analysis/schematic_detected.sp`.
  By default, known library entries are source-guided: the app derives a component inventory from the entry's LTspice/ngspice/SIMPLIS netlist or PLECS schematic and uses it as a count prior when assigning CV labels. Send `{"reference_guided": false}` to inspect raw CV output.
- `GET /api/entries/{entry_id}/schematic-analysis` returns the saved analysis for an entry.
- `POST /api/entries/{entry_id}/schematic-analysis/save` saves human-corrected labels and the current detected netlist for an entry.
- `POST /api/schematic-analysis/regenerate-netlist` rebuilds the netlist from edited component labels and an incidence matrix.
- `POST /api/schematic-analysis/rebuild-connectivity` recomputes connectivity from edited component boxes and a schematic image.
- `POST /api/schematic-analysis/bbox-orig-to-skel` maps a user-edited original-image bounding box back into analyzer coordinates.

In the catalog manager UI, open an entry and use the **Analysis** tab to recognize the schematic, select detected boxes, edit component labels, draw new boxes, remove selected boxes, rebuild wiring, regenerate the detected netlist, and save corrected labels back into the entry.

Install the analyzer runtime dependencies before using the recognition endpoints:

```powershell
pip install -r catalog/requirements-schematic-analysis.txt
```

To compare saved detected netlists against source-derived references for the
library examples that already have `analysis/schematic_detected.sp`, run:

```powershell
python catalog/tools/benchmark_schematic_netlists.py
python catalog/tools/benchmark_schematic_netlists.py --entry plecs_boost_converter --run-analyzer
```

The app can browse entries, filter by simulator/status, preview schematics and text files, inspect source/result folders, and edit safe manifest metadata fields: title, status, topology tags, application tags, keywords, and notes.
