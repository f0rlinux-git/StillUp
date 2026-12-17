## English

### What's New in StillUp v0.2.1

- **Bufferbloat Re-Run Download Bug Fix:** Consecutive back-to-back Bufferbloat runs no longer fail on download due to single-CDN rate limiting (`HTTP 429/403/503`). StillUp now uses a 6-CDN download pool (CacheFly, OVH Proof, Hetzner FSN1/NBG1/HEL1, Cloudflare Speed) and a multi-endpoint upload pool with `Retry-After`-aware cooldowns and instant worker failover.
- **Waveform-Aligned Bufferbloat Diagnostics:** Updated grading thresholds (`<5ms A+`, `<30ms A`, `<60ms B`, `<200ms C`, `<400ms D`, `>=400ms F`), duration presets (`5s`, `10s`, `15s`, `20s`), 1.0s inter-phase drain, Median and P95 latency stats, active CDN server pills, a 4-category Real-World Readiness strip (`Web Browsing`, `Video Calls`, `4K Streaming`, `Low-Latency Gaming`), and a 1-line SQM recommendation verdict.
- **Stop Button CSS Fix:** Added `[hidden] { display: none !important; }` in `styles.css` so inactive Stop buttons stay hidden next to Start buttons across all diagnostic tools.
- **Clean UTF-8 Release Notes:** Fixed GitHub release workflow encoding with `shell: pwsh` and removed the redundant manual SHA-256 text block (GitHub natively displays SHA-256 digests in the Assets table below).

### Windows Installation
1. Download `StillUp-Windows.zip` or `StillUp-Windows.rar` below.
2. Extract the `StillUp` folder and double-click `StillUp.exe` to launch the local UI.
3. If Windows SmartScreen appears on this unsigned build, click **More info -> Run anyway**.

---

## Türkçe

### StillUp v0.2.1 Yenilikleri

- **Bufferbloat Ardışık Test İndirme Hatası Düzeltmesi:** Art arda çalıştırılan Bufferbloat testlerinde tek CDN hız sınırı (`HTTP 429/403/503`) nedeniyle indirme aşamasının düşmesi sorunu giderildi. StillUp artık 6 CDN'li indirme havuzu (CacheFly, OVH Proof, Hetzner FSN1/NBG1/HEL1, Cloudflare Speed) ve `Retry-After` destekli anlık sunucu devriyle çalışır.
- **Waveform Uyumlu Bufferbloat Tanılaması:** Derecelendirme eşikleri (`<5ms A+`, `<30ms A`, `<60ms B`, `<200ms C`, `<400ms D`, `>=400ms F`), süre seçenekleri (`5s`, `10s`, `15s`, `20s`), 1.0 sn aşamalar arası bekleme, Medyan ve P95 gecikme istatistikleri, aktif CDN sunucu etiketleri, 4 kategorili Gerçek Dünya Hazırlık şeridi (`Web Gezinme`, `Görüntülü Görüşme`, `4K Yayın`, `Düşük Gecikmeli Oyun`) ve tek satırlık SQM öneri özeti eklendi.
- **Durdur Düğmesi Arayüz Düzeltmesi:** `styles.css` dosyasına `[hidden] { display: none !important; }` kuralı eklenerek tüm tanılama araçlarında pasif Durdur düğmelerinin Başlat düğmelerinin yanında görünmesi düzeltildi.
- **Temiz UTF-8 Sürüm Notları:** GitHub sürüm iş akışında `shell: pwsh` ile Türkçe karakter kodlaması düzeltildi ve aşağıdaki Assets tablosunda GitHub tarafından yerel olarak gösterilen SHA-256 özetleri için gereksiz manuel metin bloğu kaldırıldı.

### Windows Kurulumu
1. Aşağıdan `StillUp-Windows.zip` veya `StillUp-Windows.rar` dosyasını indirin.
2. `StillUp` klasörünü çıkartın ve yerel arayüzü açmak için `StillUp.exe` dosyasına çift tıklayın.
3. İmzasız derleme nedeniyle Windows SmartScreen uyarısı çıkarsa **Ek bilgi -> Yine de çalıştır** seçeneğini kullanın.
