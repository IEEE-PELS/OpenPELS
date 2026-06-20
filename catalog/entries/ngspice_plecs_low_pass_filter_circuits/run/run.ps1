$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot '..\results') | Out-Null
& ngspice -b (Join-Path $PSScriptRoot '..\source\plecs_low_pass_filter_circuits.cir')
