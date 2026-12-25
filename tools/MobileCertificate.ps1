# Ephemeral RSA key in Windows CNG. Only invoked by the local desktop process.
param([Parameter(Mandatory)][ipaddress]$Address,[Parameter(Mandatory)][string]$Folder)
$ErrorActionPreference = 'Stop'
$cfg=[System.Security.Cryptography.CngKeyCreationParameters]::new()
$cfg.ExportPolicy=[System.Security.Cryptography.CngExportPolicies]::AllowPlaintextExport
$cfg.Provider=[System.Security.Cryptography.CngProvider]::MicrosoftSoftwareKeyStorageProvider
$cfg.Parameters.Add([System.Security.Cryptography.CngProperty]::new('Length',[BitConverter]::GetBytes([int]2048),[System.Security.Cryptography.CngPropertyOptions]::None))
$key=[System.Security.Cryptography.CngKey]::Create([System.Security.Cryptography.CngAlgorithm]::Rsa,[System.Management.Automation.Language.NullString]::Value,$cfg)
try {
    $rsa=[System.Security.Cryptography.RSACng]::new($key)
    $req=[System.Security.Cryptography.X509Certificates.CertificateRequest]::new('CN=LocAI Mobile',$rsa,[System.Security.Cryptography.HashAlgorithmName]::SHA256,[System.Security.Cryptography.RSASignaturePadding]::Pkcs1)
    $san=[System.Security.Cryptography.X509Certificates.SubjectAlternativeNameBuilder]::new()
    $san.AddIpAddress($Address)
    $req.CertificateExtensions.Add($san.Build())
    $req.CertificateExtensions.Add([System.Security.Cryptography.X509Certificates.X509BasicConstraintsExtension]::new($false,$false,0,$true))
    $usage=[System.Security.Cryptography.OidCollection]::new()
    [void]$usage.Add([System.Security.Cryptography.Oid]::new('1.3.6.1.5.5.7.3.1'))
    $req.CertificateExtensions.Add([System.Security.Cryptography.X509Certificates.X509EnhancedKeyUsageExtension]::new($usage,$false))
    $cert=$req.CreateSelfSigned([DateTimeOffset]::UtcNow.AddMinutes(-5),[DateTimeOffset]::UtcNow.AddHours(12))
    $opt=[Base64FormattingOptions]::InsertLineBreaks
    $pub=[Convert]::ToBase64String($cert.RawData,$opt)
    $secret=[Convert]::ToBase64String($key.Export([System.Security.Cryptography.CngKeyBlobFormat]::Pkcs8PrivateBlob),$opt)
    [IO.File]::WriteAllText((Join-Path $Folder 'mobile.crt'),"-----BEGIN CERTIFICATE-----`n$pub`n-----END CERTIFICATE-----`n",[Text.Encoding]::ASCII)
    [IO.File]::WriteAllText((Join-Path $Folder 'mobile.key'),"-----BEGIN PRIVATE KEY-----`n$secret`n-----END PRIVATE KEY-----`n",[Text.Encoding]::ASCII)
} finally {
    if ($cert) {$cert.Dispose()}
    if ($rsa) {$rsa.Dispose()}
    $key.Dispose()
}
