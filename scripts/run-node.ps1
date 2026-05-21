param(
  [Parameter(ValueFromRemainingArguments = $true)]
  [string[]] $NodeArgs
)

$ErrorActionPreference = "Stop"

$candidates = @()

if ($env:DENKOGE_NODE) {
  $candidates += $env:DENKOGE_NODE
}

$candidates += @(
  "$HOME\.fairies\node-versions\v22.16.0\installation\node.exe",
  "C:\Program Files\nodejs\node.exe"
)

$pathNode = Get-Command node -ErrorAction SilentlyContinue
if ($pathNode) {
  $candidates += $pathNode.Source
}

foreach ($candidate in ($candidates | Where-Object { $_ } | Select-Object -Unique)) {
  if (-not (Test-Path -LiteralPath $candidate)) {
    continue
  }

  & $candidate -e "console.log('denkoge-node-ok')" *> $null
  if ($LASTEXITCODE -ne 0) {
    continue
  }

  $nodeDir = Split-Path -Parent $candidate
  $env:Path = "$nodeDir;$env:Path"
  & $candidate @NodeArgs
  exit $LASTEXITCODE
}

Write-Error "No usable Node.js runtime found. Set DENKOGE_NODE to a working node.exe path."
exit 1
