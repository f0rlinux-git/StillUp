## English

### What's New in StillUp v0.3.0

- **Active Apps & Security Inspector:** Upgraded the Active Apps view into a GlassWire/TCPView-style live connections inspector with separate TCP and UDP socket counts, local and remote IP:Port pairs, reverse DNS hostnames, service detection, and connection zone classification (`loopback`, `lan`, `public`).
- **Security Heuristics & Process Forensics:** Automatically flags processes running from temporary or download directories (`temp_exec`), suspicious or cleartext ports (`suspicious_port`, `cleartext_port`), exposed `0.0.0.0`/`::` listeners (`exposed_listen`), high remote IP fanout (`high_fanout`), and unknown processes (`unknown_process`). Click any app to open the Process Forensic Inspector modal (`exe_path`, `cmdline`, `username`, `parent_name`, CPU/RAM, and per-PID sockets).
- **Three View Modes & New Activity Feed:** Switch between `By App` (expandable inline socket rows), `All Sockets (TCP / UDP)` (flat TCPView table with 1-click `ASN?`, `Route`, `Save IP`, and `Copy`), and `New Activity Feed` (live stream of newly detected outbound connections).
- **CSV / JSON Export & CLI Upgrades:** Download filtered connection snapshots via `GET /api/apps/export?format=csv|json` or use the new `stillup apps --proto all|tcp|udp`, `--flagged`, and `--sockets` CLI flags.

### Windows Installation
1. Download `StillUp-Windows.zip` or `StillUp-Windows.rar` below.
2. Extract the `StillUp` folder and double-click `StillUp.exe` to launch the local UI.
3. If Windows SmartScreen appears on this unsigned build, click **More info -> Run anyway**.

---

## Türkçe

### StillUp v0.3.0 Yenilikleri

- **Aktif Uygulamalar ve Güvenlik Denetçisi:** Aktif Uygulamalar görünümü, ayrı TCP ve UDP soket sayıları, yerel ve uzak IP:Port çiftleri, ters DNS alan adları, servis tespiti ve ağ bölgesi sınıflandırması (`loopback`, `lan`, `public`) sunan GlassWire/TCPView tarzı canlı bir bağlantı denetçisine dönüştürüldü.
- **Güvenlik Sezgileri ve Süreç Adli İncelemesi:** Geçici veya indirilen klasörlerden çalıştırma (`temp_exec`), şüpheli veya şifresiz portlar (`suspicious_port`, `cleartext_port`), dışa açık `0.0.0.0`/`::` dinleyiciler (`exposed_listen`), yüksek uzak IP dağılımı (`high_fanout`) ve bilinmeyen süreçler (`unknown_process`) otomatik olarak işaretlenir. Herhangi bir uygulamaya tıklayarak Süreç Adli İnceleme penceresini (`exe_path`, `cmdline`, `username`, `parent_name`, CPU/RAM ve PID bazlı soketler) açabilirsiniz.
- **Üç Görünüm Modu ve Yeni Aktivite Akışı:** `Uygulamaya Göre` (satır içi açılır soket listesi), `Tüm Soketler (TCP / UDP)` (tek tıkla `ASN?`, `Rota`, `IP Kaydet` ve `Kopyala` içeren düz TCPView tablosu) ve `Yeni Aktivite Akışı` (yeni tespit edilen giden bağlantıların canlı akışı) arasında geçiş yapın.
- **CSV / JSON Dışa Aktarım ve CLI Yenilikleri:** Bağlantı anlık görüntülerini `GET /api/apps/export?format=csv|json` ile indirin veya yeni `stillup apps --proto all|tcp|udp`, `--flagged` ve `--sockets` CLI bayraklarını kullanın.

### Windows Kurulumu
1. Aşağıdan `StillUp-Windows.zip` veya `StillUp-Windows.rar` dosyasını indirin.
2. `StillUp` klasörünü çıkartın ve yerel arayüzü açmak için `StillUp.exe` dosyasına çift tıklayın.
3. İmzasız derleme nedeniyle Windows SmartScreen uyarısı çıkarsa **Ek bilgi -> Yine de çalıştır** seçeneğini kullanın.
