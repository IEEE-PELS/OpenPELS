$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot '..\results') | Out-Null
& ngspice -b (Join-Path $PSScriptRoot '..\source\plecs_buck_converter_with_loop_gain_analysis.cir')
