$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $root ".venv\Scripts\python.exe"

if (Test-Path -LiteralPath $venvPython) {
  $python = $venvPython
} elseif ($env:DENKOGE_PYTHON) {
  $python = $env:DENKOGE_PYTHON
} else {
  $pythonCommand = Get-Command python -ErrorAction Stop
  $python = $pythonCommand.Source
}

& $python -m pytest (Join-Path $root "apps\api\tests") -q
exit $LASTEXITCODE
