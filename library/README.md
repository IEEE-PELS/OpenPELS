# OpenPELS Library

This directory is the source library for reusable simulator models and supporting assets.

## Layout

```text
library/
  ltspice/   LTspice examples, symbols, plots, and helper batch files
  ngspice/   Native and translated ngspice decks
  plecs/     PLECS example models and companion documentation
  simplis/   SIMPLIS schematics, components, and exported data decks
```

## Source Policy

Keep reusable source files, model-local documentation, schematic previews, and scripts that regenerate decks or plots. Do not keep simulator output folders, raw waveforms, logs, cache files, or temporary exports here. Regenerated outputs should go under ignored `results/` or repository-level `output/` locations.

The generated catalog in `catalog/entries/` is rebuilt from this library with:

```sh
python catalog/tools/build_entries.py
```
