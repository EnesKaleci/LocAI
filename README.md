# LocAI · v1.1.0

**[English](README.en.md)** · [Tam Windows paketi](https://github.com/EnesKaleci/LocAI/releases/tag/v1.1.0) · [Sürüm notları](docs/1.1.0.md)

LocAI, Windows üzerinde kendi bilgisayarında çalışan Türkçe bir yapay zekâ asistanıdır. Bir belge hakkında soru sorabilir, kod yazdırabilir veya mikrofondan konuşabilirsin. Model seçimi, metin üretimi, konuşma ve belge araması cihazında yapılır. Kurulum tamamlandığında bu işlevler için internet, bulut hesabı veya ücretli API gerekmez.

[Katkı rehberi](CONTRIBUTING.md) · [Güvenlik](SECURITY.md) · [MIT](LICENSE) · [Üçüncü taraflar](THIRD_PARTY.md)

## Klonla ve çalıştır

Windows 11 x64 ve uyumlu NVIDIA sürücüsüyle aşağıdaki komutları PowerShell'de çalıştır.

~~~powershell
git clone https://github.com/EnesKaleci/LocAI.git
cd LocAI
.\LocAI.cmd
~~~

İlk açılışta GitHub Releases üzerinden yaklaşık 16 GB indirilir. Kurulum için 50 GB boş alan ayır. Betik dosyaları depodaki SHA-256 listesiyle doğrular ve yalnızca modelleri, Python, Node.js ve çalışma bağımlılıklarını kurar. Kesinti olursa aynı komutu yeniden çalıştır. Sonraki açılışlarda internet gerekmez. Yeni kurulum için boş bir klasöre klonla. Elle kurulan .venv geliştirme ortamı önceliklidir.

## Alternatif çevrimdışı kurulum

1. **Releases → v1.1.0** altında tüm numaralı ZIP parçalarını, `LocAI-1.1.0.parts.json` ve `Join-LocAI.ps1` dosyalarını aynı boş klasöre indir. GitHub'ın otomatik kaynak kodu ZIP'i modelleri içermez.
2. O klasörde PowerShell aç. Aşağıdaki komut her parçanın ve birleşik ZIP'in SHA-256 değerini denetler.

```powershell
.\Join-LocAI.ps1
```

3. Doğrulanan ZIP'i kısa bir yola çıkar. Başka bir kurulumun üzerine yazma. Parçalar, ZIP ve çıkarılan dosyalar için toplam yaklaşık 50 GB boş yer ayır.
4. **LocAI.cmd** ile başlat. Tarayıcıda [yerel sohbeti](http://127.0.0.1:8000/) aç. **LocAI-Kapat.cmd** çekirdeği ve modeli kapatır. Sekmeyi kapatmak sunucuyu durdurmaz.

Referans bilgisayar Windows 11 x64, Ryzen 5 3600, 16 GB RAM, RTX 3060 Ti 8 GB ve SSD kullanıyor. Paket NVIDIA CUDA 13.5 uyumlu sürücü bekler. Mikrofon için tarayıcı izni, yedek ses için Windows Türkçe sesi gerekir. Başka donanımlarda performans ölçülmedi.

## Ne yapabilirsin?

| Örnek | LocAI nasıl çalışır? |
|---|---|
| “Ay neden parlar?” | Qwen3 8B genel sohbeti yürütür. |
| “Python ile CSV dosyasını oku.” | Qwen2.5 Coder 7B Instruct kod önerir. Üretilen kod otomatik çalıştırılmaz. |
| “3x + 6 = 27 denklemini çöz.” | DeepSeek R1 Distill Qwen 7B matematik ve mantık sorularını yanıtlar. |
| “Teslim tarihi hangi bölümde?” | + düğmesiyle eklediğin ve seçtiğin belgelerde ilgili parçaları arar, kaynak konumlarını gösterir. |
| “Bunu hızlandır.” | Kısa takip sorularında önceki modeli kullanabilir. |

**Otomatik** menüsünden modeli elle seçebilirsin. Seçim sözcük ve ifade kurallarına dayanır. Belge seçiliyken otomatik mod Qwen3 kullanır. Her yanıtın altında model adı görünür. Üç model de Q4_K_M biçimindedir. Bellekte bir dil modeli tutulur. Geçiş yükleme süresi ekler. 15 dakika kullanılmayan model boşaltılır. Yeni mesaj modeli uyandırır. 4.096 token bağlam dolunca eski turlar ekrandaki arşivde kalır, modele gönderilen geçmiş kısalır.

### Ses, hafıza ve belgeler

- **Sesli sohbet** düğmesine bas, mikrofon izni ver ve konuş. Duraklamadan sonra Whisper Small veya Base metni gönderir. Piper Türkçe DFKI yanıtı okur ve dinleme sürer. Ayarlar'da mikrofonu, bekleme süresini, otomatik okumayı ve Microsoft Tolga seçeneğini değiştirebilirsin. Esc oturumu bitirir. Gürültü ve özel adlar hatalı tanınabilir.
- **Kişisel hafıza** paneli kalıcı not ekler, düzenler ve siler. Sohbet arşivi ve notlar SQLite'ta saklanır. Bu işlem model ağırlıklarını eğitmez.
- **Bilgi tabanı** PDF, DOCX, DOC, TXT, Markdown ve CSV metinlerini işler. SQLite FTS5 ile bulunan bölümler modele bağlam olarak verilir. Görüntü tabanlı taramalarda OCR yoktur. Özetler seçilen bölümlerle sınırlıdır.
- **Bilgisayar** paneli izin verilen uygulamaları açabilir, dosya adlarını arayabilir, sistem durumunu gösterebilir, sesi ayarlayabilir ve ekran görüntüsü kaydedebilir. Güç işlemleri onay ister. Sesle uygulama başlatma kapalıdır. Harici uygulamalar internet kullanabilir.

## Geliştirme ve doğrulama

M0–M3 donanım ölçümü, model kurulumu ve çevrimdışı denemeleri kapsadı. M4–M7 ile FastAPI, yerel tarayıcı arayüzü, SQLite ve belge araması eklendi. M8–M10 sesli sohbet, uyku, masaüstü işlemleri ve [ilk sürüm testlerini](docs/M10.md) getirdi. 1.1.0 ile üç model arasında seçim ve Piper eklendi. Eski M belgeleri tarihsel kayıtlardır. Güncel kurulum için bu sayfayı kullan.

[İngilizce teknik rehberde](README.en.md#development) kaynak koddan kurulum komutları, dizinler ve API örnekleri bulunur. Python 3.13 ve Node.js ile bağımlılıkları kur. Tam paketten models ve runtime dizinlerini kopyala. Testler için uygulamayı boş bir deneme kurulumunda aç. Bazı testler geçici sohbet oluşturur.

## Gizlilik ve sınırlar

Yerel API kimlik doğrulaması kullanmaz. 8000 ve 8080 portlarını ağ veya internete açma. Yeni kurulumun `memory/locai.sqlite3` dosyası şifresizdir. Yedek almadan önce uygulamayı durdur. Sohbet, belge metni, kişisel not, ekran görüntüsü, günlük ve eski yedekler dağıtıma dahil edilmez. Yanıtları ve kodu kullanmadan önce denetle.

Mobil erişim, kamera, görsel anlama, otonom ajanlar ve veritabanı şifrelemesi gelecek için değerlendirilen özelliklerdir. Üçüncü taraf modellerin kendi koşulları geçerlidir. DFKI eğitim verisi ticari olmayan kullanım şartı taşır. [Kaynaklar ve lisans bilgileri](README.en.md#components-and-terms).
