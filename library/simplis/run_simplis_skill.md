# Skill: Run SIMPLIS Schematics

Use this process to run a `.sxsch` schematic with SIMetrix/SIMPLIS from the command line while preserving the same behavior as the GUI run button.

## Prerequisites

- SIMetrix/SIMPLIS 9.4 is installed, typically at `C:\Program Files\SIMetrix940`.
- Python integration packages are installed for the Python version detected by SIMetrix:

```powershell
py -3.12 -m pip install --user "simetrix~=9.4.0" numpy
```

If those packages were installed while SIMetrix was already open, restart SIMetrix before running Python scripts. A stale embedded Python interpreter can fail with package initialization errors.

## Recommended Run Flow

Use SIMetrix embedded Python and `Schematic.run()`. This handles schematic netlisting, SIMPLIS preprocessing, POP trigger resolution, and the actual SIMPLIS run.

Create a temporary Python script like this, adjusting `schematic_path` as needed:

```python
from pathlib import Path
import traceback

import simetrix as sx

schematic_path = Path(r"c:\Users\minjiec\Documents\GitHub\OpenPELS\simplis\4-phase Synchronous Buck.sxsch")
status_path = schematic_path.parent / "simplis_run_status.txt"

try:
    schem = sx.openSchematic(str(schematic_path), [sx.SchematicOptions.VISIBLE])
    lines = [
        f"schematic_valid={schem.valid}",
        f"schematic_path={schem.path}",
        f"simulator_mode={schem.simulatorMode}",
    ]

    if not schem.valid:
        lines.append("status=schematic_open_failed")
    else:
        sim = schem.run()
        lines.append(f"run_status={sim.status}")
        lines.append(f"run_success={sim.status == sx.RunStatus.success}")
        if getattr(sim, "errorMessage", None):
            lines.append(f"error_message={sim.errorMessage}")
        if getattr(sim, "dataGroups", None):
            lines.append("data_groups=" + ",".join(group.name for group in sim.dataGroups))

    status_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
except Exception:
    status_path.write_text(traceback.format_exc(), encoding="utf-8")
```

Run that script inside SIMetrix with `SxCommand.exe`:

```powershell
$sx = "C:\Program Files\SIMetrix940\bin64\SxCommand.exe"
$script = "c:/path/to/run_simplis.py"
& $sx "Echo pyfile={PythonExecFile('$script')}"
```

Use single quotes around the Python file path inside `PythonExecFile(...)`; double-quote escaping through `SxCommand` is fragile.

## Expected Success Signal

For the 4-phase buck schematic, a successful run produced:

```text
schematic_valid=True
simulator_mode=Simulator.SIMPLIS
run_status=RunStatus.success
run_success=True
data_groups=simplis_ac1,simplis_tran1
```

SIMPLIS also writes run artifacts under `simplis\SIMPLIS_Data`, including the generated `.net`, `.deck`, and data group name files.

## Troubleshooting

- `ImportError: initialization failed`: install `simetrix~=9.4.0` and `numpy` for the Python version SIMetrix reports, then restart SIMetrix.
- `ImportError: generic_type: type "empty" is already registered!`: restart SIMetrix after installing or changing Python packages.
- `Cannot connect to SIMetrix process`: start SIMetrix first with `Start-Process "C:\Program Files\SIMetrix940\bin64\SIMetrix.exe"`, then retry `SxCommand.exe`.
- `simplis.exe /?` may hang because it starts the SIMPLIS engine directly; prefer the embedded Python `Schematic.run()` flow.
