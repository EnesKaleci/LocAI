# LocAI

[English](README.en.md) · [Sürüm notları](https://github.com/EnesKaleci/LocAI/releases/tag/v2.3.1)

LocAI’ı kendi bilgisayarımda çalışan, Türkçe konuşabildiğim bir asistan istediğim için geliştirdim. Örneğin bir PDF hakkında soru sormak için dosyayı başka bir yere yüklemem gerekmiyor. Zamanla sesli sohbet, takvim ve kod editörü de eklendi.

Modeller bilgisayarında çalışıyor. Hesap açmana, API anahtarı almana ya da aylık ücret ödemene gerek yok.

## [Windows için LocAI’ı indir](https://github.com/EnesKaleci/LocAI/releases/download/v2.3.1/LocAI-Kur.exe)

İndirdiğin **LocAI-Kur.exe** dosyasını açıp **Kurulumu başlat** düğmesine bas. İlk kurulumda modeller de indirildiği için bu kısım biraz uzun sürebilir. Bağlantın kesilirse **Tekrar dene** ile devam edebilirsin.

- İlk kurulumda yaklaşık **20,42 GB** veri indirilir. Kurulum sırasında dosyalar açılacağı için diskte 55 GB boş yer bırak.
- Ben Windows 11, 16 GB RAM ve RTX 3060 Ti (8 GB) kullanıyorum. Bu paket CUDA 13.5 uyumlu NVIDIA sürücüsü gerektiriyor.
- v2.3.0 kurulum dosyasını kullandıysan önce **LocAI Kapat** kısayoluyla uygulamayı durdur. Yeni kurulum dosyası modelleri tekrar indirmeden formül desteğini ekler. Kurulum dosyası imzasız ve baştan sona denenmedi. Windows uyarı gösterebilir.

Kurulumdan sonra masaüstündeki **LocAI** ile açıp **LocAI Kapat** ile durdurabilirsin. Tarayıcı sekmesini kapattığında uygulama arka planda kalır. Model 15 dakika kullanılmazsa bellekten çıkar, sonraki mesajında tekrar yüklenir.

İnterneti olmayan bir bilgisayara kuracaksan [USB ile kurulum rehberine](docs/M20.md) bak.

## Formüller

Sohbette satır içinde $x^2$ veya ayrı satırda $$x^2$$ yazabilirsin. LocAI formülleri hem bilgisayarda hem telefonda çevrimdışı gösterir.

## İlk açtığında

**Bir belgeyle başla.** Bilgi tabanına iki farklı fiyat teklifi ekle. İkisini de seçip **Seçili belgeleri araştır** bölümünde “Teslim süresi ve garanti koşulları nerede farklı?” diye sor. Yanıtın altındaki numaralı bölümleri açıp hangi cümleye dayandığını kontrol edebilirsin. LocAI belgenin seçilen kısımlarını okuduğu için önemli bir ayrıntıyı kaçırabilir.

**Yazmak istemiyorsan mikrofonu aç.** Konuşmaya ara verdiğinde LocAI sorunu gönderir. Cevabı sesli dinleyebilir, ardından konuşmaya devam edebilirsin. Bitirdiğinde Esc’ye bas.

**Kod üzerinde çalışıyorsan** projenin bir kopyasını çalışma klasörüne koy. Yazılım asistanında ilgili dosyaları işaretleyip “Bu fonksiyona boş bir liste gelirse ne olur?” diye sor. Öneriyi dosyana uygulamadan önce değişen satırları görebilirsin. Kaydetmek için Windows’ta ayrıca onay vermen gerekir.

## Diğer özellikler

- [Takvim ve kişisel hafıza](docs/M21.md) ile tekrar eden işler ekleyebilir, her proje için farklı bir yanıt biçimi seçebilirsin. Hatırlatmalar için sekmenin açık kalması gerekiyor.
- [Belge araştırması](docs/M22.md) ile karşılaştırma yapabilir ve sonuçları Word veya PDF olarak indirebilirsin.
- [Görsel stüdyoda](docs/M16.md) resim üretebilir, [görüntü analiziyle](docs/M12.md) bir ekran görüntüsünü inceleyebilirsin.
- [Telefonunu](docs/M17.md) aynı yerel ağdaki bilgisayara bağlayabilirsin. Telefondaki sohbet ayrı tutulur.
- [Kontrol merkezinde](docs/M19.md) hangi modelin çalıştığını ve ne kadar bellek kullandığını görebilirsin. Kısayolu **Ctrl + Shift + L**.

## Dosyalarım nerede?

Sohbetler ve notlar Windows hesabına bağlı olarak şifrelenir ve `memory/locai.sqlite3` içinde saklanır. Çalışma klasöründeki dosyalar ve dışa aktardığın raporlar bu korumanın dışında kalır. [Yedekleme ve geri yükleme](docs/M18.md) adımlarını bilgisayarını değiştirmeden önce gözden geçir.

Yerel API parola sormaz. 8000 ve 8080 numaralı portları ağa açma. Telefonla bağlanmak için uygulamadaki eşleştirmeyi kullan.

## Projeye katkıda bulunmak istersen

Kaynak koddan çalıştırmak için PowerShell’de şu üç komut yeterli.

~~~powershell
git clone https://github.com/EnesKaleci/LocAI.git
cd LocAI
.\LocAI.cmd
~~~

İlk çalıştırmada eksik paketler indirilir. Güncellemek için uygulamayı durdur, proje klasöründe `git pull --ff-only` çalıştır ve LocAI’ı yeniden aç.

[Katkı rehberi](CONTRIBUTING.md) · [Geliştirme ortamı ve API örnekleri](README.en.md#development) · [Yazılım asistanının sınırları](docs/M23.md) · [Güvenlik](SECURITY.md)

LocAI’ın kendi kodu [MIT lisanslı](LICENSE). Model ve ses dosyalarının ayrı kullanım koşulları var. Ticari kullanım düşünüyorsan özellikle DFKI ses verisiyle ilgili [lisans notlarını](THIRD_PARTY.md) oku.
