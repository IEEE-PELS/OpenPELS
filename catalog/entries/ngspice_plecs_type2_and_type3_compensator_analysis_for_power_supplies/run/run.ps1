$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot '..\results') | Out-Null
& ngspice -b (Join-Path $PSScriptRoot '..\source\plecs_type2_and_type3_compensator_analysis_for_power_supplies.cir')
