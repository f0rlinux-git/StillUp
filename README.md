# StillUp

[English](#english) · [Türkçe](#türkçe)

![StillUp Report](docs/assets/demo_report.png)

---

## English

When your internet drops or lags during a call, it's hard to tell whether the problem is your Wi-Fi/router, DNS, or your ISP, and even harder to prove it to support later.

**StillUp** monitors latency, jitter, packet loss, and outages in the background, stores history in SQLite, gives you a local web UI (`stillup ui`), and generates outage reports you can share with your ISP.

### Features

- **Gateway, ISP & DNS fault detection:** Checks your local gateway, public IPs (`1.1.1.1`, `8.8.8.8`), and UDP/53 DNS at the same time and classifies each check as `OK`, `DEGRADED`, `DNS_OUTAGE`, `ISP_OUTAGE`, or `LOCAL_OUTAGE`.
- **Local live UI (`stillup ui`):** Dashboard with real-time latency, jitter/loss, and bandwidth charts, live logs, EN/TR language switch, and a `Ctrl+K` command palette.
- **Built-in diagnostics:** Run `ping`, `traceroute` (including unlimited-hop mode up to TTL 255 with auto-stop), `mtr`, and `bufferbloat` (idle vs. loaded latency graded A+ to F) from the CLI or UI.
- **Route Plotter (PingPlotter 5-style):** Multi-tab continuous path tracing with inline latency/jitter bars, a synchronized timeline graph, smart loss vs. ICMP rate-limit analysis, RDAP ASN/org lookup, hop annotations, and PNG/CSV export.
- **Saved Targets (IP Notebook):** Save frequently tested IPs and hostnames with labels and categories (`general`, `gaming`, `work`, `dns`, `isp`), pin them in the UI, or manage them via `stillup targets`.
- **Active Apps & Security Inspector:** Inspect every process using the network with separate TCP/UDP socket counts, local and remote IP:Port pairs, reverse DNS hostnames, service detection, security heuristics, a New Activity Feed, a Process Forensic Modal, CSV/JSON export, and `stillup apps` CLI filters (`--proto`, `--flagged`, `--sockets`).
- **Reports, heatmap & alerts:** Export PNG, Markdown, HTML, CSV, and printable ISP reports, plus a 7x24 congestion heatmap and SLA tracking. Supports desktop notifications, quiet hours, jitter alerts, and `generic` / `discord` / `telegram` webhooks, and captures a quick traceroute + active apps snapshot when an outage starts.
- **Local & private:** Never queries or logs your public IP, Wi-Fi SSID/BSSID, or MAC address. Uses unprivileged ICMP (`icmplib`) and falls back to TCP/443 if ICMP is blocked.

### Screenshots

| Active Apps & Live Throughput | Live Logs |
| :---: | :---: |
| ![Active Apps & Live Throughput](docs/assets/ui_active_apps.jpg) | ![Live Logs](docs/assets/ui_live_logs.png) |

| Process Forensic Inspector | In-App Report Preview |
| :---: | :---: |
| ![Process Forensic Inspector](docs/assets/ui_process_inspector.jpg) | ![In-App Report Preview](docs/assets/ui_report_preview.jpg) |

**Per-App Socket Breakdown (TCP/UDP, Zone, Risk & ASN Actions)**

![Per-App Socket Breakdown](docs/assets/ui_active_apps_sockets.jpg)

**Generated Reports Library**

![Generated Reports Library](docs/assets/ui_reports_library.png)

### Installation

#### Option 1: Windows Package (No Python Required)

Download the packaged `StillUp` folder from the [Latest Release](https://github.com/f0rlinux-git/StillUp/releases/latest) ([`StillUp-Windows.rar`](https://github.com/f0rlinux-git/StillUp/releases/latest/download/StillUp-Windows.rar) · [`StillUp-Windows.zip`](https://github.com/f0rlinux-git/StillUp/releases/latest/download/StillUp-Windows.zip)).

- Extract the `StillUp` folder, open it, and double-click `StillUp.exe` to launch the UI.
- `config.yaml`, `data/stillup.db`, and `reports/` are created inside that `StillUp` folder.
- You can also run CLI commands from PowerShell inside the folder (`.\StillUp.exe report --demo`, `.\StillUp.exe ping 1.1.1.1`).
- *SmartScreen note:* Since this is an unsigned build, Windows may show a SmartScreen warning. Click **More info → Run anyway**, or build it yourself with `.\scripts\build_exe.ps1`.

#### Option 2: From Source (Python 3.11+)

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

Optional system tray icon support (`--tray`):

```bash
pip install -e ".[tray]"
```

### Quick Start

**Live UI**

```bash
stillup ui
stillup ui --no-autostart               # Open UI without starting monitoring yet
stillup ui --no-open-window --port 8765 # Local server only
stillup ui --tray                       # Add system tray icon
```

**Preview a Demo Report**

```bash
stillup report --demo
```

**CLI Monitoring & Active Connections**

```bash
stillup start                  # Run monitor in terminal
stillup start --interval 5     # Override check interval (seconds)
stillup start --tray           # Include system tray icon

stillup status                 # Live terminal status view
stillup apps                   # Live active connections & bandwidth
stillup apps --once --all      # Single snapshot including listening sockets
stillup apps --once --proto tcp --sockets  # Flat TCP socket table
```

**Reports & CSV Export**

```bash
stillup report --last 24h      # PNG + Markdown + HTML report (also supports 7d, etc.)
stillup export --format csv --last 24h --type measurements
stillup export --format csv --last 7d --type incidents
```

**Diagnostics & Route Plotter**

```bash
stillup ping 1.1.1.1 --count 8
stillup traceroute 8.8.8.8 --max-hops 0    # 0 = unlimited hops (up to TTL 255, auto-stop)
stillup mtr 1.1.1.1 --cycles 5 --max-hops 20
stillup bufferbloat --target 1.1.1.1 --duration 10

stillup targets list
stillup targets add 1.1.1.1 --label "Cloudflare DNS" --category dns
stillup targets remove 1
```

### Configuration

If `config.yaml` doesn't exist, StillUp creates one with the defaults in [`config.yaml`](config.yaml). You can edit targets, DNS resolver settings, latency/loss thresholds, desktop/webhook alerts, quiet hours, retention days, and your SLA target there (or directly from the UI).

### Running in the Background

**Windows (Scheduled Task)**

```powershell
.\scripts\install_windows.ps1            # Start in background at logon
.\scripts\install_windows.ps1 -WithTray  # Include system tray icon
.\scripts\install_windows.ps1 -Uninstall # Remove scheduled task
```

**Linux (`systemd` user service)**

```bash
mkdir -p ~/.config/systemd/user
cp scripts/stillup.service ~/.config/systemd/user/stillup.service
# Edit WorkingDirectory and ExecStart in ~/.config/systemd/user/stillup.service if needed
systemctl --user daemon-reload
systemctl --user enable --now stillup.service
journalctl --user -u stillup.service -f
```

### Building the Windows `.exe`

Builds `dist\StillUp\` (`StillUp.exe` + `config.yaml`) and `dist\StillUp-Windows.zip` (plus `StillUp-Windows.rar` if WinRAR is installed):

```powershell
.\scripts\build_exe.ps1
```

### Tests

```bash
pip install -e ".[dev,tray]"
pytest -v
```

### License

MIT ([LICENSE](LICENSE))

---

## Türkçe

İnternet kesildiğinde veya toplantıda ses takıldığında sorunun Wi-Fi/modemden mi, DNS'ten mi yoksa İSS'den mi kaynaklandığını anlamak ve bunu destek ekibine kanıtlamak genelde uğraştırır.

**StillUp**, arka planda gecikme, jitter, paket kaybı ve kesintileri SQLite'a kaydeden bir bağlantı takip aracıdır. Yerel canlı arayüz (`stillup ui`) sunar ve gerektiğinde İSS'ye iletebileceğiniz kesinti raporları üretir.

### Özellikler

- **Ağ geçidi, İSS ve DNS arıza ayrımı:** Yerel ağ geçidini (gateway), dış hedefleri (`1.1.1.1`, `8.8.8.8`) ve UDP/53 DNS sunucularını aynı anda kontrol eder; her ölçümü `OK`, `DEGRADED`, `DNS_OUTAGE`, `ISP_OUTAGE` veya `LOCAL_OUTAGE` olarak sınıflandırır.
- **Yerel canlı arayüz (`stillup ui`):** Gerçek zamanlı gecikme, jitter/kayıp ve bant genişliği grafikleri, anlık loglar, TR/EN dil geçişi ve `Ctrl+K` komut paleti.
- **Dahili ağ testleri:** `ping`, `traceroute` (otomatik durdurmalı, TTL 255'e kadar sınırsız hop modu dahil), `mtr` ve `bufferbloat` (boşta ve yük altında gecikme, A+ ile F arası not) testlerini hem terminalden hem arayüzden çalıştırabilirsiniz.
- **Rota Çizici (PingPlotter 5 tarzı):** Çoklu sekme desteğiyle sürekli rota takibi, satır içi gecikme/jitter çubukları, senkronize zaman çizelgesi grafiği, akıllı paket kaybı ve ICMP hız sınırı ayrımı, RDAP ASN/kurum sorgusu, hop notları ve PNG/CSV dışa aktarımı sunar.
- **Kayıtlı Hedefler (IP Defteri):** Sık test ettiğiniz IP ve alan adlarını etiket ve kategori (`general`, `gaming`, `work`, `dns`, `isp`) ile kaydedin, arayüzde sabitleyin veya `stillup targets` ile yönetin.
- **Aktif Uygulamalar ve Güvenlik Denetçisi:** Ağ kullanan tüm süreçleri ayrı TCP/UDP soket sayıları, yerel ve uzak IP:Port çiftleri, ters DNS alan adları, servis tespiti, güvenlik sezgisel uyarıları, Yeni Aktivite Akışı, Süreç Adli İnceleme penceresi, CSV/JSON dışa aktarımı ve `stillup apps` CLI filtreleri (`--proto`, `--flagged`, `--sockets`) ile inceleyin.
- **Raporlar, ısı haritası ve uyarılar:** PNG, Markdown, HTML, CSV ve yazdırılabilir İSS raporları ile 7x24 yoğunluk ısı haritası ve SLA takibi sunar. Masaüstü bildirimi, sessiz saatler, jitter uyarısı ve `generic` / `discord` / `telegram` webhook desteği vardır; kesinti başladığında otomatik traceroute ve aktif uygulama kaydı alır.
- **Yerel ve gizlilik odaklı:** Genel IP adresinizi, Wi-Fi SSID/BSSID veya MAC adresinizi sorgulamaz ve kaydetmez. Yönetici izni gerektirmeyen ICMP (`icmplib`) kullanır; engellendiği durumlarda otomatik olarak TCP/443'e geçer.

### Ekran Görüntüleri

| Aktif Uygulamalar ve Anlık Trafik | Canlı Loglar |
| :---: | :---: |
| ![Aktif Uygulamalar ve Anlık Trafik](docs/assets/ui_active_apps.jpg) | ![Canlı Loglar](docs/assets/ui_live_logs.png) |

| Süreç Adli İnceleme Penceresi | Uygulama İçi Rapor Önizleme |
| :---: | :---: |
| ![Süreç Adli İnceleme Penceresi](docs/assets/ui_process_inspector.jpg) | ![Uygulama İçi Rapor Önizleme](docs/assets/ui_report_preview.jpg) |

**Uygulama Bazlı Soket Detayları (TCP/UDP, Bölge, Risk ve ASN İşlemleri)**

![Uygulama Bazlı Soket Detayları](docs/assets/ui_active_apps_sockets.jpg)

**Oluşturulan Raporlar Kütüphanesi**

![Oluşturulan Raporlar Kütüphanesi](docs/assets/ui_reports_library.png)

### Kurulum

#### Seçenek 1: Windows Paketi (Python Gerekmez)

[Son Sürüm](https://github.com/f0rlinux-git/StillUp/releases/latest) sayfasından hazır `StillUp` klasörünü indirin ([`StillUp-Windows.rar`](https://github.com/f0rlinux-git/StillUp/releases/latest/download/StillUp-Windows.rar) · [`StillUp-Windows.zip`](https://github.com/f0rlinux-git/StillUp/releases/latest/download/StillUp-Windows.zip)).

- Arşivdeki `StillUp` klasörünü çıkartın, içine girip `StillUp.exe` dosyasına çift tıklayın; canlı arayüz doğrudan açılır.
- `config.yaml`, `data/stillup.db` ve `reports/` dosyaları bu `StillUp` klasörünün içinde oluşturulur.
- Aynı klasörde PowerShell üzerinden CLI komutlarını da kullanabilirsiniz (`.\StillUp.exe report --demo`, `.\StillUp.exe ping 1.1.1.1`).
- *SmartScreen notu:* İmzasız derleme olduğu için Windows SmartScreen uyarısı çıkarsa **Ek bilgi → Yine de çalıştır** diyebilir veya `.\scripts\build_exe.ps1` ile kendiniz derleyebilirsiniz.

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

İsteğe bağlı sistem tepsisi simgesi (`--tray`) için:

```bash
pip install -e ".[tray]"
```

### Hızlı Başlangıç

**Canlı Arayüz**

```bash
stillup ui
stillup ui --no-autostart               # Ölçümü başlatmadan arayüzü aç
stillup ui --no-open-window --port 8765 # Pencere açmadan sadece yerel sunucuyu çalıştır
stillup ui --tray                       # Sistem tepsisi simgesi ekle
```

**Örnek Rapor Oluşturma**

```bash
stillup report --demo
```

**Terminalden İzleme ve Aktif Bağlantılar**

```bash
stillup start                  # İzlemeyi terminalde başlat
stillup start --interval 5     # Ölçüm aralığını (saniye) değiştir
stillup start --tray           # Sistem tepsisi simgesiyle çalıştır

stillup status                 # Canlı terminal durum paneli
stillup apps                   # Aktif bağlantılar ve bant genişliği
stillup apps --once --all      # Dinleyen soketler dahil tek seferlik liste
stillup apps --once --proto tcp --sockets  # Düz TCP soket tablosu
```

**Raporlama ve CSV Dışa Aktarım**

```bash
stillup report --last 24h      # PNG + Markdown + HTML raporu (7d vb. destekler)
stillup export --format csv --last 24h --type measurements
stillup export --format csv --last 7d --type incidents
```

**Ağ Testleri ve Rota Çizici**

```bash
stillup ping 1.1.1.1 --count 8
stillup traceroute 8.8.8.8 --max-hops 0    # 0 = sınırsız hop (TTL 255'e kadar, otomatik durur)
stillup mtr 1.1.1.1 --cycles 5 --max-hops 20
stillup bufferbloat --target 1.1.1.1 --duration 10

stillup targets list
stillup targets add 1.1.1.1 --label "Cloudflare DNS" --category dns
stillup targets remove 1
```

### Yapılandırma

`config.yaml` dosyası yoksa StillUp [`config.yaml`](config.yaml) içindeki varsayılan ayarlarla otomatik oluşturur. Hedef IP'leri, DNS ayarlarını, gecikme/kayıp eşiklerini, bildirim ve webhook ayarlarını, sessiz saatleri, veri saklama süresini ve SLA hedefini bu dosyadan veya doğrudan arayüzden değiştirebilirsiniz.

### Arka Planda Çalıştırma

**Windows (Zamanlanmış Görev)**

```powershell
.\scripts\install_windows.ps1            # Oturum açılışında arka planda başlat
.\scripts\install_windows.ps1 -WithTray  # Sistem tepsisi simgesiyle başlat
.\scripts\install_windows.ps1 -Uninstall # Zamanlanmış görevi kaldır
```

**Linux (`systemd` kullanıcı servisi)**

```bash
mkdir -p ~/.config/systemd/user
cp scripts/stillup.service ~/.config/systemd/user/stillup.service
# Gerekirse ~/.config/systemd/user/stillup.service içindeki WorkingDirectory ve ExecStart satırlarını düzenleyin
systemctl --user daemon-reload
systemctl --user enable --now stillup.service
journalctl --user -u stillup.service -f
```

### Windows `.exe` Derleme

`dist\StillUp\` klasörünü (`StillUp.exe` + `config.yaml`) ve `dist\StillUp-Windows.zip` arşivini oluşturur (WinRAR kuruluysa `StillUp-Windows.rar` da üretilir):

```powershell
.\scripts\build_exe.ps1
```

### Testler

```bash
pip install -e ".[dev,tray]"
pytest -v
```

### Lisans

MIT ([LICENSE](LICENSE))
