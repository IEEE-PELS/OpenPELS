$ErrorActionPreference = 'Stop'
# Requires PLECS Standalone XML-RPC server on localhost:1080.
$model = (Resolve-Path (Join-Path $PSScriptRoot '..\source\vienna_rectifier_with_hysteresis_controller.plecs')).Path
$env:OPENPELS_PLECS_MODEL = $model
python -c "import os, pathlib, xmlrpc.client; model = pathlib.Path(os.environ['OPENPELS_PLECS_MODEL']); server = xmlrpc.client.ServerProxy('http://localhost:1080/RPC2', allow_none=True); server.plecs.load(str(model).replace('\\\\', '/')); print('Loaded', model)"
