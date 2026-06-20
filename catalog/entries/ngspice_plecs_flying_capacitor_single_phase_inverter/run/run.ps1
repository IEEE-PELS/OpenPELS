$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot '..\results') | Out-Null
& ngspice -b (Join-Path $PSScriptRoot '..\source\plecs_flying_capacitor_single_phase_inverter.cir')
