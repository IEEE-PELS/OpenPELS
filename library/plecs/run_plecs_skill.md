# Skill: Run PLECS Models

Use this process to run `.plecs` models through PLECS Standalone XML-RPC from Python. The repo has the `pyplecs` package installed in `.venv`, and its preferred interface is `PlecsServer`.

## Prerequisites

- PLECS Standalone is installed.
- PLECS XML-RPC is reachable at `http://localhost:1080/RPC2`.
- Python dependencies are available from the repo virtual environment.
- If using `pyplecs` auto-launch, create `config/default.yml` at the repo root with the PLECS executable path:

```yaml
plecs:
  executable_paths:
    - "C:/Program Files/Plexim/PLECS 4.7 (64 bit)/plecs.exe"
  xmlrpc:
    host: localhost
    port: 1080
    timeout: 30
  auto_launch: true
  auto_launch_wait: 30
  simulation:
    timeout: 300
    auto_save: true
    save_format: mat
```

Adjust the executable path for the local install. On this machine, no PLECS executable was found in the common Windows install locations during the skill capture.

## Run A Model

Use `PlecsServer` with the `.plecs` file path. This loads the model, runs the default simulation, and closes it when done.

```python
from pathlib import Path

from pyplecs.pyplecs import PlecsServer

model = Path(r"c:\Users\minjiec\Documents\GitHub\OpenPELS\plecs\synchronous_buck_converter\synchronous_buck_converter.plecs")

with PlecsServer(model_file=str(model), auto_launch=True) as server:
    result = server.simulate()
    print(result)
```

Run it from PowerShell with the repo virtual environment:

```powershell
.\.venv\Scripts\python.exe run_plecs_model.py
```

## Run With Model Variables

Pass PLECS model variables through `ModelVars` by giving `simulate()` a dictionary. `pyplecs` converts the dictionary automatically.

```python
from pyplecs.pyplecs import PlecsServer

model = r"c:\Users\minjiec\Documents\GitHub\OpenPELS\plecs\buck_converter_bcm\buck_converter_bcm.plecs"

with PlecsServer(model_file=model, auto_launch=True) as server:
    result = server.simulate({"Vi": 12.0, "Vo": 5.0})
    print(result)
```

For parameter sweeps, use PLECS native parallel batch simulation:

```python
from pyplecs.pyplecs import PlecsServer

model = r"c:\path\to\model.plecs"
params = [
    {"Vi": 12.0},
    {"Vi": 24.0},
    {"Vi": 48.0},
]

with PlecsServer(model_file=model, auto_launch=True) as server:
    results = server.simulate_batch(params)
    print(results)
```

## Check XML-RPC Manually

Use this quick probe before debugging model issues:

```python
import xmlrpc.client

server = xmlrpc.client.ServerProxy("http://localhost:1080/RPC2")
print(server.system.listMethods())
```

If this fails, start PLECS Standalone and enable or verify the XML-RPC server on port `1080`.

## Verify Success

- `PlecsServer(...)` does not raise `ConnectionError`.
- `server.health_check()` reports `{"available": True, "backend": "plecs-xmlrpc", ...}`.
- `simulate()` returns model output data instead of an XML-RPC fault.
- For models that save traces or files, confirm the expected outputs appear next to the model or in the configured output directory.

## Troubleshooting

- `PLECS XML-RPC not reachable on localhost:1080`: start PLECS manually, verify XML-RPC is enabled, or fix `config/default.yml`.
- `PLECS executable not found`: add the real `plecs.exe` path to `plecs.executable_paths`.
- Model load failures are often path-related. Use absolute `.plecs` paths and keep any companion `_plecs` folders or device XML files next to the model.
- If a simulation hangs, close the model or restart PLECS, then retry with a shorter simulation stop time or simpler parameters.
- Prefer `simulate(parameters={...})` / `simulate_batch([...])` over editing model files for sweeps.
