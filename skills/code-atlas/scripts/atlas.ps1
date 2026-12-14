$ErrorActionPreference = 'Stop'
$nodeScript = Join-Path $PSScriptRoot 'atlas.mjs'
$pythonScript = Join-Path $PSScriptRoot 'atlas.py'

if (Get-Command node -ErrorAction SilentlyContinue) {
    try {
        $nodeMajor = [int](& node -p 'process.versions.node.split(".")[0]' 2>$null)
        if ($LASTEXITCODE -eq 0 -and $nodeMajor -ge 18) {
            & node $nodeScript @args
            exit $LASTEXITCODE
        }
    } catch { }
}
if (Get-Command py -ErrorAction SilentlyContinue) {
    try {
        $pyVersion = [int](& py -3 -c 'import sys; print(sys.version_info.major * 100 + sys.version_info.minor)' 2>$null)
        if ($LASTEXITCODE -eq 0 -and $pyVersion -ge 310) {
            & py -3 $pythonScript @args
            exit $LASTEXITCODE
        }
    } catch { }
}
if (Get-Command python -ErrorAction SilentlyContinue) {
    try {
        $pythonVersion = [int](& python -c 'import sys; print(sys.version_info.major * 100 + sys.version_info.minor)' 2>$null)
        if ($LASTEXITCODE -eq 0 -and $pythonVersion -ge 310) {
            & python $pythonScript @args
            exit $LASTEXITCODE
        }
    } catch { }
}
Write-Error 'Code Atlas requires Node.js 18+ or Python 3.10+.'
exit 127
