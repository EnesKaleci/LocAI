# LocAI · v2.3.0

**[English](README.en.md)** · [Güncel sürüm](https://github.com/EnesKaleci/LocAI/releases/tag/v2.3.0) · [Sürüm notları](docs/M23.md)

## [Windows için LocAI’ı indir ↗](https://github.com/EnesKaleci/LocAI/releases/download/v2.3.0/LocAI-Kur.exe)

**LocAI-Kur.exe** dosyasını aç, **Kurulumu başlat** düğmesine bas. Kurulum bitince **LocAI’ı aç** seçeneğini kullan. Sonraki açılışlarda masaüstündeki **LocAI** ve **LocAI Kapat** kısayollarını kullanabilirsin. Git veya Python kurman gerekmez.

Windows x64 ve uyumlu NVIDIA ekran kartı için hazırlanmıştır. 55 GB boş alan ayır. İlk kurulum yaklaşık 20,42 GB indirir. Bağlantı kesilirse **Tekrar dene** düğmesini kullan. Kurulumdan sonra internet gerekmez. Kurulum dosyası imzasızdır ve uçtan uca denenmemiştir.

LocAI, Windows üzerinde kendi bilgisayarında çalışan Türkçe bir yapay zekâ asistanıdır. Bir belge hakkında soru sorabilir, kod yazdırabilir veya mikrofondan konuşabilirsin. Model seçimi, metin üretimi, konuşma ve belge araması cihazında yapılır. Kurulum tamamlandığında bu işlevler için internet, bulut hesabı veya ücretli API gerekmez.

[Katkı rehberi](CONTRIBUTING.md) · [Güvenlik](SECURITY.md) · [MIT](LICENSE) · [Üçüncü taraflar](THIRD_PARTY.md)

## Klonla ve çalıştır

Windows 11 x64 ve uyumlu NVIDIA sürücüsüyle aşağıdaki komutları PowerShell'de çalıştır.

~~~powershell
git clone https://github.com/EnesKaleci/LocAI.git
cd LocAI
.\LocAI.cmd
~~~

İlk açılışta GitHub Releases üzerinden yaklaşık 20,42 GB indirilir. Kurulum için 55 GB boş alan ayır. Betik dosyaları depodaki SHA-256 listesiyle doğrular ve yalnızca modelleri, Python, Node.js ve çalışma bağımlılıklarını kurar. Kesinti olursa aynı komutu yeniden çalıştır. Sonraki açılışlarda internet gerekmez. Yeni kurulum için boş bir klasöre klonla. Elle kurulan .venv geliştirme ortamı önceliklidir.

## Yazılım asistanı · M23

Sol menüden **Yazılım asistanı** ekranını aç. **Klasörü aç** ile yerel workspace dizinine ulaş. Projenin bir kopyasını buraya yerleştir veya **Yeni klasör** ile başla. Proje alanına örneğin Projem yaz ve **Tara** seçeneğini kullan.

1. Kutuları işaretleyerek en fazla beş kaynak dosyasını bağlama ekle. Dosya adına tıklayarak düzenleyiciyi aç. Yeni dosya için Projem/app.py gibi bir yol yaz ve **Aç / Yeni** düğmesini kullan.
2. Proje analizi, hata incelemesi, kod düzenleme, README veya teknik belge üretimi seç. Qwen Coder yalnızca kayıtlı içeriği görür. **Taslağa aktar** öneriyi düzenleyiciye getirir.
3. **Farkı göster** ile değişikliği incele. Önizleme beş dakika ve tek kullanım için geçerlidir. Windows onayıyla yalnızca belirtilen dosya değişir. Sürüm geçmişinden eski bir durumu seçip geri almayı da önizleyebilirsin. Dosya oluşturmayı geri almak dosyayı kaldırır.
4. **Git geçmişi** seçilen depodaki son 15 commit'i gösterir. Varsayılan dizine kurulmuş Git for Windows gerekir. Bu bağlantı salt okunurdur. Kod çalıştırılmaz ve uzak sunucuya gönderilmez.

[Çalışma alanı sınırları ve veri saklama](docs/M23.md) · İşlev testi yapılmadan yayımlandı.

## Belge araştırması · M22

**Bilgi tabanı** içinde bir ile altı belge seç ve **Seçili belgeleri araştır** düğmesine bas.

- **Anlamsal ara** yerel Qwen modeliyle sorguya ilişkili terimler ekler. Seçili metinlerde terim başlangıçlarını eşleştirir ve özgün sorguya daha yüksek ağırlık verir. Ayrı bir vektör modeli indirmez.
- **Kaynaklı yanıt**, **Özetle**, **Karşılaştır** ve **Rapor oluştur** en fazla altı metin kesitini kullanır. Karşılaştırma için en az iki belge gerekir. Konu girmeden özet veya rapor oluşturabilirsin. Numaralı kesitleri açarak iddiaları kontrol et. Model kaynak numaralarında yanılabilir ve seçilmeyen bölümlerdeki bilgileri kaçırabilir.
- **Bilgi grafiği** seçili belgeleri düğüm olarak gösterir. Her belge için en sık geçen 180 terime kadar TF-IDF ağırlığı ve kosinüs benzerliği hesaplanır. Bağlantılar ortak kelimeleri gösterir. Yüzde, doğruluk veya nedensellik ölçüsü değildir.
- **PDF indir** Windows Arial ile en fazla 12 görüntü tabanlı sayfa üretir. **Word indir** düzenlenebilir DOCX oluşturur. Grafikteki ilişkiler metin olarak aktarılır. İndirilen dosyalar şifrelenmez.

Araştırma kişisel notları kullanmaz. Dosyalar ve model bilgisayarda kalır. Ek kurulum gerekmez. İşlev testi yapılmadan yayımlandı.

## Kişisel asistan · M21

- **Ajanlar ve görevler** artık görevleri, tamamlanan adımları ve sonuçları şifreli yerel hafızada saklar. Bekleyen işler açılışta devam eder. Kesilen adım yeniden çalışır. Kaydı kaldırmak için etkin görevi iptal et, ardından sil.
- **Veri ve planlama → Takvim** altında öncelik, tekrar ve 10, 30 veya 60 dakika erken uyarı seçebilirsin. Tekrarlayan görevi tamamlamak tarihini bir sonraki geçerli güne taşır. **Bugünün planı** gecikmeyi ve önceliği puanlar, eşitlikte erken saati öne alır.
- Uyarılar için LocAI ve tarayıcı sekmesi açık kalmalıdır. Masaüstü bildirimleri isteğe bağlıdır. Arka plandaki sekmeler gecikebilir. Yeniden açılışta süresi geçen görevler hatırlatılır.
- **Kişisel hafıza → Kişisel yanıt ayarları** altında projeye özel bir üslup yaz. İsteğe bağlı öğrenme, projedeki son 80 kullanıcı mesajında en az iki kez görülen uzunluk, biçim ve örnek tercihlerini çıkarır. Öğrenmeyi kapatarak çıkarımları devreden çıkarabilirsin. **Geçmişten hatırla** ayrı bir seçimdir. Aynı projeden en fazla iki ilgili soru ve yanıtın kısa bölümlerini kullanır. Belge sohbetleri bu ek bağlamı kullanmaz.

## Ajanlar ve çevrimdışı paketler · M20

**Ajanlar ve görevler** ekranında hedefi yaz, uzmanı seç ve **Sıraya ekle** düğmesine bas. Sıfır dakika hemen başlatır. Görevler 24 saate kadar ertelenebilir. Planlama, uzman yanıtı, denetim ve son düzenleme aynı yerel motoru sırayla kullanır. Her adımın çıktısını açabilir, görevi iptal edebilir veya sonuçları silebilirsin. Ajan iznini kapatmak bekleyen ve çalışan işleri iptal eder.

Görevler yalnızca metin üretir. Model çalışırken sohbet bekleyebilir. En fazla beş etkin görev ve sonuçlarla birlikte toplam on iki kayıt tutulur. Paneli kapatınca işler sürer. Kayıtlar v2.1.0 ile kalıcıdır.

[Paket yönetimi ve çevrimdışı kurulum](docs/M20.md) · İşlev testi yapılmadan yayımlandı.

## Kontrol merkezi · M19

Sol menüden **Kontrol merkezi** seçeneğini veya üst çubuktaki nabız simgesini kullan. Kısayol **Ctrl + Shift + L**. Panel açıkken işlemci, RAM, GPU ve VRAM grafikleri yaklaşık üç saniyede bir yenilenir. Diskteki boş alan LocAI'ın kurulu olduğu sürücüye aittir. NVIDIA ölçümleri alınamazsa ilgili alanlarda çizgi görünür.

- Etkin modeli ve uykuya kalan süreyi izle. **Uyut** boştaki model motorunu kapatır. Yeni bir mesaj motoru tekrar başlatır.
- **Görev akışı** sohbet adımlarını, telefon sohbetini ve görsel işlemleri gösterir. Son sekiz işlemin türü, süresi ve durumu yalnızca bellekte tutulur. Bu listeye mesaj içeriği eklenmez.
- **Modül izinleri → Yönet** ile mevcut izin ekranını aç. Açık izin, modülün kurulu veya çalışır durumda olduğunu garanti etmez.

Ek paket, bulut hizmeti veya ücretli API gerekmez. Bu sürüm işlev testi yapılmadan yayımlandı.

## Güvenlik ve yedekleme · M18

**Yükseltme öncesi** LocAI'ı kapat ve mevcut memory klasörünü güvenli bir konuma yedekle. İlk açılışta mevcut SQLite görüntüsü Windows DPAPI ile korunur. Şifreli geçiş yedeği çözülüp özgün veriyle karşılaştırılmadan asıl dosya değiştirilmez. Dosya adı aynı kalır. Yeni biçim standart SQLite araçlarıyla veya eski LocAI sürümleriyle doğrudan açılamaz.

**Ayarlar → Güvenlik ve yedekleme** üzerinden modül izinlerini yönet, işlem geçmişini görüntüle veya elle yedek al. İzin değişiklikleri Windows onayı gerektirir. Sunucu yeni istekleri sınırlar. Tarayıcı cihaz izinlerini ayrıca yönet. Kayıtlar en son 100 modül isteğinin zaman, modül ve durum bilgisini tutar. Mesaj içeriği veya dosya adı işlem günlüğüne eklenmez.

Yedekler backups/vault içindedir. Uygulamanın açık olduğu her gün ilk kopya tutulur. Son yedi otomatik kopya korunur. Elle alınan, geçiş ve geri yükleme öncesi kopyalar otomatik silinmez. Bunlar aynı diskte olduğu için disk arızasına karşı ayrı bir fiziksel kopya gerekir.

**Geri yükleme** için LocAI'ı kapat, LocAI-Geri-Yukle.cmd dosyasını çalıştır, numarayı seç ve GERI YUKLE yazarak onayla. Mevcut hafızanın anlık yedeği alınır. Geri yükleme, izinleri de yedek tarihindeki haline getirir. Bozuk yedek veya yanlış hesap durumunda özgün veriyi silme.

**Sınırlar** · DPAPI normalde aynı bilgisayarı ve Windows kullanıcı profilini gerektirir. Windows'u sıfırlamak veya profili kaybetmek yedekleri erişilemez kılabilir. Aynı kullanıcı yetkisine sahip işlemler verilere erişebilir. Çalışma sırasında SQLite bellekte açıktır. Eski yedekler, çalışma dosyaları, ekran görüntüleri, indirilen çıktılar ve geçici dosyalar bu korumaya girmez. Tam veritabanı her yazmada yeniden korunur. Büyük arşivler daha fazla bellek ve zaman gerektirir. Bu sürüm işlev testi yapılmadan yayımlandı.

## Telefon bağlantısı · M17

Bilgisayar LocAI'ı ve modelleri çalıştırır. Telefon yalnızca tarayıcı kullanır. İnternet, mobil uygulama, harici hesap veya ücretli API gerekmez. Bilgisayar açık kalmalı. Aynı özel ağdaki kablolu bilgisayar ve Wi-Fi telefon birbirine erişebilmelidir.

1. Bilgisayarda **Telefon → Eşleştirmeyi başlat** yolunu izle. Güvendiğin ev ağının IPv4 adresini seç. VPN, misafir ağı ve sanal adaptörleri kullanma.
2. Telefonda gösterilen HTTPS adresini aç. Her oturumda Windows üzerinde geçici bir sertifika oluşturulur. Tarayıcıda sertifikanın SHA-256 parmak izini bilgisayardakiyle karşılaştır. Doğrulayamıyorsan veya değerler farklıysa bağlanma. Güvenlik kontrollerini devre dışı bırakma.
3. Sekiz haneli kodu telefonda üç dakika içinde gir. Kod tek kullanımlıktır. Beş başarısız denemeden sonra yeniden eşleştirme gerekir.
4. Mesaj yaz veya **Konuş → Durdur** ile en fazla 28 saniye kaydet. Metni kontrol edip gönder. **Sesli oku** ile yanıtı dinle. Bazı tarayıcılar yerel sertifikayla bağlantıyı, mikrofonu veya otomatik oynatmayı engelleyebilir.
5. İşin bitince **Bağlantıyı kes** düğmesini kullan. Masaüstü panelini kapatmak oturumu bitirmez. Bir telefon en fazla bir saat bağlı kalır. Telefon sayfası yenilendiğinde yeniden eşleştirmen gerekebilir.

Telefon sohbeti geçicidir. Sunucu son sekiz turu bellekte tutar. Telefon API'si kişisel notlar, proje hafızası, sohbet arşivi, kamera, ekran, dosyalar veya masaüstü komutlarına erişim sunmaz. Daha önce telefona gösterilen metin, bilgisayardan erişimi kesince telefon ekranından uzaktan silinmez.

Bağlantı kapalı başlar. Windows güvenlik duvarı izin isterse yalnızca güvendiğin özel ağ için izin ver. TCP 8443 yalnızca seçtiğin yerel adres ve alt ağ içindir. 8000 ve 8080'i paylaşma, internete port yönlendirme yapma. Cihaz yalıtımı olan ağlarda bağlantı kurulamayabilir. Bu sürüm test edilmeden yayımlandı.

## Görsel stüdyo · M16

Sol menüde **Görsel stüdyo** bölümünü aç. Kare, yatay veya dikey boyut seç, bir tarif yaz ve **Görsel üret** düğmesine bas. İngilizce tarifler genellikle daha iyi sonuç verir. Örnek: *A mountain village at sunrise, watercolor, soft light*. Üretim ayarlarında adım sayısı, tohum ve istenmeyen özellikleri belirleyebilirsin. −1 rastgele tohum seçer.

**Görsel aç** ile kendi PNG, JPEG veya WebP dosyanı seç. Parlaklık, kontrast, doygunluk, döndürme ve aynalama tarayıcıda uygulanır. Tarif yazıp **Tarifle yeniden işle** düğmesine basarsan model önizlemeyi seçilen orana ortadan kırpar. Düşük değişim değeri kaynağı daha çok korur. Son üretimden bir adım geri dönebilirsin. Çıktıyı kapatmadan önce **PNG indir** ile kaydet.

Yerel motor Stable Diffusion 1.5 FP16 ve stable-diffusion.cpp Vulkan kullanır. Vulkan destekli sürücü gerekir. Sohbet modeli üretim sırasında bellekten çıkar. Tarif ve görseller geçici dosyalarda işlenir, işlem sonunda normal koşullarda temizlenir. Sohbet geçmişine eklenmez. İlk kurulumdan sonra API anahtarı veya internet gerekmez. Bu sürüm işlev testi yapılmadan yayımlandı.

Eski klonda uygulamayı kapat, git pull --ff-only çalıştır ve LocAI.cmd ile aç. Ek indirme yaklaşık 2,17 GB. Çevrimdışı kurulum için [v1.6.0](https://github.com/EnesKaleci/LocAI/releases/tag/v1.6.0) içindeki 12 numaralı parçayı diğer kurulum parçalarının yanına koy. Modelin kullanımı [CreativeML Open RAIL-M](docs/licenses/CreativeML-OpenRAIL-M.txt) ve Ek A kısıtlarına tabidir.

## Veri ve planlama · M15

Sol menüden **Veri ve planlama** bölümünü aç. Başlıklı XLSX veya CSV seç. Excel sayfasını, etiket ve değer sütunlarını, sayı biçimini ve grafik türünü belirle. Toplam, ortalama, medyan, minimum ve maksimum tüm sayısal satırlardan hesaplanır. Grafik ilk 24 sayıyı gösterir. Sohbet taslağına aktarılan özeti göndermeden önce incele. Gönderilen mesajlar geçmişte saklanır.

8 MB, 10.000 veri satırı, 100 sütun ve 150.000 hücre sınırı vardır. Şifreli dosyalar, XLS ve makrolar desteklenmez. Formüller çalıştırılmaz. Kayıtlı sonuçlar eski olabilir. Excel tarihleri seri numarası olarak görülebilir. CSV için UTF-8 veya Windows-1254 kullan.

**Takvim ve görevler** sekmesinde bir gün seç, görev adı ve saat gir. Görev adına tıklayarak düzenle. Görevler yerel SQLite veritabanında saklanır. Hatırlatma yalnızca LocAI sekmesi açıkken uygulama içinde görünür. Bilgisayarı uyandırmaz. Bu sürüm test edilmeden yayımlandı.

## Kişisel hafıza · M14

Kişisel hafıza panelinde proje adı ve 600 karaktere kadar bir not kaydet. Proje değiştirmek yeni sohbet açar. Proje notu yalnızca seçili alanda, kişisel notlar ise tüm alanlarda geçerlidir. Projeyi kaldırmak notunu siler ve sohbetlerini Genel alanına taşır.

**Geçmişten hatırla** başlangıçta kapalıdır. Açıldığında sekme yenilenene veya seçenek kapatılana kadar aynı alandaki son 1.500 sohbet turunda anahtar sözcük arar. Başka sohbetlerden en fazla iki kullanıcı mesajı alıntısı modele eklenir. Belge sorgularında bu bağlam kullanılmaz. Arama bölümünde soru ve cevapları bulup sohbeti açabilirsin.

**Tüm sohbetlerden tercih öner** tüm alanlardaki son 200 kısa soruda belirli ifadeleri arar. Öneriye tıklamak taslak oluşturur. Yalnızca Not ekle ile kaydedilir. Şifre ve özel bilgi kaydetme. Bu sürüm test edilmeden yayımlandı.

## Dosyalar ve görevler · M13

**Bilgisayar → Dosyalar ve görevler** panelinde LocAI kurulumundaki `workspace` klasörünü yönet. İlk onaylanan işlemde klasör oluşturulur. Sohbet yanıtlarının altındaki **Belgeye aktar** düğmesi içeriği düzenlenebilir bir taslağa kopyalar. TXT, Markdown veya DOCX uzantısı seç. DOCX'e metin aktarılır, Markdown biçimlendirmesi dönüştürülmez.

1. Klasör oluştur seçeneğiyle `Ders` yaz ve **Adım ekle** düğmesine bas.
2. Belge oluştur seçeneğiyle `Ders/Özet.docx` yolunu ve metni gir. Adımı ekle.
3. Sırayı gözden geçir, **Windows onayına gönder** düğmesine bas. Reddedersen hiçbir dosya yazılmaz.

Yazılı komutlar paneli doldurur. Örnekler

~~~text
klasör oluştur: Ders
belge oluştur: Ders/Not.txt | Bugün çalışılacak konular
dosya kopyala: Ders/Not.txt | Ders/Yedek.txt
dosya taşı: Ders/Yedek.txt | Ders/Arşiv.txt
~~~

En fazla beş adım çalışır. Hata olursa önceki adımlar kalır. Kopyalama sınırı 10 MB, belge sınırı 32.000 karakterdir. Klasör dışına çıkma, dosya silme, mevcut dosyayı ezme ve sesle dosya işlemi desteklenmez. Çalışma klasöründeki dosyalar şifrelenmez ve Git'e eklenmez. Dosya adlarını görüntülerken de yalnızca güvendiğin bilgisayarı kullan.

## Görsel ve görev yönetimi

**Görsel** düğmesinden fotoğraf seç, kameradan kare al veya bir ekran paylaş. Önizlemeyi kontrol ettikten sonra **Analiz et** düğmesine bas. OCR için **Metni oku** seçeneğini kullan. Görüntü ve sonuç geçmişe kaydedilmez. Ekrandan tek kare alınır. Kamera, kare alındığında veya en geç 60 saniyede kapanır. Küçük yazılar ve sayılar hatalı okunabilir.

Otomatik modda “12 çarpı 8 hesapla, ardından Python kodunu yaz” gibi bir istek iki modele sırayla iletilebilir. Sıralama kurallara dayanır. POST /chat/plan ile modeli çalıştırmadan görevleri önizleyebilirsin. Bu özellik komut çalıştırmaz.

## Güncelleme ve çevrimdışı kurulum

Git ile kurduysan LocAI'ı durdur, git pull --ff-only çalıştır ve LocAI.cmd dosyasını aç. Mevcut temel paket korunur. Yalnızca yeni görsel modelleri için yaklaşık 2,28 GB indirilir.

Çevrimdışı kurulum için güncel kaynak kodu ve üç sürümün numaralı parçalarını taşı. [v1.1.0](https://github.com/EnesKaleci/LocAI/releases/tag/v1.1.0) altındaki 40 ZIP parçasını ve [v1.2.0](https://github.com/EnesKaleci/LocAI/releases/tag/v1.2.0) altındaki 13 görsel analiz parçasını, ayrıca v1.6.0 içindeki 12 stüdyo parçasını aynı klasöre koy. Kaynak kodu klasöründe aşağıdaki komutu çalıştır. Ardından LocAI.cmd ile başlat ve LocAI-Kapat.cmd ile kapat.

~~~powershell
.\tools\Setup-LocAI.ps1 -OfflineFolder D:\LocAI-parts
~~~

Referans sistem Windows 11 x64, 16 GB RAM ve RTX 3060 Ti 8 GB. Paket CUDA 13.5 uyumlu NVIDIA sürücüsü gerektirir.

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

Yerel API kimlik doğrulaması kullanmaz. 8000 ve 8080 portlarını ağ veya internete açma. Yeni kurulumun `memory/locai.sqlite3` dosyası Windows DPAPI ile korunur. Yedek almadan önce uygulamayı durdur. Sohbet, belge metni, kişisel not, ekran görüntüsü, günlük ve eski yedekler dağıtıma dahil edilmez. Yanıtları ve kodu kullanmadan önce denetle.

Otonom ajanlar gelecek için değerlendirilen özelliklerdir. Üçüncü taraf modellerin kendi koşulları geçerlidir. DFKI eğitim verisi ticari olmayan kullanım şartı taşır. [Kaynaklar ve lisans bilgileri](README.en.md#components-and-terms).
