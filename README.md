# OpenPELS

OpenPELS is organized around simulation assets, a generated catalog, and local automation helpers.

## Layout

```text
library/
  ltspice/   LTspice examples, symbols, and support files
  ngspice/   ngspice decks grouped by origin: converted, openmagnetics, studies
  plecs/     PLECS models and companion assets
  simplis/   SIMPLIS schematics, components, and generated decks

catalog/
  app/          local OpenPELS catalog manager
  entries/      generated model catalog entries
  schema/       catalog manifest schema
  tools/        catalog rebuild and export utilities
  annotations/  schematic-recognition review data
  models/       local schematic-analysis model files

skills/
  *-windows/  simulator automation helpers for Windows workflows
```

## Common Commands

Rebuild the generated catalog entries:

```sh
python catalog/tools/build_entries.py
```

Run the local catalog manager:

```sh
python catalog/app/server.py --host 127.0.0.1 --port 8765
```

Generated simulator outputs such as logs, raw files, and `results/` folders are intentionally ignored. The `library/` tree should stay focused on reusable simulator source files, documentation, and schematic previews.
