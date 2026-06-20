$ErrorActionPreference = 'Stop'
# Open this model in SIMetrix/SIMPLIS and run the configured analysis.
$model = Resolve-Path (Join-Path $PSScriptRoot '..\source\Class-D Audio Amplifier - full.sxsch')
Write-Output $model
