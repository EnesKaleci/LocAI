[CmdletBinding()]
param([string]$OfflineFolder)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$work = Join-Path $root '.locai-setup'
$models = Join-Path $root 'models'
$items = Get-Content -LiteralPath "$root\docs\image-model.json" -Raw | ConvertFrom-Json
$base = 'https://github.com/EnesKaleci/LocAI/releases/download/v1.6.0'
[void][IO.Directory]::CreateDirectory($work)
[void][IO.Directory]::CreateDirectory($models)
$lock = [IO.File]::Open((Join-Path $work 'install.lock'),'OpenOrCreate','Write','None')
try {
    foreach ($item in $items) {
        if ($item.name -notin @('v1-5-pruned-emaonly-fp16.safetensors','sd-master-0a45f1e-bin-win-vulkan-x64.zip')) {throw 'Invalid model'}
        $engine = $item.name.EndsWith('.zip')
        $bin = Join-Path $root 'runtime\sd-0a45f1e'
        if ($engine -and (Test-Path -LiteralPath "$bin\sd-cli.exe")) {continue}
        $target = if ($engine) {Join-Path $work $item.name} else {Join-Path $models $item.name}
        if (!$engine -and (Test-Path -LiteralPath $target)) {
            if ((Get-Item -LiteralPath $target).Length -ne $item.size) {throw "Check existing $target"}
            continue
        }
        $paths = @()
        foreach ($part in $item.parts) {
            if ($part.name -ne ('{0}.{1:D3}' -f $item.name,($paths.Count+1))) {throw 'Invalid part name'}
            $folder = if ($OfflineFolder) {$OfflineFolder} else {$work}
            $file = Join-Path $folder $part.name
            if (!$OfflineFolder -and (!(Test-Path -LiteralPath $file) -or (Get-Item -LiteralPath $file).Length -ne $part.size)) {
                Write-Host "LocAI studio | $($part.name)"
                & curl.exe --fail --location --proto '=https' --proto-redir '=https' --retry 4 --continue-at - --output $file "$base/$($part.name)"
                if ($LASTEXITCODE) {throw 'Download interrupted. Restart LocAI to resume.'}
            }
            if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $part.sha256) {
                if (!$OfflineFolder) {Remove-Item -LiteralPath $file}
                throw "Checksum mismatch for $file"
            }
            $paths += $file
        }
        $temp = Join-Path $work ($item.name+'.partial')
        $output = [IO.File]::Open($temp,'Create','Write')
        try {
            foreach ($file in $paths) {
                $source = [IO.File]::OpenRead($file)
                try {$source.CopyTo($output)} finally {$source.Dispose()}
            }
        } finally {$output.Dispose()}
        if ((Get-FileHash -LiteralPath $temp).Hash -ne $item.hash) {throw 'Studio asset verification failed'}
        if ($engine) {
            Add-Type -AssemblyName System.IO.Compression.FileSystem
            $staging = Join-Path $work ('engine-'+[guid]::NewGuid().ToString())
            [IO.Compression.ZipFile]::ExtractToDirectory($temp,$staging)
            if (!(Test-Path -LiteralPath "$staging\sd-cli.exe")) {throw 'Missing sd-cli.exe'}
            [void][IO.Directory]::CreateDirectory((Join-Path $root 'runtime'))
            [IO.Directory]::Move($staging,$bin)
            [IO.File]::Delete($temp)
        } else {
            [IO.File]::Move($temp,$target)
        }
        if (!$OfflineFolder) {foreach ($file in $paths) {Remove-Item -LiteralPath $file}}
        Write-Host "SHA256 OK $($item.name)"
    }
} finally {$lock.Dispose()}
