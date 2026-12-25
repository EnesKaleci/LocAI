$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$exe = Join-Path $root 'runtime\b13700\llama-server.exe'
if (!(Test-Path $exe)) { throw 'llama-server.exe bulunamadi' }
Push-Location (Split-Path $exe)
try {
    & $exe --version
    if ($LASTEXITCODE) { throw 'Surum testi basarisiz' }
    $devices = & $exe --offline --list-devices
    $devices
    if ($LASTEXITCODE -or !($devices -match 'CUDA0:.*3060 Ti')) { throw 'CUDA0 bulunamadi' }
} finally { Pop-Location }
