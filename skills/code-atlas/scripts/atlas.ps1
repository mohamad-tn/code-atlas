$ErrorActionPreference = 'Stop'
$nodeScript = Join-Path $PSScriptRoot 'atlas.mjs'
$pythonScript = Join-Path $PSScriptRoot 'atlas.py'

if (Get-Command node -ErrorAction SilentlyContinue) {
    & node $nodeScript @args
    exit $LASTEXITCODE
}
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 $pythonScript @args
    exit $LASTEXITCODE
}
if (Get-Command python -ErrorAction SilentlyContinue) {
    & python $pythonScript @args
    exit $LASTEXITCODE
}
Write-Error 'Code Atlas requires Node.js 18+ or Python 3.10+.'
exit 127
