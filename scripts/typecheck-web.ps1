$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$tsc = Join-Path $root "node_modules\typescript\bin\tsc"

if (-not (Test-Path -LiteralPath $tsc)) {
  Write-Error "TypeScript is not installed. Run npm install first on a machine with a working npm."
  exit 1
}

$tsconfig = Join-Path $root "apps\web\tsconfig.json"
& (Join-Path $PSScriptRoot "run-node.ps1") -NodeArgs @($tsc, "-p", $tsconfig, "--noEmit")
exit $LASTEXITCODE
