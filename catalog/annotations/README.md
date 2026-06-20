# OpenPELS Schematic Annotations

Manual recognizer corrections are stored here as durable training labels.

- `draft/`: written by the Database Manager when labels are saved.
- `approved/`: reviewed annotations that can be exported into training crops.

The generated `catalog/entries/*/analysis/` files are useful UI state, but this
folder is the training source of truth because entries can be rebuilt.
