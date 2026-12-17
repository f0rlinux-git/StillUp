# Changelog

All notable changes to **StillUp** are documented in this file.

---

## [v0.2.0] - 2026-12-17

### English
- **Saved Targets (IP Notebook):**
  - Persistent SQLite-backed `saved_targets` store with label, category (`general`, `gaming`, `work`, `dns`, `isp`), pin, and last-used tracking.
  - Added `stillup targets list|add|remove` CLI commands, REST API endpoints (`/api/targets`), and UI management drawer with quick-select into Ping, Traceroute, MTR, and Route Plotter.
- **Unlimited-Hop Traceroute:**
  - Support `max_hops=0` in CLI (`stillup traceroute <host> --max-hops 0`), diagnostics API, and UI to trace up to TTL 255 with automatic destination/consecutive-timeout stop.
- **PingPlotter 5-Style Route Plotter:**
  - Multi-tab continuous route plotter in the web UI with per-tab session state.
  - Inline latency/jitter/loss bars in the hop table and a synchronized interactive timeline graph.
  - Smart loss analysis distinguishing intermediate ICMP rate-limiting from downstream packet loss.
  - RDAP ASN/organization enrichment, per-hop user annotations, and PNG/CSV export.
- **Release Automation:**
  - Added GitHub Actions release workflow (`.github/workflows/release.yml`) to test, build Windows `.exe` packages (`.zip` and `.rar`), compute SHA-256 checksums, and publish tagged releases automatically.

### Türkçe
- **Kayıtlı Hedefler (IP Defteri):**
  - Etiket, kategori (`general`, `gaming`, `work`, `dns`, `isp`), sabitleme ve son kullanım takibi sunan SQLite tabanlı kalıcı hedef defteri eklendi.
  - `stillup targets list|add|remove` CLI komutları, `/api/targets` REST uç noktaları ve Ping, Traceroute, MTR ve Rota Çizici ile hızlı seçim sağlayan arayüz paneli eklendi.
- **Sınırsız Hop Destekli Traceroute:**
  - CLI (`stillup traceroute <host> --max-hops 0`), API ve arayüzde `max_hops=0` desteğiyle TTL 255'e kadar otomatik durmalı sınırsız traceroute eklendi.
- **PingPlotter 5 Tarzı Rota Çizici:**
  - Çoklu sekme destekli sürekli rota izleme ve her sekme için bağımsız oturum yönetimi eklendi.
  - Hop tablosunda satır içi gecikme/jitter/kayıp çubukları ve senkronize etkileşimli zaman çizelgesi grafiği eklendi.
  - Ara yönlendirici ICMP hız sınırlaması ile gerçek paket kaybını ayırt eden akıllı kayıp analizi eklendi.
  - RDAP ASN/kurum sorgusu, hop bazlı kullanıcı notları ve PNG/CSV dışa aktarımı eklendi.
- **Sürüm Otomasyonu:**
  - Etiketli sürümlerde testleri çalıştıran, Windows `.exe` paketlerini (`.zip` ve `.rar`) derleyen, SHA-256 özetlerini hesaplayan ve GitHub Release yayınlayan `.github/workflows/release.yml` iş akışı eklendi.

---

## [v0.1.0] - 2026-12-16

### English
- Initial release of StillUp: background internet stability monitor with SQLite storage, gateway/ISP/DNS fault classification, local web UI (`stillup ui`), `ping`/`traceroute`/`mtr`/`bufferbloat` diagnostics, active apps bandwidth monitor, 7x24 heatmap, SLA tracking, desktop/webhook alerts, and Windows standalone `.exe` packaging.

### Türkçe
- StillUp ilk sürümü: SQLite kayıtlı arka plan bağlantı izleyici, ağ geçidi/İSS/DNS arıza ayrımı, yerel canlı web arayüzü (`stillup ui`), `ping`/`traceroute`/`mtr`/`bufferbloat` testleri, aktif uygulama bant genişliği görünümü, 7x24 yoğunluk ısı haritası, SLA takibi, masaüstü/webhook uyarıları ve Windows bağımsız `.exe` paketlemesi.
