$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$type = [Windows.Media.SpeechSynthesis.SpeechSynthesizer,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
$voice = $type::AllVoices | Where-Object Language -eq 'tr-TR' | Select-Object -First 1
if (!$voice) { throw 'Turkce ses bulunamadi' }
$synth = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$synth.Voice = $voice
$text = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String([Console]::ReadLine()))
$method = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
} | Select-Object -First 1
$task = $method.MakeGenericMethod([Windows.Media.SpeechSynthesis.SpeechSynthesisStream]).Invoke($null,@($synth.SynthesizeTextToStreamAsync($text)))
$audio = $task.GetAwaiter().GetResult()
$stream = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($audio)
$stream.CopyTo([Console]::OpenStandardOutput())
$stream.Dispose()
$synth.Dispose()
