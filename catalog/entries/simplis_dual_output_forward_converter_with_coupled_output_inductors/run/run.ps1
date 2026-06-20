$ErrorActionPreference = 'Stop'
# Open this model in SIMetrix/SIMPLIS and run the configured analysis.
$model = Resolve-Path (Join-Path $PSScriptRoot '..\source\Dual-Output Forward Converter with Coupled Output Inductors.sxsch')
Write-Output $model
