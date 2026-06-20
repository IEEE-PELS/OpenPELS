$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot '..\results') | Out-Null
& ngspice -b (Join-Path $PSScriptRoot '..\source\push_pull_converter.cir')
