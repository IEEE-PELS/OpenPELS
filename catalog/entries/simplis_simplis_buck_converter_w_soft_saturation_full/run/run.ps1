$ErrorActionPreference = 'Stop'
# Open this model in SIMetrix/SIMPLIS and run the configured analysis.
$model = Resolve-Path (Join-Path $PSScriptRoot '..\source\SIMPLIS Buck Converter w Soft Saturation - full.sxsch')
Write-Output $model
