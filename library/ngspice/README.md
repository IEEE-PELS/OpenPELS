# ngspice Library

The ngspice library is grouped by source origin and purpose.

```text
ngspice/
  converted/
    ltspice/   ngspice decks translated from LTspice examples
    plecs/     ngspice decks translated from PLECS examples
    simplis/   ngspice decks translated from SIMPLIS examples
  openmagnetics/  OpenMagnetics wizard decks and companion documents
  studies/        custom comparisons, patent-derived decks, sweeps, and research scripts
```

Leaf model folders keep their original names so catalog entry IDs remain stable and searchable. Auxiliary `decks/`, `netlists/`, `plots/`, `results/`, and `scripts/` subfolders inside studies are supporting material, not separate catalog source roots.
