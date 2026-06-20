$ErrorActionPreference = 'Stop'
# Open this model in SIMetrix/SIMPLIS and run the configured analysis.
$model = Resolve-Path (Join-Path $PSScriptRoot '..\source\ZVS Full Bridge w Synchronous Rectified Output.sxsch')
Write-Output $model
