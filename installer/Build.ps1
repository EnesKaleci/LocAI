$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot)
$out='releases\windows'
New-Item -ItemType Directory -Force $out | Out-Null
git archive --format=zip --output="$out\app.zip" b191609b6121617c9c2d189a9efbd14355cbe402 -- backend core docs frontend tools control.py VERSION LocAI.cmd LocAI-Kapat.cmd LocAI-Geri-Yukle.cmd LICENSE THIRD_PARTY.md requirements.lock
if($LASTEXITCODE){throw 'Source archive failed'}
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe /platform:x64 /optimize+ /codepage:65001 /win32manifest:installer\app.manifest /reference:System.IO.Compression.dll /reference:System.IO.Compression.FileSystem.dll /reference:Microsoft.CSharp.dll /resource:"$out\app.zip,app.zip" /out:"$out\LocAI-Kur.exe" installer\Setup.cs
if($LASTEXITCODE){throw 'Build failed'}
Get-FileHash "$out\LocAI-Kur.exe" | Format-List
