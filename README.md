# StillUp

[English](#english) · [Türkçe](#türkçe)

![StillUp Stability & Outage Report](docs/assets/demo_report.png)

---

## English

When your connection drops or lags during a call, it's hard to tell whether your Wi-Fi/router flaked out, DNS stopped resolving, or your ISP actually dropped packets—and even harder to prove it to support later.

**StillUp** is a lightweight, privacy-first background monitor that tracks latency, jitter, packet loss, and outages in SQLite (WAL mode), gives you a live local web/desktop console (`stillup ui`), and generates dark-themed reports and printable ISP evidence packs.

### What It Does

- **Dual-Layer + DNS Fault Detection:** Probes your auto-detected local gateway, public anycast targets (`1.1.1.1`, `8.8.8.8`), and UDP/53 DNS resolvers at the same time to classify each check:
  - `OK` — gateway, public targets, and DNS are healthy.
  - `DEGRADED` — reachable, but latency or packet loss is over your threshold.
  - `DNS_OUTAGE` — gateway and public IPs respond, but DNS queries fail.
  - `ISP_OUTAGE` — gateway is up, public targets are unreachable.
  - `LOCAL_OUTAGE` — both gateway and public targets are unreachable (Wi-Fi, cable, or router issue).
- **Live Web & Desktop Console (`stillup ui`):** Single-window local dashboard with live latency, jitter/loss, and bandwidth charts, real-time logs, interactive diagnostics, EN/TR language toggle, and a `Ctrl+K` command palette.
- **Interactive Diagnostics:** Run `ping`, `traceroute`, `mtr`, and `bufferbloat` (idle vs. loaded latency with A+ to F grading) from the CLI or inside the UI.
- **Active Apps & Live Bandwidth:** See which processes currently hold active network connections alongside live upload/download throughput (`stillup apps` or UI).
- **7×24 Congestion Heatmap & SLA Tracking:** Spot recurring evening slowdowns across the last 7 days and track uptime against your SLA target (default `99.5%`).
- **OLED Dark Reports & ISP Evidence Pack:** Export `#0F172A` high-DPI PNG charts (with P95/P99 latency, jitter, and packet loss), Markdown, standalone HTML, CSVs, and print/PDF-ready ISP Evidence Packs in English and Turkish.
- **Alerts & Auto-Diagnostics:** Desktop notifications, optional Web Audio chimes, quiet hours, jitter alerts, and `generic` / `discord` / `telegram` webhooks. Automatically captures a 10-hop traceroute and top-10 active apps snapshot when an incident starts.
- **Privacy by Default:** Never queries, logs, or sends your public IP, plaintext SSID, BSSID, or raw MAC address. Network profiles are stored as a 12-character SHA-256 hash (`interface_type|gateway_ip`). Uses unprivileged async `icmplib` with automatic TCP/443 (and gateway RST) fallback.
- **SQLite WAL & Maintenance:** Uses `PRAGMA journal_mode=WAL`, recovers unclosed incidents after unexpected shutdowns, and supports live DB stats, `VACUUM`, and `.db` backups from the UI.

### Installation

#### Option 1: Windows Package (No Python Required)

Download the packaged `StillUp` folder from the [Latest Release](https://github.com/f0rlinux-git/StillUp/releases/latest) ([`StillUp-Windows.rar`](https://github.com/f0rlinux-git/StillUp/releases/latest/download/StillUp-Windows.rar) · [`StillUp-Windows.zip`](https://github.com/f0rlinux-git/StillUp/releases/latest/download/StillUp-Windows.zip)).

- Extract the `StillUp` folder, open it, and double-click `StillUp.exe` to launch the live UI.
- Keeping it in its own folder ensures `config.yaml`, `data/stillup.db`, and `reports/` stay neatly inside `StillUp/` instead of cluttering Downloads or Desktop.
- You can also run CLI commands from PowerShell inside that folder (`.\StillUp.exe report --demo`, `.\StillUp.exe ping 1.1.1.1`).
- *Note:* Because this is an unsigned open-source build, Windows SmartScreen may ask before running—click **More info → Run anyway**, or build it yourself from source with `.\scripts\build_exe.ps1`.

#### Option 2: Install from Source (Python 3.11+)

```bash
git clone https://github.com/f0rlinux-git/stillup.git
cd stillup

python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -e .
```

For the optional system tray icon (`--tray`):

```bash
pip install -e ".[tray]"
```

### Quick Start

**1. Launch the Live UI**

```bash
stillup ui

# Useful flags:
stillup ui --no-autostart               # Open UI without starting probing yet
stillup ui --no-open-window --port 8765 # Run local server only
stillup ui --tray                       # Include system tray icon
```

**2. Preview a 24h Report Right Away (Demo Data)**

```bash
stillup report --demo
```

**3. Background Monitoring & Terminal Views**

```bash
stillup start                  # Run monitor in background/terminal
stillup start --interval 5     # Override probe interval (seconds)
stillup start --tray           # Include system tray icon

stillup status                 # Live terminal status dashboard
stillup apps                   # Live active connections & throughput
stillup apps --once --all      # Single snapshot including listening sockets
```

**4. Reports & CSV Exports**

```bash
stillup report --last 24h      # Generate PNG + Markdown + HTML bundle
stillup report --last 7d

stillup export --format csv --last 24h --type measurements
stillup export --format csv --last 7d --type incidents
```

**5. Diagnostics**

```bash
stillup ping 1.1.1.1 --count 8
stillup traceroute 8.8.8.8 --max-hops 20
stillup mtr 1.1.1.1 --cycles 5 --max-hops 20
stillup bufferbloat --target 1.1.1.1 --duration 10
```

### Configuration (`config.yaml`)

If `config.yaml` doesn't exist, StillUp creates one with these defaults:

```yaml
probe_interval_sec: 5
packets_per_probe: 3
timeout_sec: 2.0

public_targets:
  - "1.1.1.1"
  - "8.8.8.8"

dns_targets:
  - "1.1.1.1"
  - "8.8.8.8"
dns_query_domain: "example.com"

gateway: "auto"

thresholds:
  high_latency_ms: 100.0
  packet_loss_pct: 5.0
  outage_consecutive_failures: 3
  recovery_consecutive_successes: 2

alerts:
  desktop_notifications: true
  sound_enabled: false
  webhook_url: ""
  webhook_format: "generic"
  jitter_alert_ms: 30.0
  quiet_hours_start: ""
  quiet_hours_end: ""

db_path: "data/stillup.db"
reports_dir: "reports"
scheduled_report_interval_hours: 24
retention_days: 90
sla_target_pct: 99.5
```

### Running as a Background Service

**Windows (Scheduled Task)**

```powershell
.\scripts\install_windows.ps1            # Headless monitor at logon
.\scripts\install_windows.ps1 -WithTray  # With system tray icon
.\scripts\install_windows.ps1 -Uninstall # Remove scheduled task
```

**Linux (`systemd` User Service)**

```bash
mkdir -p ~/.config/systemd/user
cp scripts/stillup.service ~/.config/systemd/user/stillup.service
# Edit WorkingDirectory and ExecStart in ~/.config/systemd/user/stillup.service if needed
systemctl --user daemon-reload
systemctl --user enable --now stillup.service
journalctl --user -u stillup.service -f
```

### Standalone Windows `.exe` Build

Build `dist\StillUp\` (containing `StillUp.exe` + `config.yaml`) and ready-to-share `.zip` / `.rar` archives with PyInstaller:

```powershell
.\scripts\build_exe.ps1
```

### Development & Tests

```bash
pip install -e ".[dev,tray]"
pytest -v
```

### License

MIT License — Copyright (c) 2026 [f0rlinux](https://github.com/f0rlinux-git). See [LICENSE](LICENSE).

---

## Türkçe

İnternet kesildiğinde veya toplantıda ses takıldığında sorunun Wi-Fi/modemden mi, DNS'ten mi yoksa İSS (ISS/ISP) tarafından mı kaynaklandığını anlamak—ve bunu sonradan müşteri hizmetlerine kanıtlamak—genelde zordur.

**StillUp**, gecikme (latency), jitter, paket kaybı ve kesintileri SQLite (WAL modu) içine kaydeden, gizlilik odaklı, hafif bir bağlantı takip aracıdır. Yerel canlı web/masaüstü arayüzü (`stillup ui`) sunar, koyu temalı raporlar ve yazdırılabilir İSS Kanıt Paketleri üretir.

### Özellikler

- **Çift Katmanlı + DNS Arıza Tespiti:** Otomatik algılanan yerel ağ geçidini (gateway), genel hedefleri (`1.1.1.1`, `8.8.8.8`) ve UDP/53 DNS sunucularını aynı anda yoklayarak durumu sınıflandırır:
  - `OK` — ağ geçidi, dış hedefler ve DNS sağlıklı.
  - `DEGRADED` — bağlantı var ama gecikme veya paket kaybı belirlenen eşiğin üzerinde.
  - `DNS_OUTAGE` — ağ geçidi ve dış IP'ler yanıt veriyor ama DNS çözümlemesi başarısız.
  - `ISP_OUTAGE` — yerel ağ geçidine ulaşılıyor, dış hedeflere ulaşılamıyor.
  - `LOCAL_OUTAGE` — hem ağ geçidi hem dış hedefler erişilemez (Wi-Fi, kablo veya modem kaynaklı).
- **Canlı Web ve Masaüstü Arayüzü (`stillup ui`):** Canlı gecikme, jitter/kayıp ve bant genişliği grafikleri, anlık log akışı, etkileşimli tanılama araçları, TR/EN dil desteği ve `Ctrl+K` komut paleti tek pencerede.
- **Etkileşimli Tanılama:** `ping`, `traceroute`, `mtr` ve `bufferbloat` (boşta vs. yük altında gecikme ve A+..F puanlama) testlerini hem terminalden hem arayüzden çalıştırabilirsiniz.
- **Aktif Uygulamalar ve Canlı Bant Genişliği:** Hangi uygulamaların aktif internet bağlantısı kullandığını anlık indirme/yükleme hızıyla birlikte izleyin (`stillup apps` veya arayüz).
- **7×24 Yoğunluk Isı Haritası ve SLA Takibi:** Son 7 günün saatlik gecikme/kayıp yoğunluğunu görün ve SLA hedefinize (varsayılan `%99.5`) göre kesinti oranını takip edin.
- **OLED Dark Raporlar ve İSS Kanıt Paketi:** P95/P99 gecikme, jitter ve paket kaybı grafiklerini içeren `#0F172A` PNG panolar, Markdown, tek dosya HTML, CSV dışa aktarım ve yazdırılabilir/PDF İSS Kanıt Paketi (Türkçe ve İngilizce).
- **Uyarılar ve Otomatik Tanılama:** Masaüstü bildirimleri, isteğe bağlı Web Audio uyarı sesi, sessiz saatler (quiet hours), yüksek jitter uyarısı ve `generic` / `discord` / `telegram` webhook desteği. Kesinti başladığında otomatik olarak 10 adımlı traceroute ve en aktif 10 uygulama kaydını alır.
- **Varsayılan Gizlilik:** Genel IP adresinizi, düz metin SSID, BSSID veya ham MAC adresinizi asla sorgulamaz, kaydetmez ve dışarı göndermez. Ağ profilleri 12 karakterli SHA-256 özeti (`interface_type|gateway_ip`) olarak tutulur. Yetkisiz async `icmplib` kullanır; engellendiği ortamlarda otomatik olarak TCP/443 (ve ağ geçidi RST) yoklamasına geçer.
- **SQLite WAL ve Bakım:** `PRAGMA journal_mode=WAL` ile çalışır, beklenmedik kapanmalarda açık kalmış kesinti kayıtlarını başlangıçta kurtarır; arayüzden canlı DB istatistikleri, `VACUUM` optimizasyonu ve `.db` yedekleme sunar.

### Kurulum

#### Seçenek 1: Windows Paketi (Python Gerekmez)

[Son Sürüm](https://github.com/f0rlinux-git/StillUp/releases/latest) sayfasından hazır `StillUp` klasörünü indirin ([`StillUp-Windows.rar`](https://github.com/f0rlinux-git/StillUp/releases/latest/download/StillUp-Windows.rar) · [`StillUp-Windows.zip`](https://github.com/f0rlinux-git/StillUp/releases/latest/download/StillUp-Windows.zip)).

- Arşivdeki `StillUp` klasörünü çıkartın, içine girin ve `StillUp.exe` dosyasına çift tıklayın; canlı arayüz (`stillup ui`) doğrudan açılır.
- Çalışma dosyaları (`config.yaml`, `data/stillup.db`, `reports/`) Masaüstü veya İndirilenler'i kirletmeden doğrudan bu `StillUp` klasörünün içinde oluşturulur.
- İsterseniz aynı klasörde PowerShell üzerinden CLI komutlarıyla da (`.\StillUp.exe report --demo`, `.\StillUp.exe ping 1.1.1.1`) kullanabilirsiniz.
- *Not:* İmzasız açık kaynak bir derleme olduğu için Windows SmartScreen uyarısı çıkarsa **Ek bilgi → Yine de çalıştır** diyebilir veya `.\scripts\build_exe.ps1` ile kendiniz derleyebilirsiniz.

#### Seçenek 2: Kaynak Koddan Kurulum (Python 3.11+)

```bash
git clone https://github.com/f0rlinux-git/stillup.git
cd stillup

python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -e .
```

İsteğe bağlı sistem tepsisi (system tray) simgesi için (`--tray`):

```bash
pip install -e ".[tray]"
```

### Hızlı Başlangıç

**1. Canlı Arayüzü Başlatma**

```bash
stillup ui

# İsteğe bağlı bayraklar:
stillup ui --no-autostart               # Yoklamayı hemen başlatmadan arayüzü aç
stillup ui --no-open-window --port 8765 # Pencere açmadan sadece yerel sunucuyu çalıştır
stillup ui --tray                       # Sistem tepsisi simgesi ekle
```

**2. Beklemeden 24 Saatlik Örnek Rapor Üretme**

```bash
stillup report --demo
```

**3. Arka Plan İzleme ve Terminal Görünümü**

```bash
stillup start                  # İzlemeyi başlat
stillup start --interval 5     # Yoklama aralığını (saniye) değiştir
stillup start --tray           # Sistem tepsisi simgesiyle çalıştır

stillup status                 # Canlı terminal durum paneli
stillup apps                   # Aktif ağ bağlantıları ve bant genişliği
stillup apps --once --all      # Dinleyen soketler dahil tek seferlik anlık görüntü
```

**4. Raporlama ve CSV Dışa Aktarım**

```bash
stillup report --last 24h      # PNG + Markdown + HTML raporu üret
stillup report --last 7d

stillup export --format csv --last 24h --type measurements
stillup export --format csv --last 7d --type incidents
```

**5. Ağ Tanılama Komutları**

```bash
stillup ping 1.1.1.1 --count 8
stillup traceroute 8.8.8.8 --max-hops 20
stillup mtr 1.1.1.1 --cycles 5 --max-hops 20
stillup bufferbloat --target 1.1.1.1 --duration 10
```

### Yapılandırma (`config.yaml`)

`config.yaml` dosyası yoksa StillUp varsayılan ayarlarla otomatik oluşturur:

```yaml
probe_interval_sec: 5
packets_per_probe: 3
timeout_sec: 2.0

public_targets:
  - "1.1.1.1"
  - "8.8.8.8"

dns_targets:
  - "1.1.1.1"
  - "8.8.8.8"
dns_query_domain: "example.com"

gateway: "auto"

thresholds:
  high_latency_ms: 100.0
  packet_loss_pct: 5.0
  outage_consecutive_failures: 3
  recovery_consecutive_successes: 2

alerts:
  desktop_notifications: true
  sound_enabled: false
  webhook_url: ""
  webhook_format: "generic"
  jitter_alert_ms: 30.0
  quiet_hours_start: ""
  quiet_hours_end: ""

db_path: "data/stillup.db"
reports_dir: "reports"
scheduled_report_interval_hours: 24
retention_days: 90
sla_target_pct: 99.5
```

### Arka Plan Servisi Olarak Çalıştırma

**Windows (Zamanlanmış Görev)**

```powershell
.\scripts\install_windows.ps1            # Oturum açılışında arka planda başlat
.\scripts\install_windows.ps1 -WithTray  # Sistem tepsisi simgesiyle başlat
.\scripts\install_windows.ps1 -Uninstall # Zamanlanmış görevi kaldır
```

**Linux (`systemd` Kullanıcı Servisi)**

```bash
mkdir -p ~/.config/systemd/user
cp scripts/stillup.service ~/.config/systemd/user/stillup.service
# Gerekirse ~/.config/systemd/user/stillup.service içindeki WorkingDirectory ve ExecStart satırlarını düzenleyin
systemctl --user daemon-reload
systemctl --user enable --now stillup.service
journalctl --user -u stillup.service -f
```

### Tek Dosya Windows `.exe` Derleme

PyInstaller ile `dist\StillUp\` klasörünü (`StillUp.exe` + `config.yaml`) ve paylaşıma hazır `.zip` / `.rar` arşivlerini derlemek için:

```powershell
.\scripts\build_exe.ps1
```

### Geliştirme ve Testler

```bash
pip install -e ".[dev,tray]"
pytest -v
```

### Lisans

MIT Lisansı — Telif Hakkı (c) 2026 [f0rlinux](https://github.com/f0rlinux-git). Ayrıntılar için [LICENSE](LICENSE) dosyasına bakın.
