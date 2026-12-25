param([string]$Folder=$PWD)
$ErrorActionPreference='Stop'
$folderPath=(Resolve-Path -LiteralPath $Folder).Path
$manifest=Get-Content -LiteralPath (Join-Path $folderPath 'LocAI-1.1.0.parts.json') -Raw|ConvertFrom-Json
$target=Join-Path $folderPath 'LocAI-1.1.0.zip'
$i=0
foreach($part in $manifest.parts){
    $i++
    if($part.name -ne ('LocAI-1.1.0.zip.{0:D3}' -f $i)){throw 'Unexpected file name'}
    $source=Join-Path $folderPath $part.name
    if((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne $part.sha256){throw "Invalid part $i"}
}
$dest=[System.IO.File]::Open($target,'CreateNew','Write')
try{
    foreach($part in $manifest.parts){
        $inputFile=[System.IO.File]::OpenRead((Join-Path $folderPath $part.name))
        try{$inputFile.CopyTo($dest)}finally{$inputFile.Dispose()}
    }
}finally{$dest.Dispose()}
if((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $manifest.sha256){throw 'ZIP verification failed'}
Write-Output "SHA256 OK $target"
