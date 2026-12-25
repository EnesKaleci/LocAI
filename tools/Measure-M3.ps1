$ErrorActionPreference='Stop'
$qs=@('Ay neden parlar?','İstanbul hangi iki denize kıyısı olan bir ildir?','17 ile 24 çarpımı kaçtır?','Bu cümledeki tarihi gün.ay.yıl olarak yaz: Toplantı 7 Mart 2025 günü yapılacak.','Bir kutuda 12 elma var. Üçünü yedim, ikisini verdim. Kaç tane kaldı?')
$rows=foreach($n in 1,80,190,310){
foreach($q in $qs){
$context='Kayıt kodu: Lale-47. '+('Bu satır yalnızca örnek metin içeriyor. '*$n)
$b=@{model='LocAI';messages=@(@{role='system';content='Türkçe, kısa ve doğru yanıt ver. Emin değilsen belirt.'},@{role='user';content="$context Soruyu yanıtla ve sonuna kayıt kodunu ekle. $q"});temperature=0;max_tokens=128} | ConvertTo-Json -Depth 6
$r=Invoke-RestMethod http://127.0.0.1:8080/v1/chat/completions -NoProxy -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($b))
[pscustomobject]@{N=$n;Prompt=$r.usage.prompt_tokens;Speed=[math]::Round($r.timings.predicted_per_second,1);RAM=[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024);VRAM=[int](nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits);Q=$q;A=$r.choices[0].message.content}
}}
$rows | ConvertTo-Json | Set-Content "$PSScriptRoot\..\logs\M3-context.json"
$rows | ForEach-Object {"$($_.Prompt) $($_.Speed) $($_.RAM) $($_.VRAM) $($_.A)"}

