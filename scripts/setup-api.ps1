$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $root ".venv\Scripts\python.exe"
$requirements = Join-Path $root "apps\api\requirements.txt"

if ($env:DENKOGE_PYTHON) {
  $python = $env:DENKOGE_PYTHON
} else {
  $pythonCommand = Get-Command python -ErrorAction Stop
  $python = $pythonCommand.Source
}

if (-not (Test-Path -LiteralPath $venvPython)) {
  & $python -m venv (Join-Path $root ".venv")
}

& $venvPython -m pip install -r $requirements
exit $LASTEXITCODE
