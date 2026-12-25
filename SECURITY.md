# Güvenlik · Security

Güvenlik açıklarını herkese açık Issue olarak paylaşma. GitHub Security sekmesindeki özel bildirim kanalını kullan. Gerçek kişisel veriler, dosya yolları, API anahtarları veya sohbetler ekleme. Sürümü, etkiyi ve kişisel veri içermeyen örneği belirt.

Use GitHub's private vulnerability reporting under Security. Include the version, impact and a minimal synthetic reproduction. Do not publish credentials, personal data, screenshots of private documents or exploit details in an issue.

LocAI is a single-user application. Keep both HTTP services on 127.0.0.1. The loopback API has no account authentication. Windows DPAPI protects the SQLite image at rest under the current user profile. Local processes can access the API. Review desktop confirmations. Treat imported documents and generated code as untrusted. Stop the application before copying its data. Verify release checksums and inspect scripts before running them.

## M17 · Telefon / Phone

Yerel telefon erişimi kapalı başlar. Yalnızca güvenilir bir özel ağ seç. Sertifikayı doğrulamadan kod girme. Paneli kapatmak bağlantıyı kesmez. Bilinmeyen bağlantıyı hemen sonlandır.

The optional HTTPS listener is separate from the loopback-only desktop services. Verify the ephemeral certificate before entering the pairing code. Use a trusted subnet, keep the code private, and disconnect unknown peers immediately. Do not enable router forwarding. The temporary TLS files are loaded from the Windows temporary directory and normally removed during startup. A forced shutdown may leave temporary files.

[M18 · Yedekleme ve sınırlar / Backup and limitations](docs/M18.md) · [Windows DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata)
