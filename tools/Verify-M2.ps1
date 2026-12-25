$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot)
$file='models\Qwen3-8B-Q4_K_M.gguf.part'
if((Get-Item $file).Length -ne 5027783488){throw 'size'}
if((Get-FileHash $file).Hash -ne 'd98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785'){throw 'sha256'}
Rename-Item $file 'Qwen3-8B-Q4_K_M.gguf'
'Verified'
