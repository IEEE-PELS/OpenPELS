$ErrorActionPreference = 'Stop'
# Open this model in SIMetrix/SIMPLIS and run the configured analysis.
$model = Resolve-Path (Join-Path $PSScriptRoot '..\source\6-phase Synchronous Buck.sxsch')
Write-Output $model
