$ErrorActionPreference = "Stop"

& (Join-Path $PSScriptRoot "typecheck-web.ps1")
if ($LASTEXITCODE -ne 0) {
  exit $LASTEXITCODE
}

& (Join-Path $PSScriptRoot "test-api.ps1")
exit $LASTEXITCODE
