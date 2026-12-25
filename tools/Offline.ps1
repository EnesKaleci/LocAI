# Offline package inventory, verified copy and installation. Windows PowerShell 5.1+.
[CmdletBinding()]
param(
    [ValidateSet('List','Verify','Copy','Install')][string]$Action='List',
    [string]$Folder,
    [string]$Destination
)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($Folder)) {$Folder=Join-Path $root 'offline-packages'}
function Get-LocalFolder([string]$Value) {
    $full=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Value)
    if ($full -notmatch '^[A-Za-z]:\\' -or ([IO.DriveInfo]::new($full.Substring(0,3))).DriveType -eq 'Network') {
        throw 'Use a local disk or USB drive.'
    }
    return $full
}
$Folder=Get-LocalFolder $Folder
if ($Action -eq 'Copy') {
    if (!$Destination) {throw 'Specify -Destination for Copy.'}
    $Destination=Get-LocalFolder $Destination
    [void][IO.Directory]::CreateDirectory($Destination)
}
$errorsFound=0
$total=0
foreach ($package in 'bundle','vision','image-model') {
    $items=Get-Content -Raw -LiteralPath "$root\docs\$package.json" | ConvertFrom-Json
    foreach ($item in $items) {
        foreach ($part in $item.parts) {
            if ($part.name -notmatch '^[a-zA-Z0-9_.-]+\.[0-9]+$' -or $part.sha256 -notmatch '^[a-f0-9]{64}$') {
                throw 'Invalid package manifest.'
            }
            $total+=[long]$part.size
            $path=Join-Path $Folder $part.name
            $status='Missing'
            if (Test-Path -LiteralPath $path -PathType Leaf) {
                $file=Get-Item -LiteralPath $path
                if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) {$status='Link'}
                elseif ($file.Length -ne $part.size) {$status='Wrong size'}
                elseif ($Action -eq 'List') {$status='Present'}
                elseif ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $part.sha256) {$status='Bad hash'}
                else {$status='Verified'}
            }
            if ($status -notin 'Present','Verified') {$errorsFound++}
            elseif ($Action -eq 'Copy') {
                $target=Join-Path $Destination $part.name
                if (!(Test-Path -LiteralPath $target)) {
                    [IO.File]::Copy($path,$target,$false)
                }
                if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $part.sha256) {
                    throw "Destination mismatch. Existing files are never overwritten: $target"
                }
                $status='Ready'
            }
            Write-Output "$package | $status | $($part.name)"
        }
    }
}
Write-Output ("Total {0:N2} GiB | Missing or invalid: {1}" -f ($total/1GB),$errorsFound)
if ($Action -ne 'List' -and $errorsFound) {throw 'Incomplete offline package set.'}
if ($Action -eq 'Install') {
    & "$PSScriptRoot\Setup-LocAI.ps1" -OfflineFolder $Folder
}
