$ErrorActionPreference = 'Stop'
# Open this model in SIMetrix/SIMPLIS and run the configured analysis.
$model = Resolve-Path (Join-Path $PSScriptRoot '..\source\SystemDesigner Synchronous Buck with DPWM - full.sxsch')
Write-Output $model
