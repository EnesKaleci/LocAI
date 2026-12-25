param([switch]$Baseline)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
function Check-Link {
    if ($Baseline) {return}
    $up = @(Get-NetAdapter -ErrorAction Stop | Where-Object Status -eq Up)
    if ($up.Count) {throw "Ag baglantisi etkin ($($up.Name -join ', ')). Ethernet kablosunu cikartip tekrar dene."}
    $interfaces = @(Get-NetIPInterface -PolicyStore ActiveStore -ErrorAction Stop)
    $routes = @(Get-NetRoute -PolicyStore ActiveStore -ErrorAction Stop | Where-Object { $_.DestinationPrefix -in '0.0.0.0/0','::/0' -and $_.State -eq 'Alive' })
    foreach ($route in $routes) {
        $match = @($interfaces | Where-Object { $_.InterfaceIndex -eq $route.InterfaceIndex -and [string]$_.AddressFamily -eq [string]$route.AddressFamily })
        if (!$match.Count -or ($match | Where-Object ConnectionState -ne Disconnected)) {
            throw "Rota icin baglanti kesildigi dogrulanamadi ($($route.InterfaceAlias), $($route.AddressFamily)). 10 saniye sonra tekrar dene."
        }
    }
}
Check-Link
Add-Type -AssemblyName System.Net.Http
$h=New-Object System.Net.Http.HttpClientHandler
$h.UseProxy=$false
$h.AllowAutoRedirect=$false
$c=New-Object System.Net.Http.HttpClient($h)
$url='http://127.0.0.1:8080'
$rows=foreach($q in 'Türkçe olarak üç renk say.','Ay neden parlar? İki kısa cümleyle açıkla.','İstanbul hakkında iki cümle yaz.'){
 Check-Link
 $body=@{model='LocAI';messages=@(@{role='user';content=$q});max_tokens=96;temperature=0} | ConvertTo-Json -Depth 5
 $data=New-Object System.Net.Http.StringContent($body,[Text.Encoding]::UTF8,'application/json')
 $timer=[Diagnostics.Stopwatch]::StartNew()
 $response=$c.PostAsync("$url/v1/chat/completions",$data).GetAwaiter().GetResult()
 $timer.Stop()
 $null=$response.EnsureSuccessStatusCode()
 $r=$response.Content.ReadAsStringAsync().GetAwaiter().GetResult() | ConvertFrom-Json
 Check-Link
 $answer=$r.choices[0].message.content
 if (!$answer){throw 'Bos cevap'}
 $os=Get-CimInstance Win32_OperatingSystem
 [pscustomobject]@{Question=$q;Answer=$answer;ElapsedMs=$timer.ElapsedMilliseconds;Tokens=$r.usage.completion_tokens;TokensPerSec=$r.timings.predicted_per_second;FreeRamMiB=[int]($os.FreePhysicalMemory/1024);GpuUsedFreeMiB=(nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader,nounits)}
}
$c.Dispose()
$mode=if($Baseline){'baseline'}else{'offline'}
$rows | ConvertTo-Json | Set-Content "$root\logs\M3-$mode.json" -Encoding UTF8
$rows | Format-List
"OK - $mode"

