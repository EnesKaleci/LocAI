# Windows PowerShell 5.1 or PowerShell 7. First-run dependency installer.
[CmdletBinding()]
param([string]$OfflineFolder)
$ErrorActionPreference = 'Stop'
function Install-LocAIBase {
$root = Split-Path $PSScriptRoot
$manifest = Get-Content -LiteralPath "$root\docs\bundle.json" -Raw | ConvertFrom-Json
$base = 'https://github.com/EnesKaleci/LocAI/releases/download/v1.1.0'
$work = Join-Path $root '.locai-setup'
$stage = Join-Path $work 'stage'
$zip = Join-Path $work 'bundle.zip'
$targets = @('models','runtime','frontend/node_modules')
$required = @('runtime/py/python.exe','runtime/node/node.exe','runtime/b13700/llama-server.exe',
 'runtime/whisper/Release/whisper-cli.exe','frontend/node_modules/word-extractor/package.json',
 'models/Qwen3-8B-Q4_K_M.gguf','models/qwen2.5-coder-7b-instruct-q4_k_m.gguf',
 'models/DeepSeek-R1-Distill-Qwen-7B-Q4_K_M.gguf','models/ggml-small-q5_1.bin',
 'models/ggml-base-q5_1.bin','models/tr_TR-dfki-medium.onnx','models/tr_TR-dfki-medium.onnx.json')
if (-not ($required | Where-Object { -not (Test-Path -LiteralPath (Join-Path $root $_) -PathType Leaf) })) { return }
if (-not [Environment]::Is64BitOperatingSystem) {throw 'Windows x64 required.'}
[void][IO.Directory]::CreateDirectory($work)
$lock = [IO.File]::Open((Join-Path $work 'install.lock'),'OpenOrCreate','Write','None')
try {
    foreach ($target in $targets) {
        $path = Join-Path $root $target
        if ((Test-Path -LiteralPath $path) -and !(Test-Path -LiteralPath "$work\$($target.Split('/')[-1]).ready")) {
            throw "Found existing $target. Use a fresh clone to avoid overwriting your files."
        }
    }
    Write-Host 'LocAI 1.1.0 | First install / Ilk kurulum | 15.98 GB | Windows x64 + NVIDIA'
    $i=0
    foreach ($part in $manifest.parts) {
        $i++
        if ($part.name -ne ('LocAI-1.1.0.zip.{0:D3}' -f $i)) {throw 'Invalid manifest'}
        $file=Join-Path $work $part.name
        if ($OfflineFolder) {$file=Join-Path $OfflineFolder $part.name}
        Write-Host "[$i/$($manifest.parts.Count)] $($part.name)"
        if (!$OfflineFolder -and (!(Test-Path -LiteralPath $file) -or (Get-Item -LiteralPath $file).Length -ne $part.size)) {
            & curl.exe --fail --location --proto '=https' --proto-redir '=https' --retry 4 --continue-at - --output $file "$base/$($part.name)"
            if ($LASTEXITCODE) {throw 'Download failed. Run LocAI.cmd again to resume.'}
        }
        if ((Get-FileHash -LiteralPath $file).Hash -ne $part.sha256) {
            if (!$OfflineFolder) {Remove-Item -LiteralPath $file}
            throw "Checksum error. Retry part $i."
        }
    }
    $output=[IO.File]::Open($zip,'Create','Write')
    try {
        foreach ($part in $manifest.parts) {
            $dir=if ($OfflineFolder) {$OfflineFolder} else {$work}
            $inputFile=[IO.File]::OpenRead((Join-Path $dir $part.name))
            try {$inputFile.CopyTo($output)} finally {$inputFile.Dispose()}
        }
    } finally {$output.Dispose()}
    if ((Get-FileHash -LiteralPath $zip).Hash -ne $manifest.sha256) {throw 'ZIP verification failed.'}
    Write-Host 'SHA256 OK. Installing local models and runtime...'
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $archive=[IO.Compression.ZipFile]::OpenRead($zip)
    try {
        foreach ($entry in $archive.Entries) {
            if ($entry.FullName -notmatch '^LocAI-1\.1\.0/((?:runtime|models|frontend/node_modules)/.+)$') {continue}
            $dest=[IO.Path]::GetFullPath((Join-Path $stage $Matches[1]))
            if (!$dest.StartsWith("$stage\",[StringComparison]::OrdinalIgnoreCase)) {throw 'Invalid ZIP path'}
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dest))
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry,$dest,$true)
        }
    } finally {$archive.Dispose()}
    foreach ($item in $required) {
        if (!(Test-Path -LiteralPath (Join-Path $stage $item) -PathType Leaf)) {throw "Missing $item"}
    }
    foreach ($target in $targets) {
        $path=Join-Path $root $target
        if (!(Test-Path -LiteralPath $path)) {
            [IO.File]::WriteAllText("$work\$($target.Split('/')[-1]).ready",$manifest.sha256)
            [IO.Directory]::Move((Join-Path $stage $target),$path)
        }
    }
    Remove-Item -LiteralPath $zip
    if (!$OfflineFolder) {
        foreach ($part in $manifest.parts) { Remove-Item -LiteralPath (Join-Path $work $part.name) }
    }
    Write-Host 'LocAI ready / Kurulum tamamlandi.'
} finally {$lock.Dispose()}

}
Install-LocAIBase
& "$PSScriptRoot\Install-Vision.ps1" -OfflineFolder $OfflineFolder
& "$PSScriptRoot\Install-Studio.ps1" -OfflineFolder $OfflineFolder
