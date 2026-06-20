$ErrorActionPreference = 'Stop'
# Open this model in SIMetrix/SIMPLIS and run the configured analysis.
$model = Resolve-Path (Join-Path $PSScriptRoot '..\source\Synchronous Buck with Digital PWM - full.sxsch')
Write-Output $model
