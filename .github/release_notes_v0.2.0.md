## English

### What's New in StillUp v0.2.0

- **Saved Targets (IP Notebook):** Save frequently tested IPs and hostnames with labels, categories (`general`, `gaming`, `work`, `dns`, `isp`), and pins. Manage them from the UI or via `stillup targets list|add|remove`, and load them directly into Ping, Traceroute, MTR, and Route Plotter.
- **Unlimited-Hop Traceroute:** Pass `max_hops=0` in the UI, API, or CLI (`stillup traceroute 8.8.8.8 --max-hops 0`) to trace up to TTL 255 with automatic stop at destination or consecutive timeouts.
- **PingPlotter 5-Style Route Plotter:** Multi-tab continuous route tracing with inline latency/jitter bars, a synchronized timeline graph, smart loss vs. ICMP rate-limit analysis, RDAP ASN/org lookup, hop annotations, and PNG/CSV export.
- **Windows Packaging:** Standalone `StillUp.exe` packaged inside the `StillUp/` folder in both `StillUp-Windows.zip` and `StillUp-Windows.rar`.

### Windows Installation
1. Download `StillUp-Windows.zip` or `StillUp-Windows.rar` below.
2. Extract the `StillUp` folder and double-click `StillUp.exe` to launch the local UI.
3. If Windows SmartScreen appears on this unsigned build, click **More info -> Run anyway**.

---

## Türkçe

### StillUp v0.2.0 Yenilikleri

- **Kayıtlı Hedefler (IP Defteri):** Sık test ettiğiniz IP ve alan adlarını etiket, kategori (`general`, `gaming`, `work`, `dns`, `isp`) ve sabitleme desteğiyle kaydedin. Arayüzden veya `stillup targets list|add|remove` komutlarıyla yönetip doğrudan Ping, Traceroute, MTR ve Rota Çizici içine aktarın.
- **Sınırsız Hop Destekli Traceroute:** Arayüzde, API'de veya terminalde (`stillup traceroute 8.8.8.8 --max-hops 0`) `max_hops=0` kullanarak TTL 255'e kadar otomatik durmalı sınırsız traceroute çalıştırın.
- **PingPlotter 5 Tarzı Rota Çizici:** Çoklu sekme desteği, hop tablosunda satır içi gecikme/jitter çubukları, senkronize zaman çizelgesi grafiği, akıllı kayıp/ICMP hız sınırı analizi, RDAP ASN/kurum sorgusu, hop notları ve PNG/CSV dışa aktarımı.
- **Windows Paketi:** Bağımsız `StillUp.exe`, `StillUp/` klasörü içinde hem `StillUp-Windows.zip` hem de `StillUp-Windows.rar` olarak sunulur.

### Windows Kurulumu
1. Aşağıdan `StillUp-Windows.zip` veya `StillUp-Windows.rar` dosyasını indirin.
2. `StillUp` klasörünü çıkartın ve yerel arayüzü açmak için `StillUp.exe` dosyasına çift tıklayın.
3. İmzasız derleme nedeniyle Windows SmartScreen uyarısı çıkarsa **Ek bilgi -> Yine de çalıştır** seçeneğini kullanın.
