$ErrorActionPreference = 'Stop'
# Requires LTspice on PATH or edit $ltspiceExe below.
$ltspiceExe = 'XVIIx64.exe'
$sourceDir = Resolve-Path (Join-Path $PSScriptRoot '..\source')
$resultsDir = Resolve-Path (Join-Path $PSScriptRoot '..\results')
$previousLocation = Get-Location
$exitCode = 0
Set-Location $sourceDir
try {
    & $ltspiceExe -b '.\SCC_Ladder_2to1_PhaseShiftResonant.asc'
    $exitCode = $LASTEXITCODE
} finally {
    Get-ChildItem -Path $sourceDir -File | Where-Object { $_.Extension -in @('.raw', '.log') } | Move-Item -Destination $resultsDir -Force
    Set-Location $previousLocation
}
if ($exitCode -ne 0) { exit $exitCode }
