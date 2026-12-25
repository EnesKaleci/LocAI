# LocAI'a katkı · Contributing

## Türkçe

1. Depoyu çatalla ve [kurulum adımlarını](README.en.md#development) izle. Kendi sohbetlerini içermeyen ayrı bir deneme klasörü kullan.
2. Önemli tasarım değişiklikleri için önce bir Issue aç. Sorunu, beklenen sonucu ve örnek bir Türkçe girdiyi yaz.
3. main üzerinden kısa ömürlü bir dal aç. Her değişikliği küçük tut. Yeni yönlendirme kuralı için hem eşleşen hem de eşleşmemesi gereken bir örnek ekle.
4. Aşağıdaki ilgili testleri çalıştır. Pull request içinde test sonuçlarını, sınırları ve kullanıcıya görünen değişiklikleri belirt. İki dildeki kılavuzu güncelle.
5. Model ağırlıklarını, yerel kayıtları, hata günlüklerini, erişim anahtarlarını ve kendi bilgisayarındaki yolları commit etme. Yeni ağ erişimleri ve bilgisayar eylemleri için önce tasarım tartışması aç.

## English

Fork the project, branch from main and use a disposable test directory. Open an issue before changing architecture or adding network access or desktop actions. Include a minimal reproduction with synthetic data. Keep changes focused, add positive and negative tests and update both guides. Describe what you tested and what remains unverified. Never commit runtime files, weights, credentials, logs or real user data.

### Tests · Testler

```powershell
# Fast checks, no model required
.\.venv\Scripts\python.exe -m unittest tests.test_routing tests.test_storage tests.test_lifecycle
# Integration checks with LocAI running in a fresh test instance
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe tools\check_110.py
Set-Location frontend
node test-110.cjs
node test-voice.cjs
node test-voice-command.cjs
node test-automation.cjs
```

Browser checks require Chrome and Playwright. Use mocks for power and desktop actions. Never run field tests against a production instance. Good first contributions include Turkish routing examples, keyboard navigation, parser fixtures and translations.

Katkıların projenin MIT lisansı kapsamında sunulur. By submitting original code, you agree to license it under the project's MIT license.

## Milestones · Aşamalar

Her aşamada testleri çalıştır, kişisel veri kontrolü yap, iki dilde belgeleri güncelle ve GitHub sürümünü doğrula. Sonraki aşamaya proje sahibinin onayıyla geç.

For each milestone, test the change, check for private data, update both guides and verify the published release. Start the next milestone after owner approval. Test the file dialog with node test-workspace.cjs in frontend. The test mocks operating system approval and write requests.
