$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$apiDir = Join-Path $root "apps\api"
$venvPython = Join-Path $root ".venv\Scripts\python.exe"

$candidates = @()

if ($env:DENKOGE_PYTHON) {
  $candidates += $env:DENKOGE_PYTHON
}

$candidates += @(
  $venvPython,
  $(
    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonCommand) {
      $pythonCommand.Source
    }
  )
)

foreach ($candidate in ($candidates | Where-Object { $_ } | Select-Object -Unique)) {
  if (-not (Test-Path -LiteralPath $candidate)) {
    continue
  }

  & $candidate -c "import sys; print('denkoge-python-ok')" *> $null
  if ($LASTEXITCODE -ne 0) {
    continue
  }

  $pythonDir = Split-Path -Parent $candidate
  $env:Path = "$pythonDir;$env:Path"
  Set-Location -LiteralPath $apiDir
  & $candidate -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
  exit $LASTEXITCODE
}

Write-Error "No usable Python runtime found. Set DENKOGE_PYTHON to a working python.exe path or create .venv first."
exit 1