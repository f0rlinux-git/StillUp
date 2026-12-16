(() => {
  "use strict";

  const I18N = {
    en: {
      skip_to_main: "Skip to main content",
      nav_overview: "Overview",
      nav_diagnostics: "Diagnostics",
      nav_logs: "Live Logs",
      nav_apps: "Active Apps",
      nav_incidents: "Incidents",
      nav_reports: "Reports & Export",
      nav_settings: "Settings",
      privacy_note: "Local-only • Privacy-first",
      btn_start_monitor: "Start Monitor",
      btn_stop_monitor: "Stop Monitor",
      btn_probe_now: "Probe Now",
      btn_quick_report: "Quick Report",
      btn_pause_ui: "Pause UI",
      btn_resume_ui: "Resume UI",
      kpi_uptime: "Uptime (24h)",
      kpi_latency: "Public Latency / P95",
      kpi_jitter: "Avg Jitter",
      kpi_jitter_sub: "Stability variance",
      kpi_loss: "Packet Loss",
      kpi_bandwidth: "Live Bandwidth",
      kpi_dns: "DNS Health",
      dns_waiting: "Waiting...",
      dns_reachable: "Reachable",
      dns_outage: "DNS Outage",
      iface_down: "Down",
      chart_latency_title: "Real-Time Latency & Fault Telemetry",
      chart_latency_sub: "Dual-layer public targets vs. local default gateway with incident bands",
      leg_public: "Public Avg RTT (solid)",
      leg_gateway: "Local Gateway RTT (dashed)",
      leg_threshold: "High Latency Threshold",
      leg_isp: "ISP Outage",
      leg_local: "Local Outage",
      chart_empty: "No measurements in this window yet. Click \"Start Monitor\" or \"Probe Now\".",
      chart_jitter_title: "Live Jitter & Packet Loss",
      chart_jitter_sub: "Real-time variance (ms) and packet loss (%) per probe cycle",
      leg_jitter: "Jitter (ms)",
      leg_loss: "Packet Loss (%)",
      chart_bw_title: "Live Network Throughput",
      chart_bw_sub: "Real-time system download & upload speed (last 2 min)",
      leg_dl: "Download",
      leg_ul: "Upload",
      targets_title: "Dual-Layer Target Probes",
      targets_waiting: "Waiting for first probe measurement...",
      ov_logs_title: "Live Activity & Log Stream",
      ov_logs_sub: "Real-time probe cycles, state transitions, and system events",
      opt_all_levels: "All Levels",
      btn_full_logs: "Full Log View",
      ov_inc_title: "Recent Incidents",
      ov_inc_sub: "Latest outages and degradation bursts",
      btn_all_incidents: "All Incidents",
      no_incidents: "No incidents recorded.",
      diag_title: "Target Diagnostics (Ping & Traceroute)",
      diag_sub: "Run live packet-by-packet ping or hop-by-hop traceroute against any IP or hostname",
      diag_target_label: "Target IP / Host",
      diag_ping_title: "Live Ping",
      diag_ping_sub: "ICMP echo with automatic TCP/443 fallback",
      diag_count: "Count",
      btn_run_ping: "Run Ping",
      btn_stop: "Stop",
      diag_ready: "Ready",
      col_target: "Target",
      col_method: "Method",
      col_status: "Status",
      diag_ping_empty: "Click \"Run Ping\" to start live probing.",
      diag_trace_title: "Live Traceroute",
      diag_trace_sub: "Hop-by-hop path discovery (tracert / traceroute)",
      diag_max_hops: "Max Hops",
      diag_resolve_dns: "Resolve DNS",
      btn_run_trace: "Run Traceroute",
      col_hop: "Hop",
      col_ip: "IP Address",
      col_avg: "Avg",
      diag_trace_empty: "Click \"Run Traceroute\" to trace the network path.",
      diag_mtr_title: "Live MTR",
      diag_mtr_sub: "Continuous hop-by-hop latency & packet loss matrix",
      diag_cycles: "Cycles",
      btn_run_mtr: "Run MTR",
      col_loss_pct: "Loss %",
      col_last: "Last",
      col_best: "Best",
      col_worst: "Worst",
      diag_mtr_empty: "Click \"Run MTR\" to start continuous hop analysis.",
      mtr_running: "Running MTR...",
      mtr_cycle: "Cycle",
      diag_bb_title: "Bufferbloat Test",
      diag_bb_sub: "Full-saturation Download + Upload stress test to detect router queue bloat",
      bb_duration: "Duration",
      bb_phase_idle: "Idle",
      bb_phase_dl: "Download",
      bb_phase_ul: "Upload",
      bb_phase_done: "Done",
      btn_run_bb: "Run Bufferbloat",
      bb_grade_label: "Grade",
      bb_idle_rtt: "Idle Baseline",
      bb_download_mbps: "Download Load",
      bb_upload_mbps: "Upload Load",
      bb_running: "Testing...",
      bb_chart_waiting: "Run Bufferbloat to chart live RTT under Download & Upload load...",
      filter_all: "All",
      opt_all_categories: "All Categories",
      ph_search_logs: "Search logs...",
      logs_autoscroll: "Auto-scroll",
      btn_copy_logs: "Copy Visible",
      btn_clear_logs: "Clear View",
      apps_dl: "System Download",
      apps_dl_sub: "Live NIC receive throughput",
      apps_ul: "System Upload",
      apps_ul_sub: "Live NIC transmit throughput",
      apps_sockets: "Active Sockets",
      apps_spark_title: "Live Throughput Sparkline",
      apps_spark_sub: "Rolling 2-minute system download vs. upload bytes/sec",
      ph_filter_apps: "Filter app, PID, or endpoint...",
      apps_include_local: "Include local / listening sockets",
      btn_refresh_now: "Refresh Now",
      col_app: "Application / Service",
      col_proto: "Proto",
      col_established: "Established",
      col_total: "Total",
      col_endpoints: "Remote Endpoints",
      apps_loading: "Loading active network applications...",
      lbl_window: "Window",
      lbl_type: "Type",
      opt_all_time: "All Time",
      opt_all_types: "All Types",
      btn_refresh: "Refresh",
      col_started: "Started (Local)",
      col_ended: "Ended",
      col_duration: "Duration",
      col_type: "Type",
      col_peak_rtt: "Peak RTT",
      col_avg_loss: "Avg Loss",
      col_state: "State",
      inc_empty: "No incidents in selected window.",
      rep_gen_title: "Generate Visual Report",
      rep_gen_sub: "Creates OLED Dark UI-matched PNG dashboard, Markdown summary, and standalone HTML report.",
      btn_gen_report: "Generate Report",
      btn_gen_demo: "Generate 24h Demo",
      rep_latest_title: "Latest Report Preview",
      rep_latest_sub: "Most recent visual report bundle",
      btn_open_fullscreen: "Open Fullscreen",
      rep_exp_title: "Export CSV Data",
      rep_exp_sub: "Download raw measurements or incident history from SQLite WAL storage.",
      lbl_dataset: "Dataset",
      opt_measurements: "Measurements",
      opt_incidents: "Incidents",
      btn_download_csv: "Download CSV",
      rep_lib_title: "Generated Reports Library",
      rep_lib_sub: "Saved bundles in configured reports directory",
      btn_refresh_list: "Refresh List",
      col_bundle: "Report Bundle",
      col_modified: "Modified",
      col_size: "Size",
      col_actions: "Actions",
      rep_empty: "No reports generated yet.",
      set_title: "Monitoring & Threshold Configuration",
      set_sub: "Changes validate against StillUp rules, persist to config.yaml, and hot-reload the monitor.",
      btn_reset: "Reset",
      btn_save_apply: "Save & Apply",
      cfg_interval: "Probe Interval (sec)",
      cfg_packets: "Packets per Probe",
      cfg_timeout: "Timeout (sec)",
      cfg_gateway: "Default Gateway (\"auto\" or IP)",
      cfg_targets: "Public Targets (comma-separated IPs or hostnames)",
      cfg_high_latency: "High Latency Threshold (ms)",
      cfg_loss: "Packet Loss Threshold (%)",
      cfg_fail_streak: "Outage Consecutive Failures",
      cfg_rec_streak: "Recovery Consecutive Successes",
      cfg_report_hours: "Scheduled Report Interval (hours)",
      cfg_retention: "Data Retention (days)",
      alerts_title: "Alerts & Webhooks",
      alerts_sub: "Desktop notifications, audio chime, jitter threshold, quiet hours, and privacy-safe webhook dispatch",
      btn_test_alert: "Send Test Alert",
      cfg_alert_desktop: "Desktop Notifications",
      cfg_alert_sound: "Audio Alert Chime",
      cfg_alert_jitter: "High Jitter Alert (ms)",
      cfg_alert_qh_start: "Quiet Hours Start (HH:MM)",
      cfg_alert_qh_end: "Quiet Hours End (HH:MM)",
      cfg_alert_format: "Webhook Format",
      cfg_alert_webhook: "Webhook URL",
      alert_test_sent: "Test alert dispatched.",
      alert_test_failed: "Test alert failed.",
      opt_all_networks: "All Networks",
      btn_reset_zoom: "Reset Zoom",
      heatmap_title: "7×24 Hourly Congestion Heatmap & SLA",
      heatmap_sub: "Average latency & loss by day of week and hour over the last 7 days",
      hm_no_data: "No data",
      rep_ev_title: "ISP Evidence Pack (Print / PDF)",
      rep_ev_sub: "Printable SLA & outage dossier with P95/P99 latency, hourly peaks, and captured snapshots.",
      btn_open_evidence: "Open Evidence Pack",
      cfg_sla_target: "SLA Target Uptime (%)",
      inc_drawer_title: "Incident Detail & Auto-Diagnostics",
      inc_drawer_trace: "Captured Traceroute Snapshot",
      inc_drawer_apps: "Captured Top Active Apps",
      inc_drawer_none: "No auto-diagnostic snapshot captured for this incident.",
      inc_drawer_loading: "Loading captured snapshots...",
      ph_cmd_palette: "Type a command...",
      cmd_empty: "No matching commands.",
      maint_title: "Storage & Maintenance",
      maint_sub: "SQLite WAL database and retention cleanup",
      btn_prune: "Prune Old Data Now",
      btn_vacuum: "Optimize DB (VACUUM)",
      btn_backup_db: "Download Backup (.db)",
      lbl_db_size: "DB Size",
      lbl_measurements_cnt: "Measurements",
      lbl_incidents_cnt: "Incidents",
      lbl_snapshots_cnt: "Snapshots",
      lbl_journal_mode: "Journal",
      vacuum_done: "Database optimized (VACUUM).",
      lbl_db: "Database:",
      lbl_reports_dir: "Reports Dir:",
      footer_crafted: "Crafted by",
      btn_close: "Close",
      btn_cancel: "Cancel",
      btn_confirm: "Confirm",
      sse_connecting: "Connecting",
      sse_live: "Live",
      sse_paused: "Paused",
      sse_reconnecting: "Reconnecting",
      mode_icmp: "ICMP Ready",
      mode_tcp: "TCP 443 Fallback",
      ongoing: "Ongoing",
      resolved: "Resolved",
      preview_png: "Preview PNG",
      open_html: "Open HTML",
      download_png: "Download PNG",
      download_md: "Download MD",
      last_probe: "Last probe",
      ping_btn: "Ping",
      trace_btn: "Trace",
      tracing: "Tracing...",
      pinging: "Pinging...",
      complete: "Complete",
      cancelled: "Cancelled",
      timeout: "TIMEOUT",
      bw_collecting: "Collecting live bandwidth samples...",
      diag_ping_waiting: "Send a live ping to visualize RTT...",
    },
    tr: {
      skip_to_main: "Ana içeriğe atla",
      nav_overview: "Genel Bakış",
      nav_diagnostics: "Tanılama (Ping/Trace)",
      nav_logs: "Canlı Loglar",
      nav_apps: "Aktif Uygulamalar",
      nav_incidents: "Kesintiler",
      nav_reports: "Rapor & Dışa Aktar",
      nav_settings: "Ayarlar",
      privacy_note: "Tamamen yerel • Gizlilik odaklı",
      btn_start_monitor: "İzlemeyi Başlat",
      btn_stop_monitor: "İzlemeyi Durdur",
      btn_probe_now: "Şimdi Ölç",
      btn_quick_report: "Hızlı Rapor",
      btn_pause_ui: "Akışı Duraklat",
      btn_resume_ui: "Akışı Sürdür",
      kpi_uptime: "Erişilebilirlik (24s)",
      kpi_latency: "Genel Gecikme / P95",
      kpi_jitter: "Ortalama Jitter",
      kpi_jitter_sub: "Kararlılık sapması",
      kpi_loss: "Paket Kaybı",
      kpi_bandwidth: "Anlık Bant Genişliği",
      kpi_dns: "DNS Sağlığı",
      dns_waiting: "Bekleniyor...",
      dns_reachable: "Erişilebilir",
      dns_outage: "DNS Kesintisi",
      iface_down: "Kapalı",
      chart_latency_title: "Gerçek Zamanlı Gecikme ve Arıza Telemetrisi",
      chart_latency_sub: "Çift katmanlı dış hedefler vs. yerel ağ geçidi ve kesinti bantları",
      leg_public: "Genel Ort. RTT (düz)",
      leg_gateway: "Yerel Ağ Geçidi RTT (kesikli)",
      leg_threshold: "Yüksek Gecikme Eşiği",
      leg_isp: "ISS Kesintisi",
      leg_local: "Yerel Ağ Kesintisi",
      chart_empty: "Bu zaman aralığında henüz ölçüm yok. \"İzlemeyi Başlat\" veya \"Şimdi Ölç\" butonuna tıklayın.",
      chart_jitter_title: "Canlı Jitter ve Paket Kaybı",
      chart_jitter_sub: "Her ölçüm döngüsünde anlık sapma (ms) ve paket kaybı (%)",
      leg_jitter: "Jitter (ms)",
      leg_loss: "Paket Kaybı (%)",
      chart_bw_title: "Canlı Ağ Trafiği",
      chart_bw_sub: "Son 2 dakikadaki anlık indirme ve yükleme hızı",
      leg_dl: "İndirme (DL)",
      leg_ul: "Yükleme (UL)",
      targets_title: "Çift Katmanlı Hedef Ölçümleri",
      targets_waiting: "İlk ölçüm bekleniyor...",
      ov_logs_title: "Canlı Aktivite ve Log Akışı",
      ov_logs_sub: "Anlık probe döngüleri, durum geçişleri ve sistem olayları",
      opt_all_levels: "Tüm Seviyeler",
      btn_full_logs: "Tüm Loglar",
      ov_inc_title: "Son Kesintiler",
      ov_inc_sub: "En son kesinti ve yüksek gecikme olayları",
      btn_all_incidents: "Tüm Kesintiler",
      no_incidents: "Kayıtlı kesinti yok.",
      diag_title: "Hedef Tanılama (Ping ve Traceroute)",
      diag_sub: "Herhangi bir IP veya alan adına canlı paket paket ping veya adım adım traceroute çalıştırın",
      diag_target_label: "Hedef IP / Alan Adı",
      diag_ping_title: "Canlı Ping",
      diag_ping_sub: "Otomatik TCP/443 yedekli ICMP yankı testi",
      diag_count: "Paket",
      btn_run_ping: "Ping At",
      btn_stop: "Durdur",
      diag_ready: "Hazır",
      col_target: "Hedef",
      col_method: "Yöntem",
      col_status: "Durum",
      diag_ping_empty: "Canlı ölçüm için \"Ping At\" butonuna tıklayın.",
      diag_trace_title: "Canlı Traceroute",
      diag_trace_sub: "Adım adım rota izleme (tracert / traceroute)",
      diag_max_hops: "Maks. Adım",
      diag_resolve_dns: "DNS Çözümle",
      btn_run_trace: "Traceroute Başlat",
      col_hop: "Adım",
      col_ip: "IP Adresi",
      col_avg: "Ort.",
      diag_trace_empty: "Ağ yolunu izlemek için \"Traceroute Başlat\" butonuna tıklayın.",
      diag_mtr_title: "Canlı MTR",
      diag_mtr_sub: "Kesintisiz adım adım gecikme ve paket kaybı matrisi",
      diag_cycles: "Döngü",
      btn_run_mtr: "MTR Başlat",
      col_loss_pct: "Kayıp %",
      col_last: "Son",
      col_best: "En İyi",
      col_worst: "En Kötü",
      diag_mtr_empty: "Sürekli adım analizi için \"MTR Başlat\" butonuna tıklayın.",
      mtr_running: "MTR çalışıyor...",
      mtr_cycle: "Döngü",
      diag_bb_title: "Bufferbloat Testi",
      diag_bb_sub: "Yönlendirici kuyruk şişmesini tespit etmek için tam kapasite İndirme + Yükleme stres testi",
      bb_duration: "Süre",
      bb_phase_idle: "Boşta",
      bb_phase_dl: "İndirme",
      bb_phase_ul: "Yükleme",
      bb_phase_done: "Bitti",
      btn_run_bb: "Bufferbloat Başlat",
      bb_grade_label: "Not",
      bb_idle_rtt: "Boşta Temel",
      bb_download_mbps: "İndirme Yükü",
      bb_upload_mbps: "Yükleme Yükü",
      bb_running: "Test ediliyor...",
      bb_chart_waiting: "İndirme ve Yükleme altında canlı RTT grafiği için testi başlatın...",
      filter_all: "Tümü",
      opt_all_categories: "Tüm Kategoriler",
      ph_search_logs: "Loglarda ara...",
      logs_autoscroll: "Otomatik kaydır",
      btn_copy_logs: "Görüneni Kopyala",
      btn_clear_logs: "Ekranı Temizle",
      apps_dl: "Sistem İndirme",
      apps_dl_sub: "Anlık ağ kartı indirme hızı",
      apps_ul: "Sistem Yükleme",
      apps_ul_sub: "Anlık ağ kartı yükleme hızı",
      apps_sockets: "Aktif Soketler",
      apps_spark_title: "Canlı Bant Genişliği Grafiği",
      apps_spark_sub: "Son 2 dakikalık indirme / yükleme hızı (bayt/sn)",
      ph_filter_apps: "Uygulama, PID veya adres filtrele...",
      apps_include_local: "Yerel / dinleyen soketleri dahil et",
      btn_refresh_now: "Şimdi Yenile",
      col_app: "Uygulama / Servis",
      col_proto: "Protokol",
      col_established: "Kurulu",
      col_total: "Toplam",
      col_endpoints: "Uzak Adresler",
      apps_loading: "Aktif ağ uygulamaları yükleniyor...",
      lbl_window: "Aralık",
      lbl_type: "Tür",
      opt_all_time: "Tüm Zamanlar",
      opt_all_types: "Tüm Türler",
      btn_refresh: "Yenile",
      col_started: "Başlangıç (Yerel)",
      col_ended: "Bitiş",
      col_duration: "Süre",
      col_type: "Tür",
      col_peak_rtt: "Tepe RTT",
      col_avg_loss: "Ort. Kayıp",
      col_state: "Durum",
      inc_empty: "Seçili aralıkta kesinti bulunamadı.",
      rep_gen_title: "Görsel Rapor Oluştur",
      rep_gen_sub: "OLED Koyu Arayüz ile uyumlu PNG pano, Markdown özeti ve bağımsız HTML raporu üretir.",
      btn_gen_report: "Rapor Oluştur",
      btn_gen_demo: "24s Demo Rapor",
      rep_latest_title: "Son Rapor Önizlemesi",
      rep_latest_sub: "En son üretilen görsel rapor paketi",
      btn_open_fullscreen: "Tam Ekran Aç",
      rep_exp_title: "CSV Verisi Dışa Aktar",
      rep_exp_sub: "SQLite WAL veritabanından ham ölçümleri veya kesintileri indirin.",
      lbl_dataset: "Veri Seti",
      opt_measurements: "Ölçümler",
      opt_incidents: "Kesintiler",
      btn_download_csv: "CSV İndir",
      rep_lib_title: "Oluşturulan Raporlar Arşivi",
      rep_lib_sub: "Yapılandırılan rapor dizinindeki kayıtlı dosyalar",
      btn_refresh_list: "Listeyi Yenile",
      col_bundle: "Rapor Paketi",
      col_modified: "Tarih",
      col_size: "Boyut",
      col_actions: "İşlemler",
      rep_empty: "Henüz rapor oluşturulmadı.",
      set_title: "İzleme ve Eşik Değer Yapılandırması",
      set_sub: "Değişiklikler doğrulanır, config.yaml dosyasına kaydedilir ve canlı uygulanır.",
      btn_reset: "Sıfırla",
      btn_save_apply: "Kaydet ve Uygula",
      cfg_interval: "Ölçüm Aralığı (sn)",
      cfg_packets: "Ölçüm Başına Paket",
      cfg_timeout: "Zaman Aşımı (sn)",
      cfg_gateway: "Varsayılan Ağ Geçidi (\"auto\" veya IP)",
      cfg_targets: "Genel Hedefler (virgülle ayrılmış IP/alan adı)",
      cfg_high_latency: "Yüksek Gecikme Eşiği (ms)",
      cfg_loss: "Paket Kaybı Eşiği (%)",
      cfg_fail_streak: "Kesinti İçin Ardışık Hata",
      cfg_rec_streak: "İyileşme İçin Ardışık Başarı",
      cfg_report_hours: "Planlı Rapor Aralığı (saat)",
      cfg_retention: "Veri Saklama Süresi (gün)",
      alerts_title: "Uyarılar ve Webhook'lar",
      alerts_sub: "Masaüstü bildirimleri, sesli uyarı, jitter eşiği, sessiz saatler ve gizlilik odaklı webhook gönderimi",
      btn_test_alert: "Test Uyarısı Gönder",
      cfg_alert_desktop: "Masaüstü Bildirimleri",
      cfg_alert_sound: "Sesli Uyarı",
      cfg_alert_jitter: "Yüksek Jitter Uyarısı (ms)",
      cfg_alert_qh_start: "Sessiz Saat Başlangıcı (SS:DD)",
      cfg_alert_qh_end: "Sessiz Saat Bitişi (SS:DD)",
      cfg_alert_format: "Webhook Biçimi",
      cfg_alert_webhook: "Webhook URL",
      alert_test_sent: "Test uyarısı gönderildi.",
      alert_test_failed: "Test uyarısı başarısız.",
      opt_all_networks: "Tüm Ağlar",
      btn_reset_zoom: "Yakınlaştırmayı Sıfırla",
      heatmap_title: "7×24 Saatlik Yoğunluk Isı Haritası ve SLA",
      heatmap_sub: "Son 7 günde haftanın günü ve saatine göre ortalama gecikme ve kayıp",
      hm_no_data: "Veri yok",
      rep_ev_title: "ISS Kanıt Paketi (Yazdır / PDF)",
      rep_ev_sub: "P95/P99 gecikme, saatlik zirveler ve yakalanan anlık görüntülerle yazdırılabilir SLA dosyası.",
      btn_open_evidence: "Kanıt Paketini Aç",
      cfg_sla_target: "SLA Hedef Erişilebilirlik (%)",
      inc_drawer_title: "Kesinti Detayı ve Otomatik Tanılama",
      inc_drawer_trace: "Yakalanan Traceroute Görüntüsü",
      inc_drawer_apps: "Yakalanan En Aktif Uygulamalar",
      inc_drawer_none: "Bu kesinti için otomatik tanılama görüntüsü yakalanmamış.",
      inc_drawer_loading: "Yakalanan görüntüler yükleniyor...",
      ph_cmd_palette: "Bir komut yazın...",
      cmd_empty: "Eşleşen komut yok.",
      maint_title: "Depolama ve Bakım",
      maint_sub: "SQLite WAL veritabanı ve eski kayıt temizliği",
      btn_prune: "Eski Verileri Temizle",
      btn_vacuum: "Veritabanını Optimize Et (VACUUM)",
      btn_backup_db: "Yedek İndir (.db)",
      lbl_db_size: "DB Boyutu",
      lbl_measurements_cnt: "Ölçümler",
      lbl_incidents_cnt: "Kesintiler",
      lbl_snapshots_cnt: "Görüntüler",
      lbl_journal_mode: "Günlük",
      vacuum_done: "Veritabanı optimize edildi (VACUUM).",
      lbl_db: "Veritabanı:",
      lbl_reports_dir: "Rapor Dizini:",
      footer_crafted: "Geliştirici:",
      btn_close: "Kapat",
      btn_cancel: "İptal",
      btn_confirm: "Onayla",
      sse_connecting: "Bağlanıyor",
      sse_live: "Canlı",
      sse_paused: "Duraklatıldı",
      sse_reconnecting: "Yeniden bağlanıyor",
      mode_icmp: "ICMP Hazır",
      mode_tcp: "TCP 443 Yedek",
      ongoing: "Devam Ediyor",
      resolved: "Çözüldü",
      preview_png: "PNG Önizle",
      open_html: "HTML Aç",
      download_png: "PNG İndir",
      download_md: "MD İndir",
      last_probe: "Son ölçüm",
      ping_btn: "Ping",
      trace_btn: "Trace",
      tracing: "İzleniyor...",
      pinging: "Ping atılıyor...",
      complete: "Tamamlandı",
      cancelled: "İptal Edildi",
      timeout: "ZAMAN AŞIMI",
      bw_collecting: "Canlı bant genişliği örnekleri toplanıyor...",
      diag_ping_waiting: "RTT grafiği için canlı ping başlatın...",
    },
  };

  function detectInitialLang() {
    try {
      const saved = localStorage.getItem("stillup_lang");
      if (saved === "en" || saved === "tr") return saved;
    } catch (_) {
      // Ignore storage errors
    }
    return (navigator.language || "").toLowerCase().startsWith("tr") ? "tr" : "en";
  }

  const state = {
    lang: detectInitialLang(),
    activeView: "overview",
    running: false,
    paused: false,
    usingTcpFallback: false,
    detectedGateway: null,
    config: null,
    summary24h: null,
    seriesWindow: "1h",
    points: [],
    incidents: [],
    targets: [],
    logs: [],
    logFilter: { level: "ALL", category: "ALL", q: "", overviewLevel: "ALL" },
    appsSnapshot: null,
    throughputHistory: [],
    reports: [],
    sse: null,
    hoverPointIdx: null,
    hoverJitterIdx: null,
    diagPingEs: null,
    diagTraceEs: null,
    diagMtrEs: null,
    diagBbEs: null,
    diagPingSamples: [],
    diagHopsCount: 0,
    diagMtrUpdates: 0,
    diagBbDone: false,
    dnsReachable: null,
    dnsAvgRttMs: null,
    interfaceInfo: null,
    profiles: [],
    currentProfile: null,
    activeProfile: "all",
    perTarget: {},
    hiddenTargets: new Set(),
    zoomRange: null,
    chartIncidentsRects: [],
    heatmapData: null,
    cmdSelectedIdx: 0,
  };

  const $ = (id) => document.getElementById(id);

  function t(key) {
    return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
  }

  function applyLanguage(lang) {
    state.lang = lang === "tr" ? "tr" : "en";
    document.documentElement.lang = state.lang;
    try {
      localStorage.setItem("stillup_lang", state.lang);
    } catch (_) {
      // Ignore
    }

    $("lang-en").classList.toggle("is-active", state.lang === "en");
    $("lang-tr").classList.toggle("is-active", state.lang === "tr");

    for (const el of document.querySelectorAll("[data-i18n]")) {
      const key = el.getAttribute("data-i18n");
      if (key) el.textContent = t(key);
    }
    for (const el of document.querySelectorAll("[data-i18n-placeholder]")) {
      const key = el.getAttribute("data-i18n-placeholder");
      if (key) el.placeholder = t(key);
    }

    $("topbar-view-title").textContent = t(`nav_${state.activeView}`);
    $("btn-pause-stream-label").textContent = state.paused ? t("btn_resume_ui") : t("btn_pause_ui");
    renderTopbarState();
    renderInterfaceTelemetry(state.interfaceInfo);
    renderKpis();
    renderTargets();
    renderOverviewIncidents();
    renderLogs();
    renderReportsTable(state.reports);
    drawLatencyChart();
    drawJitterLossChart();
    drawBandwidthChart("overview-bandwidth-chart", "overview-bw-readout");
    drawBandwidthChart("bandwidth-chart", null);
    drawDiagPingChart();
    if (state.heatmapData) renderHeatmap(state.heatmapData);
    if (state.profiles.length > 0) populateProfileSelector(state.profiles, state.currentProfile);
  }

  /* ---------- Formatting Helpers ---------- */
  function formatTimeShort(iso) {
    if (!iso) return "—";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return iso;
    return d.toLocaleTimeString([], { hour12: false, hour: "2-digit", minute: "2-digit", second: "2-digit" });
  }

  function formatDateTimeLocal(iso) {
    if (!iso) return t("ongoing");
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return iso;
    return d.toLocaleString([], {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hour12: false,
    });
  }

  function formatDuration(sec) {
    if (sec === null || sec === undefined) return t("ongoing");
    const total = Math.max(0, Math.round(sec));
    const h = Math.floor(total / 3600);
    const m = Math.floor((total % 3600) / 60);
    const s = total % 60;
    if (h > 0) return `${h}h ${String(m).padStart(2, "0")}m ${String(s).padStart(2, "0")}s`;
    if (m > 0) return `${m}m ${String(s).padStart(2, "0")}s`;
    return `${s}s`;
  }

  function formatRate(bps) {
    if (bps === null || bps === undefined) return "—";
    let v = Math.max(0, Number(bps));
    const units = ["B/s", "KB/s", "MB/s", "GB/s"];
    for (const u of units) {
      if (v < 1024 || u === "GB/s") {
        return u === "B/s" ? `${Math.round(v)} ${u}` : `${v.toFixed(1)} ${u}`;
      }
      v /= 1024;
    }
    return `${v.toFixed(1)} GB/s`;
  }

  function formatBytes(bytes) {
    let v = Math.max(0, Number(bytes || 0));
    const units = ["B", "KB", "MB", "GB"];
    for (const u of units) {
      if (v < 1024 || u === "GB") {
        return u === "B" ? `${Math.round(v)} ${u}` : `${v.toFixed(1)} ${u}`;
      }
      v /= 1024;
    }
    return `${v.toFixed(1)} GB`;
  }

  function badgeClassForLevel(level) {
    const l = String(level || "").toUpperCase();
    if (l === "OK") return "badge badge-ok";
    if (l === "WARN" || l === "DEGRADED") return "badge badge-warn";
    if (l === "ERROR" || l === "ISP_OUTAGE" || l === "UNREACHABLE" || l === "TIMEOUT") return "badge badge-error";
    if (l === "LOCAL_OUTAGE") return "badge badge-local";
    if (l === "DNS_OUTAGE") return "badge badge-dns";
    return "badge badge-info";
  }

  function statusPillClass(classification) {
    if (classification === "OK") return "status-pill status-ok";
    if (classification === "DEGRADED" || classification === "DEGRADED_BURST") return "status-pill status-degraded";
    if (classification === "ISP_OUTAGE") return "status-pill status-isp";
    if (classification === "LOCAL_OUTAGE") return "status-pill status-local";
    if (classification === "DNS_OUTAGE") return "status-pill status-dns";
    return "status-pill status-idle";
  }

  /* ---------- Accessible Toast Notifications ---------- */
  function announceScreenReader(text) {
    if (typeof document.ariaNotify === "function") {
      try {
        document.ariaNotify(text);
        return;
      } catch (_) {
        // Fallback below
      }
    }
    const region = $("sr-announcer");
    if (region) {
      region.textContent = "";
      requestAnimationFrame(() => {
        region.textContent = text;
      });
    }
  }

  function showToast(message, kind = "ok", timeoutMs = 4200) {
    const container = $("toast-region");
    if (!container) return;

    const card = document.createElement("div");
    card.className = `toast-card ${kind === "warn" ? "toast-warn" : kind === "error" ? "toast-error" : ""}`;
    card.setAttribute("popover", "manual");

    const text = document.createElement("span");
    text.textContent = message;

    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "btn btn-sm btn-ghost";
    closeBtn.textContent = t("btn_close");
    closeBtn.addEventListener("click", () => dismissToast(card));

    card.append(text, closeBtn);
    container.appendChild(card);

    if (typeof card.showPopover === "function") {
      try {
        card.showPopover();
      } catch (_) {
        card.classList.add(":popover-open");
      }
    } else {
      card.classList.add(":popover-open");
    }

    announceScreenReader(message);

    let timer = setTimeout(() => dismissToast(card), timeoutMs);
    card.addEventListener("focusin", () => clearTimeout(timer));
    card.addEventListener("focusout", () => {
      timer = setTimeout(() => dismissToast(card), 2000);
    });
  }

  function dismissToast(card) {
    if (!card || !card.isConnected) return;
    if (typeof card.hidePopover === "function") {
      try {
        card.hidePopover();
      } catch (_) {
        // Ignore
      }
    }
    card.remove();
  }

  /* ---------- Native Dialog Helpers ---------- */
  function setupDialogFallbacks() {
    if (!("closedBy" in HTMLDialogElement.prototype)) {
      const outside = (e, dialog) => {
        const r = dialog.getBoundingClientRect();
        return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
      };
      for (const dialog of document.querySelectorAll('dialog[closedby="any"]')) {
        let pressedOutside = false;
        dialog.addEventListener("pointerdown", (e) => {
          pressedOutside = outside(e, dialog);
        });
        dialog.addEventListener("pointerup", (e) => {
          if (pressedOutside && outside(e, dialog)) dialog.close();
        });
      }
    }
    for (const dialog of document.querySelectorAll("dialog")) {
      dialog.addEventListener("close", () => {
        dialog.returnValue = "";
      });
    }
  }

  function askConfirmation(title, message) {
    return new Promise((resolve) => {
      const dialog = $("confirm-dialog");
      $("confirm-dialog-title").textContent = title;
      $("confirm-dialog-message").textContent = message;
      const onClose = () => {
        const accepted = dialog.returnValue === "confirm";
        dialog.removeEventListener("close", onClose);
        resolve(accepted);
      };
      dialog.addEventListener("close", onClose);
      dialog.showModal();
    });
  }

  /* ---------- API Helper ---------- */
  async function apiJson(url, options = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json", ...(options.headers || {}) },
      ...options,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.error || `Request failed (${res.status})`);
    }
    return data;
  }

  /* ---------- View Navigation ---------- */
  function switchView(viewName) {
    state.activeView = viewName;
    $("topbar-view-title").textContent = t(`nav_${viewName}`);

    for (const btn of document.querySelectorAll(".nav-item")) {
      const active = btn.dataset.view === viewName;
      btn.classList.toggle("is-active", active);
      if (active) btn.setAttribute("aria-current", "page");
      else btn.removeAttribute("aria-current");
    }

    for (const panel of document.querySelectorAll(".view-panel")) {
      const active = panel.id === `view-${viewName}`;
      panel.hidden = !active;
      panel.classList.toggle("is-active", active);
    }

    $("app-shell").classList.remove("is-mobile-open");

    if (viewName === "overview") {
      drawLatencyChart();
      drawJitterLossChart();
      drawBandwidthChart("overview-bandwidth-chart", "overview-bw-readout");
    }
    if (viewName === "diagnostics") {
      renderQuickTargets();
      drawDiagPingChart();
    }
    if (viewName === "apps") {
      drawBandwidthChart("bandwidth-chart", null);
      refreshApps();
    }
    if (viewName === "incidents") refreshIncidents();
    if (viewName === "reports") refreshReports();
    if (viewName === "settings") refreshDbStats();
  }

  function launchDiagFromTarget(target, mode) {
    $("diag-target").value = target;
    switchView("diagnostics");
    if (mode === "ping") startPing();
    else if (mode === "trace") startTraceroute();
  }

  /* ---------- Renderers ---------- */
  function renderTopbarState() {
    const btn = $("btn-toggle-monitor");
    const label = $("btn-toggle-monitor-label");
    if (state.running) {
      btn.className = "btn btn-destructive";
      label.textContent = t("btn_stop_monitor");
    } else {
      btn.className = "btn btn-accent";
      label.textContent = t("btn_start_monitor");
    }

    const modePill = $("probe-mode-pill");
    const modeText = $("probe-mode-text");
    modePill.classList.toggle("is-fallback", Boolean(state.usingTcpFallback));
    modeText.textContent = state.usingTcpFallback ? t("mode_tcp") : t("mode_icmp");
  }

  function renderInterfaceTelemetry(info) {
    if (info) state.interfaceInfo = info;
    const data = state.interfaceInfo;
    const pill = $("iface-telemetry-pill");
    const text = $("iface-telemetry-text");
    if (!pill || !text) return;
    if (!data || !data.interface_type) {
      pill.hidden = true;
      return;
    }
    const parts = [data.interface_type];
    if (data.link_speed_mbps !== null && data.link_speed_mbps !== undefined) {
      parts.push(`${data.link_speed_mbps} Mbps`);
    }
    if (data.wifi_signal_pct !== null && data.wifi_signal_pct !== undefined) {
      parts.push(`${data.wifi_signal_pct}%`);
    }
    if (data.is_up === false) {
      parts.push(t("iface_down"));
    }
    text.textContent = parts.join(" • ");
    pill.hidden = false;
  }

  function updateGlobalStatus(classification) {
    const pill = $("global-status-pill");
    const text = $("global-status-text");
    const cls = classification || (state.running ? "MONITORING" : "IDLE");
    pill.className = statusPillClass(cls);
    text.textContent = cls;
  }

  function renderKpis() {
    const s = state.summary24h || {};
    $("kpi-uptime").textContent = s.uptime_pct !== undefined ? `${Number(s.uptime_pct).toFixed(2)}%` : "—";
    $("kpi-uptime-sub").textContent = `${s.total_cycles ?? 0} ${state.lang === "tr" ? "döngü" : "cycles"}`;

    $("kpi-latency").textContent =
      s.avg_latency_ms !== null && s.avg_latency_ms !== undefined ? `${s.avg_latency_ms.toFixed(1)} ms` : "—";
    $("kpi-latency-p95").textContent =
      s.p95_latency_ms !== null && s.p95_latency_ms !== undefined ? `P95: ${s.p95_latency_ms.toFixed(1)} ms` : "P95: —";

    $("kpi-jitter").textContent =
      s.avg_jitter_ms !== null && s.avg_jitter_ms !== undefined ? `${s.avg_jitter_ms.toFixed(2)} ms` : "—";
    $("kpi-loss").textContent = s.avg_loss_pct !== undefined ? `${Number(s.avg_loss_pct).toFixed(2)}%` : "—";
    const outLbl = state.lang === "tr" ? "Kesinti" : "Outages";
    $("kpi-loss-sub").textContent = `${outLbl}: ${s.outage_count ?? 0} (${formatDuration(s.total_downtime_sec || 0)})`;

    if (state.appsSnapshot) {
      $("kpi-bandwidth").textContent = `DL ${formatRate(state.appsSnapshot.download_bps)}`;
      $("kpi-bandwidth-ul").textContent = `UL: ${formatRate(state.appsSnapshot.upload_bps)}`;
    }

    const dnsVal = $("kpi-dns");
    const dnsSub = $("kpi-dns-sub");
    if (dnsVal && dnsSub) {
      const dnsTargets = (state.targets || []).filter((item) => item.target_type === "dns");
      const reachableCount = dnsTargets.filter((item) => item.reachable !== false).length;
      if (state.dnsReachable === false) {
        dnsVal.textContent = t("dns_outage");
        dnsVal.className = "kpi-value mono";
        dnsSub.textContent = dnsTargets.length > 0 ? `0/${dnsTargets.length} ${t("dns_reachable")}` : t("dns_outage");
      } else if (state.dnsAvgRttMs !== null && state.dnsAvgRttMs !== undefined) {
        dnsVal.textContent = `${Number(state.dnsAvgRttMs).toFixed(1)} ms`;
        dnsVal.className = "kpi-value mono accent-ok";
        dnsSub.textContent =
          dnsTargets.length > 0 ? `${reachableCount}/${dnsTargets.length} ${t("dns_reachable")}` : t("dns_reachable");
      } else if (state.dnsReachable === true) {
        dnsVal.textContent = "OK";
        dnsVal.className = "kpi-value mono accent-ok";
        dnsSub.textContent = t("dns_reachable");
      } else {
        dnsVal.textContent = "—";
        dnsVal.className = "kpi-value mono";
        dnsSub.textContent = t("dns_waiting");
      }
    }
  }

  function renderTargets() {
    const grid = $("targets-grid");
    grid.replaceChildren();
    if (!state.targets || state.targets.length === 0) {
      const empty = document.createElement("div");
      empty.className = "empty-inline";
      empty.textContent = t("targets_waiting");
      grid.appendChild(empty);
      return;
    }

    let latestTs = null;
    for (const item of state.targets) {
      if (item.timestamp_utc) latestTs = item.timestamp_utc;
      if (item.target_type === "gateway") state.detectedGateway = item.target;

      const card = document.createElement("article");
      card.className = "target-card";

      const head = document.createElement("div");
      head.className = "target-head";

      const titleWrap = document.createElement("div");
      const nameEl = document.createElement("div");
      nameEl.className = "target-name mono";
      nameEl.textContent = item.target;
      const typeEl = document.createElement("div");
      typeEl.className = "target-type";
      typeEl.textContent = `${item.target_type}${item.probe_method ? ` • ${item.probe_method.toUpperCase()}` : ""}`;
      titleWrap.append(nameEl, typeEl);

      const status = item.status || (item.reachable === false ? "UNREACHABLE" : "OK");
      const badge = document.createElement("span");
      badge.className = badgeClassForLevel(status);
      badge.textContent = status;
      head.append(titleWrap, badge);

      const metrics = document.createElement("div");
      metrics.className = "target-metrics";

      const boxes = [
        ["RTT", item.rtt_ms !== null && item.rtt_ms !== undefined ? `${Number(item.rtt_ms).toFixed(1)} ms` : "N/A"],
        ["Jitter", item.jitter_ms !== null && item.jitter_ms !== undefined ? `${Number(item.jitter_ms).toFixed(2)} ms` : "N/A"],
        [state.lang === "tr" ? "Kayıp" : "Loss", `${Number(item.packet_loss_pct ?? 0).toFixed(1)}%`],
      ];
      for (const [k, v] of boxes) {
        const box = document.createElement("div");
        box.className = "metric-box";
        const kEl = document.createElement("span");
        kEl.className = "metric-k";
        kEl.textContent = k;
        const vEl = document.createElement("span");
        vEl.className = "metric-v mono";
        vEl.textContent = v;
        box.append(kEl, vEl);
        metrics.appendChild(box);
      }

      const actions = document.createElement("div");
      actions.className = "target-actions";
      const pingBtn = document.createElement("button");
      pingBtn.type = "button";
      pingBtn.className = "btn btn-sm btn-secondary";
      pingBtn.textContent = t("ping_btn");
      pingBtn.addEventListener("click", () => launchDiagFromTarget(item.target, "ping"));

      const traceBtn = document.createElement("button");
      traceBtn.type = "button";
      traceBtn.className = "btn btn-sm btn-ghost";
      traceBtn.textContent = t("trace_btn");
      traceBtn.addEventListener("click", () => launchDiagFromTarget(item.target, "trace"));

      actions.append(pingBtn, traceBtn);
      card.append(head, metrics, actions);
      grid.appendChild(card);
    }

    if (latestTs) {
      $("targets-updated-at").textContent = `${t("last_probe")}: ${formatTimeShort(latestTs)}`;
    }
  }

  function renderQuickTargets() {
    const wrap = $("diag-quick-targets");
    if (!wrap) return;
    const targets = [];
    if (state.detectedGateway) targets.push({ label: `GW (${state.detectedGateway})`, val: state.detectedGateway });
    for (const pub of state.config?.public_targets || ["1.1.1.1", "8.8.8.8"]) {
      if (!targets.some((x) => x.val === pub)) targets.push({ label: pub, val: pub });
    }
    for (const extra of ["1.1.1.1", "8.8.8.8"]) {
      if (!targets.some((x) => x.val === extra)) targets.push({ label: extra, val: extra });
    }

    wrap.replaceChildren();
    for (const item of targets) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip mono";
      btn.textContent = item.label;
      btn.addEventListener("click", () => {
        $("diag-target").value = item.val;
      });
      wrap.appendChild(btn);
    }
  }

  function createLogRowElement(entry) {
    const row = document.createElement("div");
    row.className = "log-row";

    const ts = document.createElement("span");
    ts.className = "log-ts";
    ts.textContent = formatTimeShort(entry.timestamp_utc);

    const lvl = document.createElement("span");
    lvl.className = badgeClassForLevel(entry.level);
    lvl.textContent = entry.level;

    const cat = document.createElement("span");
    cat.className = "log-cat";
    cat.textContent = `${entry.category}`;

    const msg = document.createElement("span");
    msg.className = "log-msg";
    msg.textContent = `[${entry.status}] ${entry.message}`;

    row.append(ts, lvl, cat, msg);
    return row;
  }

  function renderLogs() {
    $("nav-badge-logs").textContent = String(state.logs.length);

    const ovBox = $("overview-log-stream");
    const ovLevel = state.logFilter.overviewLevel;
    const ovFiltered = state.logs
      .filter((l) => ovLevel === "ALL" || l.level === ovLevel)
      .slice(-14);
    ovBox.replaceChildren(...ovFiltered.map(createLogRowElement));
    ovBox.scrollTop = ovBox.scrollHeight;

    const fullBox = $("full-log-stream");
    const { level, category, q } = state.logFilter;
    const qLower = q.trim().toLowerCase();
    const filtered = state.logs.filter((l) => {
      if (level !== "ALL" && l.level !== level) return false;
      if (category !== "ALL" && l.category !== category) return false;
      if (qLower && !`${l.status} ${l.category} ${l.message}`.toLowerCase().includes(qLower)) return false;
      return true;
    });
    $("logs-count-label").textContent =
      state.lang === "tr"
        ? `${state.logs.length} kayıttan ${filtered.length} tanesi gösteriliyor`
        : `Showing ${filtered.length} of ${state.logs.length} buffered entries`;
    fullBox.replaceChildren(...filtered.map(createLogRowElement));
    if ($("logs-autoscroll").checked) {
      fullBox.scrollTop = fullBox.scrollHeight;
    }
  }

  function renderOverviewIncidents() {
    const list = $("overview-incidents-list");
    const items = (state.incidents || []).slice(0, 6);
    $("nav-badge-incidents").textContent = String((state.incidents || []).length);

    list.replaceChildren();
    if (items.length === 0) {
      const empty = document.createElement("div");
      empty.className = "empty-inline";
      empty.textContent = t("no_incidents");
      list.appendChild(empty);
      return;
    }

    for (const inc of items) {
      const row = document.createElement("div");
      row.className = "incident-mini is-clickable";
      row.tabIndex = 0;
      row.setAttribute("role", "button");
      row.addEventListener("click", () => openIncidentDrawer(inc));
      row.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          openIncidentDrawer(inc);
        }
      });

      const left = document.createElement("div");
      const badge = document.createElement("span");
      badge.className = badgeClassForLevel(inc.incident_type === "DEGRADED_BURST" ? "WARN" : inc.incident_type);
      badge.textContent = inc.incident_type;

      const timeEl = document.createElement("div");
      timeEl.className = "muted mono";
      timeEl.style.fontSize = "11.5px";
      timeEl.style.marginTop = "4px";
      timeEl.textContent = `${formatDateTimeLocal(inc.started_at)} • ${formatDuration(inc.duration_sec)}`;
      left.append(badge, timeEl);

      const right = document.createElement("span");
      right.className = "mono";
      right.style.fontSize = "12px";
      right.textContent = inc.resolved ? t("resolved") : t("ongoing");

      row.append(left, right);
      list.appendChild(row);
    }
  }

  function renderApps(snapshot) {
    if (!snapshot) return;
    state.appsSnapshot = snapshot;
    $("nav-badge-apps").textContent = String((snapshot.apps || []).length);
    $("apps-dl-rate").textContent = formatRate(snapshot.download_bps);
    $("apps-ul-rate").textContent = formatRate(snapshot.upload_bps);
    $("apps-total-sockets").textContent = String(snapshot.total_active_connections ?? 0);
    $("apps-updated-sub").textContent = `${state.lang === "tr" ? "Güncellendi" : "Updated"}: ${formatTimeShort(snapshot.timestamp_utc)}`;

    const banner = $("apps-access-banner");
    if (snapshot.access_denied_count > 0) {
      banner.hidden = false;
      $("apps-access-text").textContent =
        state.lang === "tr"
          ? `${snapshot.access_denied_count} yüksek yetkili/sistem soketi gizlendi; tam süreç adları için Yönetici olarak çalıştırın.`
          : `${snapshot.access_denied_count} elevated/system socket(s) masked; run as Administrator for full process names.`;
    } else {
      banner.hidden = true;
    }

    const q = ($("apps-search").value || "").trim().toLowerCase();
    const tbody = $("apps-table-body");
    const rows = (snapshot.apps || []).filter((a) => {
      if (!q) return true;
      const hay = `${a.name} ${a.pid ?? ""} ${(a.remote_endpoints || []).join(" ")}`.toLowerCase();
      return hay.includes(q);
    });

    tbody.replaceChildren();
    if (rows.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 6;
      td.className = "empty-cell";
      td.textContent = state.lang === "tr" ? "Eşleşen aktif ağ bağlantısı yok." : "No matching active network connections.";
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }

    for (const a of rows) {
      const tr = document.createElement("tr");

      const th = document.createElement("th");
      th.scope = "row";
      th.textContent = a.name;

      const tdPid = document.createElement("td");
      tdPid.className = "num";
      tdPid.textContent = a.pid !== null && a.pid !== undefined ? String(a.pid) : "—";

      const tdProto = document.createElement("td");
      tdProto.className = "mono";
      tdProto.textContent = (a.protocols || []).join("/") || "—";

      const tdEst = document.createElement("td");
      tdEst.className = "num";
      tdEst.textContent = String(a.established_count);

      const tdTot = document.createElement("td");
      tdTot.className = "num";
      tdTot.textContent = String(a.total_connections);

      const tdEp = document.createElement("td");
      tdEp.className = "mono";
      tdEp.textContent = (a.remote_endpoints || []).join(", ") || "—";

      tr.append(th, tdPid, tdProto, tdEst, tdTot, tdEp);
      tbody.appendChild(tr);
    }
  }

  function renderIncidentsTable(incidents) {
    const tbody = $("incidents-table-body");
    const chips = $("incidents-sla-chips");

    const isp = incidents.filter((i) => i.incident_type === "ISP_OUTAGE").length;
    const local = incidents.filter((i) => i.incident_type === "LOCAL_OUTAGE").length;
    const dns = incidents.filter((i) => i.incident_type === "DNS_OUTAGE").length;
    const deg = incidents.filter((i) => i.incident_type === "DEGRADED_BURST").length;
    const downSec = incidents
      .filter((i) => i.incident_type !== "DEGRADED_BURST")
      .reduce((acc, i) => acc + (i.duration_sec || 0), 0);

    chips.replaceChildren();
    const chipLabels =
      state.lang === "tr"
        ? [`Toplam: ${incidents.length}`, `ISS: ${isp}`, `Yerel: ${local}`, `DNS: ${dns}`, `Yüksek Gecikme: ${deg}`, `Kesinti Süresi: ${formatDuration(downSec)}`]
        : [`Total: ${incidents.length}`, `ISP: ${isp}`, `Local: ${local}`, `DNS: ${dns}`, `Degraded: ${deg}`, `Downtime: ${formatDuration(downSec)}`];
    for (const text of chipLabels) {
      const chip = document.createElement("span");
      chip.className = "sla-chip";
      chip.textContent = text;
      chips.appendChild(chip);
    }

    tbody.replaceChildren();
    if (incidents.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 7;
      td.className = "empty-cell";
      td.textContent = t("inc_empty");
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }

    for (const inc of incidents) {
      const tr = document.createElement("tr");
      tr.className = "is-clickable";
      tr.tabIndex = 0;
      tr.addEventListener("click", () => openIncidentDrawer(inc));
      tr.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          openIncidentDrawer(inc);
        }
      });

      const th = document.createElement("th");
      th.scope = "row";
      th.className = "mono";
      th.textContent = formatDateTimeLocal(inc.started_at);

      const tdEnd = document.createElement("td");
      tdEnd.className = "mono";
      tdEnd.textContent = formatDateTimeLocal(inc.ended_at);

      const tdDur = document.createElement("td");
      tdDur.className = "num";
      tdDur.textContent = formatDuration(inc.duration_sec);

      const tdType = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = badgeClassForLevel(inc.incident_type === "DEGRADED_BURST" ? "WARN" : inc.incident_type);
      badge.textContent = inc.incident_type;
      tdType.appendChild(badge);

      const tdRtt = document.createElement("td");
      tdRtt.className = "num";
      tdRtt.textContent = inc.max_rtt_ms !== null && inc.max_rtt_ms !== undefined ? `${Number(inc.max_rtt_ms).toFixed(1)} ms` : "N/A";

      const tdLoss = document.createElement("td");
      tdLoss.className = "num";
      tdLoss.textContent = `${Number(inc.avg_loss_pct ?? 0).toFixed(1)}%`;

      const tdState = document.createElement("td");
      tdState.textContent = inc.resolved ? t("resolved") : t("ongoing");

      tr.append(th, tdEnd, tdDur, tdType, tdRtt, tdLoss, tdState);
      tbody.appendChild(tr);
    }
  }

  function renderLatestReportPreview(rep) {
    const card = $("latest-report-card");
    if (!card) return;
    if (!rep || !rep.files || !rep.files.png) {
      card.hidden = true;
      return;
    }

    $("latest-report-meta").textContent = `${rep.stem} • ${formatDateTimeLocal(rep.modified_utc)} • ${formatBytes(rep.total_bytes)}`;
    const img = $("latest-report-img");
    img.src = rep.files.png.url;
    img.onclick = () => openReportPreview(rep);

    const actions = $("latest-report-actions");
    actions.replaceChildren();

    const fsBtn = document.createElement("button");
    fsBtn.type = "button";
    fsBtn.className = "btn btn-sm btn-accent";
    fsBtn.textContent = t("btn_open_fullscreen");
    fsBtn.addEventListener("click", () => openReportPreview(rep));
    actions.appendChild(fsBtn);

    if (rep.files.html) {
      const aHtml = document.createElement("a");
      aHtml.href = rep.files.html.url;
      aHtml.target = "_blank";
      aHtml.rel = "noopener";
      aHtml.className = "btn btn-sm btn-secondary";
      aHtml.textContent = "HTML";
      actions.appendChild(aHtml);
    }
    if (rep.files.png) {
      const aPng = document.createElement("a");
      aPng.href = rep.files.png.url;
      aPng.download = rep.files.png.filename;
      aPng.className = "btn btn-sm btn-ghost";
      aPng.textContent = "PNG";
      actions.appendChild(aPng);
    }
    if (rep.files.md) {
      const aMd = document.createElement("a");
      aMd.href = rep.files.md.url;
      aMd.download = rep.files.md.filename;
      aMd.className = "btn btn-sm btn-ghost";
      aMd.textContent = "MD";
      actions.appendChild(aMd);
    }
    card.hidden = false;
  }

  function renderReportsTable(reports) {
    state.reports = reports || [];
    $("nav-badge-reports").textContent = String(state.reports.length);
    renderLatestReportPreview(state.reports[0] || null);
    const tbody = $("reports-table-body");
    tbody.replaceChildren();

    if (state.reports.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 4;
      td.className = "empty-cell";
      td.textContent = t("rep_empty");
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }

    for (const rep of state.reports) {
      const tr = document.createElement("tr");

      const th = document.createElement("th");
      th.scope = "row";
      th.className = "mono";
      th.textContent = rep.stem;

      const tdMod = document.createElement("td");
      tdMod.className = "mono";
      tdMod.textContent = formatDateTimeLocal(rep.modified_utc);

      const tdSize = document.createElement("td");
      tdSize.className = "num";
      tdSize.textContent = formatBytes(rep.total_bytes);

      const tdAct = document.createElement("td");
      const links = document.createElement("div");
      links.className = "action-links";

      if (rep.files.png) {
        const prevBtn = document.createElement("button");
        prevBtn.type = "button";
        prevBtn.className = "btn btn-sm btn-accent";
        prevBtn.textContent = t("preview_png");
        prevBtn.addEventListener("click", () => openReportPreview(rep));
        links.appendChild(prevBtn);
      }
      if (rep.files.html) {
        const aHtml = document.createElement("a");
        aHtml.href = rep.files.html.url;
        aHtml.target = "_blank";
        aHtml.rel = "noopener";
        aHtml.className = "btn btn-sm btn-secondary";
        aHtml.textContent = "HTML";
        links.appendChild(aHtml);
      }
      if (rep.files.md) {
        const aMd = document.createElement("a");
        aMd.href = rep.files.md.url;
        aMd.download = rep.files.md.filename;
        aMd.className = "btn btn-sm btn-ghost";
        aMd.textContent = "MD";
        links.appendChild(aMd);
      }
      if (rep.files.png) {
        const aPng = document.createElement("a");
        aPng.href = rep.files.png.url;
        aPng.download = rep.files.png.filename;
        aPng.className = "btn btn-sm btn-ghost";
        aPng.textContent = "PNG";
        links.appendChild(aPng);
      }

      tdAct.appendChild(links);
      tr.append(th, tdMod, tdSize, tdAct);
      tbody.appendChild(tr);
    }
  }

  function openReportPreview(rep) {
    const dialog = $("report-preview-dialog");
    $("report-preview-title").textContent = `${rep.stem}`;
    const img = $("report-preview-img");
    img.src = rep.files.png.url;

    const linksWrap = $("report-preview-links");
    linksWrap.replaceChildren();
    for (const [label, fileObj, isOpen] of [
      [t("open_html"), rep.files.html, true],
      [t("download_png"), rep.files.png, false],
      [t("download_md"), rep.files.md, false],
    ]) {
      if (!fileObj) continue;
      const a = document.createElement("a");
      a.href = fileObj.url;
      if (!isOpen) a.download = fileObj.filename;
      else {
        a.target = "_blank";
        a.rel = "noopener";
      }
      a.className = "btn btn-sm btn-secondary";
      a.textContent = label;
      linksWrap.appendChild(a);
    }
    dialog.showModal();
  }

  function populateSettingsForm(cfg) {
    if (!cfg) return;
    $("cfg-interval").value = cfg.probe_interval_sec;
    $("cfg-packets").value = cfg.packets_per_probe;
    $("cfg-timeout").value = cfg.timeout_sec;
    $("cfg-gateway").value = cfg.gateway;
    $("cfg-targets").value = (cfg.public_targets || []).join(", ");
    $("cfg-high-latency").value = cfg.thresholds?.high_latency_ms ?? 100;
    $("cfg-loss").value = cfg.thresholds?.packet_loss_pct ?? 5;
    $("cfg-fail-streak").value = cfg.thresholds?.outage_consecutive_failures ?? 3;
    $("cfg-rec-streak").value = cfg.thresholds?.recovery_consecutive_successes ?? 2;
    $("cfg-report-hours").value = cfg.scheduled_report_interval_hours;
    $("cfg-retention").value = cfg.retention_days;
    $("cfg-sla-target").value = cfg.sla_target_pct ?? 99.5;
    $("cfg-db-path").textContent = cfg.db_path;
    $("cfg-reports-dir").textContent = cfg.reports_dir;

    const alerts = cfg.alerts || {};
    $("cfg-alert-desktop").checked = alerts.desktop_notifications !== false;
    $("cfg-alert-sound").checked = Boolean(alerts.sound_enabled);
    $("cfg-alert-jitter").value = alerts.jitter_alert_ms ?? 30;
    $("cfg-alert-qh-start").value = alerts.quiet_hours_start || "";
    $("cfg-alert-qh-end").value = alerts.quiet_hours_end || "";
    $("cfg-alert-format").value = alerts.webhook_format || "generic";
    $("cfg-alert-webhook").value = alerts.webhook_url || "";
  }

  /* ---------- High-DPI Canvas Charts ---------- */
  function setupCanvasSize(canvas) {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(100, Math.floor(rect.width));
    const h = Math.max(80, Math.floor(rect.height));
    if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
      canvas.width = w * dpr;
      canvas.height = h * dpr;
    }
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w, h };
  }

  function drawLatencyChart() {
    const canvas = $("latency-chart");
    if (!canvas) return;
    const { ctx, w, h } = setupCanvasSize(canvas);
    ctx.clearRect(0, 0, w, h);

    const pts = state.points || [];
    const emptyEl = $("latency-empty");
    const readoutEl = $("latency-live-readout");
    if (pts.length === 0) {
      emptyEl.hidden = false;
      if (readoutEl) readoutEl.textContent = "—";
      return;
    }
    emptyEl.hidden = true;

    const latestPt = pts[pts.length - 1];
    if (readoutEl && latestPt) {
      const pubTxt = latestPt.public_rtt !== null ? `${latestPt.public_rtt} ms` : "N/A";
      const gwTxt = latestPt.gateway_rtt !== null ? `${latestPt.gateway_rtt} ms` : "N/A";
      readoutEl.textContent = `Public: ${pubTxt} • GW: ${gwTxt}`;
    }

    const pad = { left: 54, right: 18, top: 18, bottom: 28 };
    const cw = Math.max(20, w - pad.left - pad.right);
    const ch = Math.max(20, h - pad.top - pad.bottom);

    const threshMs = state.config?.thresholds?.high_latency_ms ?? 100;
    let maxRtt = threshMs * 1.15;
    for (const p of pts) {
      if (p.public_rtt !== null && p.public_rtt > maxRtt) maxRtt = p.public_rtt * 1.15;
      if (p.gateway_rtt !== null && p.gateway_rtt > maxRtt) maxRtt = p.gateway_rtt * 1.15;
    }
    maxRtt = Math.max(25, Math.ceil(maxRtt / 10) * 10);

    const tsList = pts.map((p) => new Date(p.ts).getTime());
    const dataMinTs = tsList[0];
    const dataMaxTs = Math.max(dataMinTs + 1000, tsList[tsList.length - 1]);
    const minTs = state.zoomRange ? Math.max(dataMinTs, state.zoomRange.minTs) : dataMinTs;
    const maxTs = state.zoomRange ? Math.min(dataMaxTs, state.zoomRange.maxTs) : dataMaxTs;
    const safeSpan = Math.max(1000, maxTs - minTs);
    const xForTs = (ts) => (pts.length === 1 ? pad.left + cw * 0.5 : pad.left + ((ts - minTs) / safeSpan) * cw);
    const xForIdx = (i) => xForTs(tsList[i]);
    const yForRtt = (v) => pad.top + ch - (Math.min(maxRtt, Math.max(0, v)) / maxRtt) * ch;

    ctx.strokeStyle = "rgba(148, 163, 184, 0.14)";
    ctx.lineWidth = 1;
    ctx.font = "11px 'Fira Code', Consolas, monospace";
    ctx.fillStyle = "#94A3B8";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    for (let i = 0; i <= 4; i++) {
      const val = (maxRtt * i) / 4;
      const y = yForRtt(val);
      ctx.beginPath();
      ctx.moveTo(pad.left, y);
      ctx.lineTo(pad.left + cw, y);
      ctx.stroke();
      ctx.fillText(`${Math.round(val)}ms`, pad.left - 8, y);
    }

    state.chartIncidentsRects = [];
    for (const inc of state.incidents || []) {
      const s = new Date(inc.started_at).getTime();
      const e = inc.ended_at ? new Date(inc.ended_at).getTime() : maxTs;
      if (e < minTs || s > maxTs) continue;
      const x1 = Math.max(pad.left, pad.left + ((s - minTs) / safeSpan) * cw);
      const x2 = Math.min(pad.left + cw, pad.left + ((e - minTs) / safeSpan) * cw);
      const bw = Math.max(4, x2 - x1);
      ctx.fillStyle =
        inc.incident_type === "ISP_OUTAGE"
          ? "rgba(239, 68, 68, 0.20)"
          : inc.incident_type === "LOCAL_OUTAGE"
            ? "rgba(249, 115, 22, 0.22)"
            : inc.incident_type === "DNS_OUTAGE"
              ? "rgba(168, 85, 247, 0.20)"
              : "rgba(245, 158, 11, 0.14)";
      ctx.fillRect(x1, pad.top, bw, ch);
      state.chartIncidentsRects.push({ x1, x2: x1 + bw, inc });
    }

    ctx.save();
    ctx.beginPath();
    ctx.rect(pad.left, pad.top, cw, ch);
    ctx.clip();

    // Threshold line
    const ty = yForRtt(threshMs);
    ctx.save();
    ctx.strokeStyle = "#F59E0B";
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    ctx.moveTo(pad.left, ty);
    ctx.lineTo(pad.left + cw, ty);
    ctx.stroke();
    ctx.restore();

    // Subtle area fill under Public RTT
    if (pts.length > 1) {
      const grad = ctx.createLinearGradient(0, pad.top, 0, pad.top + ch);
      grad.addColorStop(0, "rgba(56, 189, 248, 0.22)");
      grad.addColorStop(1, "rgba(56, 189, 248, 0.0)");
      ctx.fillStyle = grad;
      ctx.beginPath();
      let segStart = null;
      for (let i = 0; i < pts.length; i++) {
        const v = pts[i].public_rtt;
        const x = xForIdx(i);
        if (v === null || v === undefined) {
          if (segStart !== null) {
            ctx.lineTo(xForIdx(i - 1), pad.top + ch);
            ctx.lineTo(segStart, pad.top + ch);
            ctx.closePath();
            ctx.fill();
            ctx.beginPath();
            segStart = null;
          }
          continue;
        }
        const y = yForRtt(v);
        if (segStart === null) {
          segStart = x;
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }
      }
      if (segStart !== null) {
        ctx.lineTo(xForIdx(pts.length - 1), pad.top + ch);
        ctx.lineTo(segStart, pad.top + ch);
        ctx.closePath();
        ctx.fill();
      }
    }

    // Gateway RTT (dashed green)
    ctx.save();
    ctx.strokeStyle = "#22C55E";
    ctx.lineWidth = 1.6;
    ctx.setLineDash([5, 4]);
    ctx.beginPath();
    let started = false;
    for (let i = 0; i < pts.length; i++) {
      const v = pts[i].gateway_rtt;
      if (v === null || v === undefined) {
        started = false;
        continue;
      }
      const x = xForIdx(i);
      const y = yForRtt(v);
      if (!started) {
        ctx.moveTo(x, y);
        started = true;
      } else {
        ctx.lineTo(x, y);
      }
    }
    ctx.stroke();
    ctx.restore();

    // Public RTT (solid sky blue)
    ctx.strokeStyle = "#38BDF8";
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    started = false;
    for (let i = 0; i < pts.length; i++) {
      const v = pts[i].public_rtt;
      if (v === null || v === undefined) {
        started = false;
        continue;
      }
      const x = xForIdx(i);
      const y = yForRtt(v);
      if (!started) {
        ctx.moveTo(x, y);
        started = true;
      } else {
        ctx.lineTo(x, y);
      }
    }
    ctx.stroke();

    // Point markers for sparse series + latest beacon dot
    if (pts.length <= 30) {
      for (let i = 0; i < pts.length; i++) {
        if (pts[i].public_rtt !== null) {
          ctx.fillStyle = "#38BDF8";
          ctx.beginPath();
          ctx.arc(xForIdx(i), yForRtt(pts[i].public_rtt), 3, 0, Math.PI * 2);
          ctx.fill();
        }
        if (pts[i].gateway_rtt !== null) {
          ctx.fillStyle = "#22C55E";
          ctx.beginPath();
          ctx.arc(xForIdx(i), yForRtt(pts[i].gateway_rtt), 2.5, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }
    const lastIdx = pts.length - 1;
    if (pts[lastIdx].public_rtt !== null) {
      const lx = xForIdx(lastIdx);
      const ly = yForRtt(pts[lastIdx].public_rtt);
      ctx.fillStyle = "rgba(56, 189, 248, 0.3)";
      ctx.beginPath();
      ctx.arc(lx, ly, 7, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#38BDF8";
      ctx.beginPath();
      ctx.arc(lx, ly, 3.8, 0, Math.PI * 2);
      ctx.fill();
    }

    // Per-target overlay lines
    const perTargetEntries = Object.entries(state.perTarget || {});
    perTargetEntries.forEach(([tName, series], idx) => {
      if (state.hiddenTargets.has(tName) || !series || series.length === 0) return;
      const color = TARGET_PALETTE[idx % TARGET_PALETTE.length];
      ctx.strokeStyle = color;
      ctx.lineWidth = 1.5;
      ctx.globalAlpha = 0.85;
      ctx.beginPath();
      let started = false;
      for (const pt of series) {
        if (pt.rtt === null || pt.rtt === undefined) {
          started = false;
          continue;
        }
        const ts = new Date(pt.ts).getTime();
        if (ts < minTs - safeSpan || ts > maxTs + safeSpan) continue;
        const x = xForTs(ts);
        const y = yForRtt(pt.rtt);
        if (!started) {
          ctx.moveTo(x, y);
          started = true;
        } else {
          ctx.lineTo(x, y);
        }
      }
      ctx.stroke();
      ctx.globalAlpha = 1;
    });

    ctx.restore();

    // X-axis time labels
    ctx.fillStyle = "#94A3B8";
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    const ticks = Math.min(5, pts.length);
    for (let i = 0; i < ticks; i++) {
      const ts = ticks === 1 ? minTs : minTs + (i * safeSpan) / (ticks - 1);
      const x = ticks === 1 ? pad.left + cw * 0.5 : pad.left + (i * cw) / (ticks - 1);
      ctx.fillText(formatTimeShort(new Date(ts).toISOString()), x, pad.top + ch + 8);
    }

    if (state.hoverPointIdx !== null && pts[state.hoverPointIdx]) {
      const p = pts[state.hoverPointIdx];
      const hx = xForIdx(state.hoverPointIdx);
      ctx.save();
      ctx.strokeStyle = "rgba(248, 250, 252, 0.45)";
      ctx.setLineDash([3, 3]);
      ctx.beginPath();
      ctx.moveTo(hx, pad.top);
      ctx.lineTo(hx, pad.top + ch);
      ctx.stroke();
      ctx.restore();
      if (p.public_rtt !== null) {
        ctx.fillStyle = "#F8FAFC";
        ctx.beginPath();
        ctx.arc(hx, yForRtt(p.public_rtt), 4.5, 0, Math.PI * 2);
        ctx.fill();
      }
    }
  }

  function drawJitterLossChart() {
    const canvas = $("jitter-loss-chart");
    if (!canvas) return;
    const { ctx, w, h } = setupCanvasSize(canvas);
    ctx.clearRect(0, 0, w, h);

    const pts = state.points || [];
    const emptyEl = $("jitter-loss-empty");
    const readoutEl = $("jitter-loss-readout");
    if (pts.length === 0) {
      emptyEl.hidden = false;
      if (readoutEl) readoutEl.textContent = "—";
      return;
    }
    emptyEl.hidden = true;

    const latest = pts[pts.length - 1];
    if (readoutEl && latest) {
      const jStr = latest.jitter !== null && latest.jitter !== undefined ? `${latest.jitter} ms` : "N/A";
      readoutEl.textContent = `Jitter: ${jStr} • Loss: ${latest.loss ?? 0}%`;
    }

    const pad = { left: 48, right: 42, top: 14, bottom: 24 };
    const cw = Math.max(20, w - pad.left - pad.right);
    const ch = Math.max(20, h - pad.top - pad.bottom);

    let maxJit = 10;
    for (const p of pts) {
      if (p.jitter !== null && p.jitter !== undefined && p.jitter > maxJit) {
        maxJit = p.jitter * 1.25;
      }
    }
    maxJit = Math.max(10, Math.ceil(maxJit / 5) * 5);

    const tsList = pts.map((p) => new Date(p.ts).getTime());
    const minTs = tsList[0];
    const maxTs = Math.max(minTs + 1000, tsList[tsList.length - 1]);
    const xForIdx = (i) =>
      pts.length === 1 ? pad.left + cw * 0.5 : pad.left + ((tsList[i] - minTs) / (maxTs - minTs)) * cw;
    const yForJit = (v) => pad.top + ch - (Math.min(maxJit, Math.max(0, v)) / maxJit) * ch;

    ctx.strokeStyle = "rgba(148, 163, 184, 0.14)";
    ctx.lineWidth = 1;
    ctx.font = "11px 'Fira Code', Consolas, monospace";
    ctx.fillStyle = "#94A3B8";
    ctx.textBaseline = "middle";
    for (let i = 0; i <= 3; i++) {
      const val = (maxJit * i) / 3;
      const y = yForJit(val);
      ctx.beginPath();
      ctx.moveTo(pad.left, y);
      ctx.lineTo(pad.left + cw, y);
      ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(`${Math.round(val)}ms`, pad.left - 6, y);
      ctx.textAlign = "left";
      ctx.fillText(`${Math.round((100 * i) / 3)}%`, pad.left + cw + 6, y);
    }

    // Packet loss bars
    const barW = Math.max(3, Math.min(10, cw / Math.max(pts.length, 1)));
    ctx.fillStyle = "rgba(239, 68, 68, 0.55)";
    for (let i = 0; i < pts.length; i++) {
      const loss = pts[i].loss || 0;
      if (loss <= 0) continue;
      const bh = (Math.min(100, loss) / 100) * ch;
      ctx.fillRect(xForIdx(i) - barW / 2, pad.top + ch - bh, barW, bh);
    }

    // Jitter line (#A78BFA)
    ctx.strokeStyle = "#A78BFA";
    ctx.lineWidth = 2;
    ctx.beginPath();
    let started = false;
    for (let i = 0; i < pts.length; i++) {
      const v = pts[i].jitter;
      if (v === null || v === undefined) {
        started = false;
        continue;
      }
      const x = xForIdx(i);
      const y = yForJit(v);
      if (!started) {
        ctx.moveTo(x, y);
        started = true;
      } else {
        ctx.lineTo(x, y);
      }
    }
    ctx.stroke();

    if (pts.length <= 30) {
      ctx.fillStyle = "#A78BFA";
      for (let i = 0; i < pts.length; i++) {
        if (pts[i].jitter !== null && pts[i].jitter !== undefined) {
          ctx.beginPath();
          ctx.arc(xForIdx(i), yForJit(pts[i].jitter), 3, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }

    ctx.fillStyle = "#94A3B8";
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    const ticks = Math.min(4, pts.length);
    for (let i = 0; i < ticks; i++) {
      const idx = ticks === 1 ? 0 : Math.floor((i * (pts.length - 1)) / (ticks - 1));
      ctx.fillText(formatTimeShort(pts[idx].ts), xForIdx(idx), pad.top + ch + 6);
    }
  }

  function drawBandwidthChart(canvasId, readoutId) {
    const canvas = $(canvasId);
    if (!canvas) return;
    const { ctx, w, h } = setupCanvasSize(canvas);
    ctx.clearRect(0, 0, w, h);

    const hist = state.throughputHistory || [];
    const readoutEl = readoutId ? $(readoutId) : null;
    if (hist.length > 0 && readoutEl) {
      const last = hist[hist.length - 1];
      readoutEl.textContent = `DL ${formatRate(last.download_bps)} • UL ${formatRate(last.upload_bps)}`;
    }

    if (hist.length < 2) {
      ctx.fillStyle = "#94A3B8";
      ctx.font = "12px 'Fira Sans', sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(t("bw_collecting"), w / 2, h / 2);
      return;
    }

    const pad = { left: 78, right: 16, top: 14, bottom: 20 };
    const cw = Math.max(20, w - pad.left - pad.right);
    const ch = Math.max(20, h - pad.top - pad.bottom);

    let maxBps = 1024;
    for (const s of hist) {
      maxBps = Math.max(maxBps, s.download_bps || 0, s.upload_bps || 0);
    }

    const drawSeries = (key, color, fillRgba) => {
      ctx.strokeStyle = color;
      ctx.lineWidth = 2;
      ctx.beginPath();
      let started = false;
      let firstX = pad.left;
      let lastX = pad.left;
      for (let i = 0; i < hist.length; i++) {
        const val = hist[i][key];
        if (val === null || val === undefined) continue;
        const x = pad.left + (i / (hist.length - 1)) * cw;
        const y = pad.top + ch - (val / maxBps) * ch;
        if (!started) {
          ctx.moveTo(x, y);
          firstX = x;
          started = true;
        } else {
          ctx.lineTo(x, y);
        }
        lastX = x;
      }
      ctx.stroke();

      if (started && fillRgba) {
        ctx.lineTo(lastX, pad.top + ch);
        ctx.lineTo(firstX, pad.top + ch);
        ctx.closePath();
        ctx.fillStyle = fillRgba;
        ctx.fill();
      }
    };

    ctx.strokeStyle = "rgba(148, 163, 184, 0.12)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.left, pad.top);
    ctx.lineTo(pad.left + cw, pad.top);
    ctx.moveTo(pad.left, pad.top + ch);
    ctx.lineTo(pad.left + cw, pad.top + ch);
    ctx.stroke();

    ctx.fillStyle = "#94A3B8";
    ctx.font = "11px 'Fira Code', Consolas, monospace";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    ctx.fillText(formatRate(maxBps), pad.left - 8, pad.top + 6);
    ctx.fillText("0 B/s", pad.left - 8, pad.top + ch);

    drawSeries("download_bps", "#38BDF8", "rgba(56, 189, 248, 0.14)");
    drawSeries("upload_bps", "#22C55E", "rgba(34, 197, 94, 0.10)");
  }

  function drawDiagPingChart() {
    const canvas = $("diag-ping-chart");
    if (!canvas) return;
    const { ctx, w, h } = setupCanvasSize(canvas);
    ctx.clearRect(0, 0, w, h);

    const samples = state.diagPingSamples || [];
    if (samples.length === 0) {
      ctx.fillStyle = "#94A3B8";
      ctx.font = "12px 'Fira Sans', sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(t("diag_ping_waiting"), w / 2, h / 2);
      return;
    }

    const pad = { left: 52, right: 16, top: 14, bottom: 22 };
    const cw = Math.max(20, w - pad.left - pad.right);
    const ch = Math.max(20, h - pad.top - pad.bottom);

    let maxRtt = 25;
    for (const s of samples) {
      if (s.rtt_ms !== null && s.rtt_ms > maxRtt) maxRtt = s.rtt_ms * 1.2;
    }
    maxRtt = Math.ceil(maxRtt / 10) * 10;

    const xFor = (i) =>
      samples.length === 1 ? pad.left + cw * 0.5 : pad.left + (i / (samples.length - 1)) * cw;
    const yFor = (v) => pad.top + ch - (Math.min(maxRtt, Math.max(0, v)) / maxRtt) * ch;

    ctx.fillStyle = "#94A3B8";
    ctx.font = "11px 'Fira Code', Consolas, monospace";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    ctx.fillText(`${maxRtt}ms`, pad.left - 8, pad.top + 6);
    ctx.fillText("0ms", pad.left - 8, pad.top + ch);

    ctx.strokeStyle = "#38BDF8";
    ctx.lineWidth = 2;
    ctx.beginPath();
    let started = false;
    for (let i = 0; i < samples.length; i++) {
      const s = samples[i];
      if (!s.reachable || s.rtt_ms === null) {
        started = false;
        continue;
      }
      const x = xFor(i);
      const y = yFor(s.rtt_ms);
      if (!started) {
        ctx.moveTo(x, y);
        started = true;
      } else {
        ctx.lineTo(x, y);
      }
    }
    ctx.stroke();

    for (let i = 0; i < samples.length; i++) {
      const s = samples[i];
      const x = xFor(i);
      if (s.reachable && s.rtt_ms !== null) {
        ctx.fillStyle = "#22C55E";
        ctx.beginPath();
        ctx.arc(x, yFor(s.rtt_ms), 3.5, 0, Math.PI * 2);
        ctx.fill();
      } else {
        ctx.fillStyle = "#EF4444";
        ctx.fillRect(x - 3, pad.top + ch - 8, 6, 8);
      }
    }
  }

  /* ---------- Diagnostics SSE Runners ---------- */
  function stopPing() {
    if (state.diagPingEs) {
      state.diagPingEs.close();
      state.diagPingEs = null;
    }
    $("btn-run-ping").hidden = false;
    $("btn-stop-ping").hidden = true;
  }

  function startPing() {
    const target = ($("diag-target").value || "").trim();
    if (!target) {
      showToast("Target IP / host required.", "warn");
      return;
    }
    stopPing();
    state.diagPingSamples = [];
    $("diag-ping-body").replaceChildren();
    $("btn-run-ping").hidden = true;
    $("btn-stop-ping").hidden = false;

    const summaryWrap = $("diag-ping-summary");
    summaryWrap.replaceChildren();
    const chip = document.createElement("span");
    chip.className = "sla-chip";
    chip.textContent = t("pinging");
    summaryWrap.appendChild(chip);
    drawDiagPingChart();

    const count = $("diag-ping-count").value;
    const url = `/api/diagnostics/ping?target=${encodeURIComponent(target)}&count=${encodeURIComponent(count)}&timeout=2.0`;
    const es = new EventSource(url);
    state.diagPingEs = es;

    es.addEventListener("sample", (e) => {
      const s = JSON.parse(e.data);
      state.diagPingSamples.push(s);

      const tr = document.createElement("tr");
      const th = document.createElement("th");
      th.scope = "row";
      th.className = "num";
      th.textContent = String(s.seq);

      const tdTarget = document.createElement("td");
      tdTarget.className = "mono";
      tdTarget.textContent = s.target;

      const tdMethod = document.createElement("td");
      tdMethod.className = "mono";
      tdMethod.textContent = String(s.method || "icmp").toUpperCase();

      const tdRtt = document.createElement("td");
      tdRtt.className = "num";
      tdRtt.textContent = s.reachable && s.rtt_ms !== null ? `${Number(s.rtt_ms).toFixed(2)} ms` : "—";

      const tdStatus = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = badgeClassForLevel(s.reachable ? "OK" : "ERROR");
      badge.textContent = s.reachable ? "OK" : t("timeout");
      tdStatus.appendChild(badge);

      tr.append(th, tdTarget, tdMethod, tdRtt, tdStatus);
      $("diag-ping-body").appendChild(tr);
      drawDiagPingChart();
    });

    es.addEventListener("done", (e) => {
      const sum = JSON.parse(e.data);
      summaryWrap.replaceChildren();
      const items = [
        `${sum.received}/${sum.sent}`,
        `Loss: ${sum.loss_pct}%`,
        `Min: ${sum.min_ms ?? "N/A"} ms`,
        `Avg: ${sum.avg_ms ?? "N/A"} ms`,
        `Max: ${sum.max_ms ?? "N/A"} ms`,
        `Jitter: ${sum.jitter_ms ?? "N/A"} ms`,
      ];
      for (const txt of items) {
        const c = document.createElement("span");
        c.className = "sla-chip";
        c.textContent = txt;
        summaryWrap.appendChild(c);
      }
      stopPing();
    });

    es.onerror = () => {
      if (state.diagPingEs) {
        stopPing();
        if (state.diagPingSamples.length === 0) {
          showToast("Ping failed. Check target IP/hostname.", "error");
        }
      }
    };
  }

  function stopTraceroute(userCancelled = false) {
    if (state.diagTraceEs) {
      state.diagTraceEs.close();
      state.diagTraceEs = null;
    }
    $("btn-run-trace").hidden = false;
    $("btn-stop-trace").hidden = true;
    if (userCancelled) {
      $("diag-trace-status").textContent = t("cancelled");
    }
  }

  function startTraceroute() {
    const target = ($("diag-target").value || "").trim();
    if (!target) {
      showToast("Target IP / host required.", "warn");
      return;
    }
    stopTraceroute(false);
    state.diagHopsCount = 0;
    $("diag-trace-body").replaceChildren();
    $("btn-run-trace").hidden = true;
    $("btn-stop-trace").hidden = false;
    $("diag-trace-status").textContent = t("tracing");

    const maxHops = $("diag-trace-hops").value;
    const resolve = $("diag-trace-resolve").checked ? "true" : "false";
    const url = `/api/diagnostics/traceroute?target=${encodeURIComponent(target)}&max_hops=${encodeURIComponent(maxHops)}&timeout=2.0&resolve=${resolve}`;
    const es = new EventSource(url);
    state.diagTraceEs = es;

    es.addEventListener("hop", (e) => {
      const h = JSON.parse(e.data);
      state.diagHopsCount += 1;

      const tr = document.createElement("tr");
      const th = document.createElement("th");
      th.scope = "row";
      th.className = "num";
      th.textContent = String(h.hop);

      const tdIp = document.createElement("td");
      tdIp.className = "mono";
      tdIp.textContent = h.ip || "*";

      const rtts = h.rtts_ms || [];
      const tdR1 = document.createElement("td");
      tdR1.className = "num";
      tdR1.textContent = rtts[0] !== undefined && rtts[0] !== null ? `${rtts[0]} ms` : "*";

      const tdR2 = document.createElement("td");
      tdR2.className = "num";
      tdR2.textContent = rtts[1] !== undefined && rtts[1] !== null ? `${rtts[1]} ms` : "*";

      const tdR3 = document.createElement("td");
      tdR3.className = "num";
      tdR3.textContent = rtts[2] !== undefined && rtts[2] !== null ? `${rtts[2]} ms` : "*";

      const tdAvg = document.createElement("td");
      tdAvg.className = "num";
      tdAvg.textContent = h.avg_rtt_ms !== null && h.avg_rtt_ms !== undefined ? `${h.avg_rtt_ms} ms` : "—";

      const tdStatus = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = badgeClassForLevel(h.timed_out ? "WARN" : "OK");
      badge.textContent = h.timed_out ? t("timeout") : "OK";
      tdStatus.appendChild(badge);

      tr.append(th, tdIp, tdR1, tdR2, tdR3, tdAvg, tdStatus);
      $("diag-trace-body").appendChild(tr);
    });

    es.addEventListener("done", (e) => {
      const d = JSON.parse(e.data);
      $("diag-trace-status").textContent = `${t("complete")} (${d.total_hops} hops)`;
      stopTraceroute(false);
    });

    es.onerror = () => {
      if (state.diagTraceEs) {
        stopTraceroute(false);
        if (state.diagHopsCount === 0) {
          $("diag-trace-status").textContent = "Error";
          showToast("Traceroute failed. Check target IP/hostname.", "error");
        }
      }
    };
  }

  function formatMsCell(val) {
    return val !== null && val !== undefined ? `${Number(val).toFixed(1)} ms` : "—";
  }

  function stopMtr(userCancelled = false) {
    if (state.diagMtrEs) {
      state.diagMtrEs.close();
      state.diagMtrEs = null;
    }
    $("btn-run-mtr").hidden = false;
    $("btn-stop-mtr").hidden = true;
    if (userCancelled) {
      $("diag-mtr-status").textContent = t("cancelled");
    }
  }

  function renderMtrHops(hops) {
    const tbody = $("diag-mtr-body");
    tbody.replaceChildren();
    if (!hops || hops.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 7;
      td.className = "empty-cell";
      td.textContent = t("diag_mtr_empty");
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }

    for (const h of hops) {
      const tr = document.createElement("tr");

      const th = document.createElement("th");
      th.scope = "row";
      th.className = "num";
      th.textContent = String(h.hop ?? "");

      const tdIp = document.createElement("td");
      tdIp.className = "mono";
      tdIp.textContent = h.ip || "*";

      const tdLoss = document.createElement("td");
      tdLoss.className = "num";
      const lossPct = Number(h.loss_pct ?? 0);
      const lossBadge = document.createElement("span");
      lossBadge.className = badgeClassForLevel(lossPct >= 50 ? "ERROR" : lossPct > 0 ? "WARN" : "OK");
      lossBadge.textContent = `${lossPct.toFixed(0)}%`;
      tdLoss.appendChild(lossBadge);

      const tdLast = document.createElement("td");
      tdLast.className = "num";
      tdLast.textContent = formatMsCell(h.last_ms);

      const tdAvg = document.createElement("td");
      tdAvg.className = "num";
      tdAvg.textContent = formatMsCell(h.avg_ms);

      const tdBest = document.createElement("td");
      tdBest.className = "num";
      tdBest.textContent = formatMsCell(h.best_ms);

      const tdWorst = document.createElement("td");
      tdWorst.className = "num";
      tdWorst.textContent = formatMsCell(h.worst_ms);

      tr.append(th, tdIp, tdLoss, tdLast, tdAvg, tdBest, tdWorst);
      tbody.appendChild(tr);
    }
  }

  function startMtr() {
    const target = ($("diag-target").value || "").trim();
    if (!target) {
      showToast("Target IP / host required.", "warn");
      return;
    }
    stopMtr(false);
    state.diagMtrUpdates = 0;
    $("diag-mtr-body").replaceChildren();
    $("btn-run-mtr").hidden = true;
    $("btn-stop-mtr").hidden = false;
    $("diag-mtr-status").textContent = t("mtr_running");

    const cycles = $("diag-mtr-cycles").value;
    const maxHops = $("diag-mtr-hops").value;
    const url = `/api/diagnostics/mtr?target=${encodeURIComponent(target)}&cycles=${encodeURIComponent(cycles)}&max_hops=${encodeURIComponent(maxHops)}`;
    const es = new EventSource(url);
    state.diagMtrEs = es;

    es.addEventListener("start", (e) => {
      try {
        const d = JSON.parse(e.data);
        $("diag-mtr-status").textContent = `${t("mtr_cycle")} 0/${d.total_cycles ?? cycles}`;
      } catch (_) {
        $("diag-mtr-status").textContent = t("mtr_running");
      }
    });

    es.addEventListener("update", (e) => {
      const d = JSON.parse(e.data);
      state.diagMtrUpdates += 1;
      $("diag-mtr-status").textContent = `${t("mtr_cycle")} ${d.cycle ?? state.diagMtrUpdates}/${d.total_cycles ?? cycles}`;
      renderMtrHops(d.hops || []);
    });

    es.addEventListener("done", (e) => {
      try {
        const d = JSON.parse(e.data);
        if (d.hops) renderMtrHops(d.hops);
        const total = d.total_cycles ?? d.cycles_completed ?? cycles;
        $("diag-mtr-status").textContent = `${t("complete")} (${total})`;
      } catch (_) {
        $("diag-mtr-status").textContent = t("complete");
      }
      stopMtr(false);
    });

    es.onerror = () => {
      if (state.diagMtrEs) {
        stopMtr(false);
        if (state.diagMtrUpdates === 0) {
          $("diag-mtr-status").textContent = "Error";
          showToast("MTR failed. Check target IP/hostname.", "error");
        }
      }
    };
  }

  function gradeBadgeClass(grade) {
    const g = String(grade || "").toUpperCase();
    if (g.startsWith("A")) return "bb-grade-badge mono grade-a";
    if (g.startsWith("B")) return "bb-grade-badge mono grade-b";
    if (g.startsWith("C")) return "bb-grade-badge mono grade-c";
    if (g.startsWith("D")) return "bb-grade-badge mono grade-d";
    if (g.startsWith("F")) return "bb-grade-badge mono grade-f";
    return "bb-grade-badge mono";
  }

  function setBbPhasePills(activePhase) {
    const order = ["idle", "download", "upload", "done"];
    const activeIdx = order.indexOf(activePhase);
    for (let i = 0; i < order.length; i++) {
      const pill = $(`bb-pill-${order[i] === "download" ? "download" : order[i] === "upload" ? "upload" : order[i]}`);
      if (!pill) continue;
      pill.classList.remove("is-active", "is-done");
      if (activePhase === "done") {
        pill.classList.add("is-done");
      } else if (i < activeIdx) {
        pill.classList.add("is-done");
      } else if (i === activeIdx) {
        pill.classList.add("is-active");
      }
    }
  }

  function setBbProgress(pct) {
    const clamped = Math.max(0, Math.min(100, Math.round(Number(pct || 0))));
    $("diag-bb-progress-fill").style.width = `${clamped}%`;
    $("diag-bb-timer").textContent = `${clamped}%`;
    $("diag-bb-progressbar").setAttribute("aria-valuenow", String(clamped));
  }

  function drawDiagBbChart() {
    const canvas = $("diag-bb-chart");
    if (!canvas) return;
    const { ctx, w, h } = setupCanvasSize(canvas);
    ctx.clearRect(0, 0, w, h);

    const samples = state.diagBbSamples || [];
    if (samples.length === 0) {
      ctx.fillStyle = "#94A3B8";
      ctx.font = "12px 'Fira Sans', sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(t("bb_chart_waiting"), w / 2, h / 2);
      return;
    }

    const pad = { left: 52, right: 16, top: 14, bottom: 22 };
    const cw = Math.max(20, w - pad.left - pad.right);
    const ch = Math.max(20, h - pad.top - pad.bottom);

    let maxRtt = 30;
    for (const s of samples) {
      if (s.rtt_ms !== null && s.rtt_ms > maxRtt) maxRtt = s.rtt_ms * 1.2;
    }
    maxRtt = Math.ceil(maxRtt / 10) * 10;

    const xFor = (i) => (samples.length === 1 ? pad.left + cw * 0.5 : pad.left + (i / (samples.length - 1)) * cw);
    const yFor = (v) => pad.top + ch - (Math.min(maxRtt, Math.max(0, v)) / maxRtt) * ch;

    // Phase background bands
    const bandW = samples.length === 1 ? cw : cw / (samples.length - 1);
    for (let i = 0; i < samples.length; i++) {
      const ph = samples[i].phase;
      ctx.fillStyle =
        ph === "download"
          ? "rgba(56, 189, 248, 0.10)"
          : ph === "upload"
            ? "rgba(34, 197, 94, 0.10)"
            : "rgba(148, 163, 184, 0.06)";
      const x0 = Math.max(pad.left, xFor(i) - bandW * 0.5);
      const x1 = Math.min(pad.left + cw, xFor(i) + bandW * 0.5);
      ctx.fillRect(x0, pad.top, Math.max(2, x1 - x0), ch);
    }

    ctx.fillStyle = "#94A3B8";
    ctx.font = "11px 'Fira Code', Consolas, monospace";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    ctx.fillText(`${maxRtt}ms`, pad.left - 8, pad.top + 6);
    ctx.fillText("0ms", pad.left - 8, pad.top + ch);

    ctx.strokeStyle = "#F59E0B";
    ctx.lineWidth = 2;
    ctx.beginPath();
    let started = false;
    for (let i = 0; i < samples.length; i++) {
      const s = samples[i];
      if (s.rtt_ms === null || s.rtt_ms === undefined) {
        started = false;
        continue;
      }
      const x = xFor(i);
      const y = yFor(s.rtt_ms);
      if (!started) {
        ctx.moveTo(x, y);
        started = true;
      } else {
        ctx.lineTo(x, y);
      }
    }
    ctx.stroke();

    const last = samples[samples.length - 1];
    if (last) {
      ctx.fillStyle = "#F8FAFC";
      ctx.textAlign = "left";
      ctx.textBaseline = "top";
      const speedTxt =
        last.phase === "download"
          ? `DL ${Number(last.dl_mbps || 0).toFixed(1)} Mbps`
          : last.phase === "upload"
            ? `UL ${Number(last.ul_mbps || 0).toFixed(1)} Mbps`
            : t("bb_phase_idle");
      const rttTxt = last.rtt_ms !== null && last.rtt_ms !== undefined ? `${last.rtt_ms} ms` : "Timeout";
      ctx.fillText(`${rttTxt} • ${speedTxt}`, pad.left + 8, pad.top + 4);
    }
  }

  function applyBufferbloatData(d) {
    if (d.progress !== undefined || d.progress_pct !== undefined) {
      setBbProgress(d.progress_pct ?? d.progress);
    }
    if (d.phase) {
      setBbPhasePills(d.phase);
    }
    if (d.idle_rtt_ms !== undefined) {
      state.diagBbIdleRtt = d.idle_rtt_ms !== null ? Number(d.idle_rtt_ms) : null;
      $("bb-idle-rtt").textContent = d.idle_rtt_ms !== null ? `${Number(d.idle_rtt_ms).toFixed(1)} ms` : "—";
    }
    if (d.idle_jitter_ms !== undefined) {
      $("bb-idle-jitter").textContent =
        d.idle_jitter_ms !== null ? `Jitter: ${Number(d.idle_jitter_ms).toFixed(2)} ms` : "Jitter: —";
    }
    if (d.download_mbps !== undefined) {
      const peakStr = d.dl_peak_mbps ? ` (Peak ${Number(d.dl_peak_mbps).toFixed(1)})` : "";
      $("bb-download-mbps").textContent =
        d.download_mbps !== null ? `${Number(d.download_mbps).toFixed(1)} Mbps${peakStr}` : "—";
    }
    if (d.dl_loaded_rtt_ms !== undefined || d.dl_delta_ms !== undefined) {
      const rStr = d.dl_loaded_rtt_ms !== null && d.dl_loaded_rtt_ms !== undefined ? `${Number(d.dl_loaded_rtt_ms).toFixed(1)} ms` : "—";
      const dStr = d.dl_delta_ms !== null && d.dl_delta_ms !== undefined ? `+${Number(d.dl_delta_ms).toFixed(1)} ms` : "—";
      const gStr = d.dl_grade ? ` (${d.dl_grade})` : "";
      $("bb-dl-latency").textContent = `RTT: ${rStr} • Δ ${dStr}${gStr}`;
    }
    if (d.upload_mbps !== undefined) {
      const peakStr = d.ul_peak_mbps ? ` (Peak ${Number(d.ul_peak_mbps).toFixed(1)})` : "";
      $("bb-upload-mbps").textContent =
        d.upload_mbps !== null ? `${Number(d.upload_mbps).toFixed(1)} Mbps${peakStr}` : "—";
    }
    if (d.ul_loaded_rtt_ms !== undefined || d.ul_delta_ms !== undefined) {
      const rStr = d.ul_loaded_rtt_ms !== null && d.ul_loaded_rtt_ms !== undefined ? `${Number(d.ul_loaded_rtt_ms).toFixed(1)} ms` : "—";
      const dStr = d.ul_delta_ms !== null && d.ul_delta_ms !== undefined ? `+${Number(d.ul_delta_ms).toFixed(1)} ms` : "—";
      const gStr = d.ul_grade ? ` (${d.ul_grade})` : "";
      $("bb-ul-latency").textContent = `RTT: ${rStr} • Δ ${dStr}${gStr}`;
    }
    if (d.grade !== undefined) {
      const badge = $("diag-bb-grade");
      badge.textContent = d.grade || "—";
      badge.className = gradeBadgeClass(d.grade);
    }
    const noteEl = $("bb-offline-note");
    if (d.offline_note) {
      noteEl.textContent = d.offline_note;
      noteEl.hidden = false;
    } else if (d.offline_note === null || d.offline_note === "") {
      noteEl.hidden = true;
    }
  }

  function stopBufferbloat(userCancelled = false) {
    if (state.diagBbEs) {
      state.diagBbEs.close();
      state.diagBbEs = null;
    }
    $("btn-run-bb").hidden = false;
    $("btn-stop-bb").hidden = true;
    if (userCancelled) {
      $("diag-bb-status").textContent = t("cancelled");
    }
  }

  function startBufferbloat() {
    const target = ($("diag-target").value || "1.1.1.1").trim() || "1.1.1.1";
    const duration = $("diag-bb-duration").value || "10";
    stopBufferbloat(false);
    state.diagBbDone = false;
    state.diagBbSamples = [];
    state.diagBbIdleRtt = null;
    $("bb-idle-rtt").textContent = "—";
    $("bb-idle-jitter").textContent = "Jitter: —";
    $("bb-download-mbps").textContent = "—";
    $("bb-dl-latency").textContent = "RTT: — • Δ —";
    $("bb-upload-mbps").textContent = "—";
    $("bb-ul-latency").textContent = "RTT: — • Δ —";
    $("diag-bb-grade").textContent = "—";
    $("diag-bb-grade").className = "bb-grade-badge mono";
    $("bb-offline-note").hidden = true;
    $("btn-run-bb").hidden = true;
    $("btn-stop-bb").hidden = false;
    setBbPhasePills("idle");
    setBbProgress(2);
    drawDiagBbChart();
    $("diag-bb-status").textContent = t("bb_running");

    const url = `/api/diagnostics/bufferbloat?target=${encodeURIComponent(target)}&duration=${encodeURIComponent(duration)}`;
    const es = new EventSource(url);
    state.diagBbEs = es;

    es.addEventListener("start", () => {
      $("diag-bb-status").textContent = t("bb_running");
    });

    es.addEventListener("phase", (e) => {
      const d = JSON.parse(e.data);
      const phaseKey = d.phase === "download" ? "bb_phase_dl" : d.phase === "upload" ? "bb_phase_ul" : "bb_phase_idle";
      $("diag-bb-status").textContent = t(phaseKey);
      applyBufferbloatData(d);
    });

    es.addEventListener("sample", (e) => {
      const s = JSON.parse(e.data);
      state.diagBbSamples.push(s);
      setBbProgress(s.progress_pct);
      setBbPhasePills(s.phase);
      if (s.phase === "download") {
        if (s.dl_mbps > 0) {
          $("bb-download-mbps").textContent = `${Number(s.dl_mbps).toFixed(1)} Mbps`;
        }
        if (s.rtt_ms !== null && s.rtt_ms !== undefined) {
          const rttVal = Number(s.rtt_ms);
          const deltaStr =
            state.diagBbIdleRtt !== null
              ? `+${Math.max(0, rttVal - state.diagBbIdleRtt).toFixed(1)} ms`
              : "—";
          $("bb-dl-latency").textContent = `RTT: ${rttVal.toFixed(1)} ms • Δ ${deltaStr}`;
        }
      } else if (s.phase === "upload") {
        if (s.ul_mbps > 0) {
          $("bb-upload-mbps").textContent = `${Number(s.ul_mbps).toFixed(1)} Mbps`;
        }
        if (s.rtt_ms !== null && s.rtt_ms !== undefined) {
          const rttVal = Number(s.rtt_ms);
          const deltaStr =
            state.diagBbIdleRtt !== null
              ? `+${Math.max(0, rttVal - state.diagBbIdleRtt).toFixed(1)} ms`
              : "—";
          $("bb-ul-latency").textContent = `RTT: ${rttVal.toFixed(1)} ms • Δ ${deltaStr}`;
        }
      }
      drawDiagBbChart();
    });

    es.addEventListener("done", (e) => {
      state.diagBbDone = true;
      const d = JSON.parse(e.data);
      applyBufferbloatData(d);
      setBbPhasePills("done");
      setBbProgress(100);
      $("diag-bb-status").textContent = d.grade ? `${t("complete")} (${d.grade})` : t("complete");
      stopBufferbloat(false);
    });

    es.onerror = () => {
      if (state.diagBbEs) {
        stopBufferbloat(false);
        if (!state.diagBbDone) {
          $("diag-bb-status").textContent = "Error";
          showToast("Bufferbloat test failed.", "error");
        }
      }
    };
  }

  /* ---------- Data Loaders ---------- */
  const TARGET_PALETTE = ["#A78BFA", "#34D399", "#F472B6", "#FBBF24", "#60A5FA", "#FB923C"];

  function populateProfileSelector(profiles, current) {
    state.profiles = profiles || [];
    state.currentProfile = current || null;
    const sel = $("profile-selector");
    if (!sel) return;
    const prev = state.activeProfile || "all";
    sel.replaceChildren();
    const allOpt = document.createElement("option");
    allOpt.value = "all";
    allOpt.setAttribute("data-i18n", "opt_all_networks");
    allOpt.textContent = t("opt_all_networks");
    sel.appendChild(allOpt);
    for (const pid of state.profiles) {
      const opt = document.createElement("option");
      opt.value = pid;
      opt.textContent = pid === current ? `${pid} (${state.lang === "tr" ? "aktif" : "active"})` : pid;
      sel.appendChild(opt);
    }
    sel.value = state.profiles.includes(prev) ? prev : "all";
    state.activeProfile = sel.value;
  }

  function renderTargetToggles() {
    const wrap = $("latency-target-toggles");
    if (!wrap) return;
    wrap.replaceChildren();
    const names = Object.keys(state.perTarget || {});
    names.forEach((name, idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      const isOff = state.hiddenTargets.has(name);
      btn.className = `target-toggle-chip${isOff ? " is-off" : ""}`;
      btn.setAttribute("aria-pressed", String(!isOff));

      const dot = document.createElement("span");
      dot.className = "target-toggle-dot";
      dot.style.background = TARGET_PALETTE[idx % TARGET_PALETTE.length];

      const lbl = document.createElement("span");
      lbl.textContent = name;

      btn.append(dot, lbl);
      btn.addEventListener("click", () => {
        if (state.hiddenTargets.has(name)) state.hiddenTargets.delete(name);
        else state.hiddenTargets.add(name);
        renderTargetToggles();
        drawLatencyChart();
      });
      wrap.appendChild(btn);
    });
  }

  function renderHeatmap(data) {
    if (!data) return;
    state.heatmapData = data;
    const badge = $("sla-compliance-badge");
    const fill = $("sla-bar-fill");
    const targetPct = Number(data.sla_target_pct ?? state.config?.sla_target_pct ?? 99.5);
    const actualPct = data.sla_actual_pct !== null && data.sla_actual_pct !== undefined ? Number(data.sla_actual_pct) : null;
    if (badge) {
      badge.textContent = actualPct !== null
        ? `SLA: ${actualPct.toFixed(2)}% / ${targetPct.toFixed(1)}%`
        : `SLA: — / ${targetPct.toFixed(1)}%`;
    }
    if (fill) {
      fill.style.width = actualPct !== null ? `${Math.min(100, Math.max(0, actualPct))}%` : "0%";
      fill.classList.toggle("is-below", actualPct !== null && actualPct < targetPct);
    }

    const grid = $("heatmap-grid");
    if (!grid) return;
    grid.replaceChildren();

    const corner = document.createElement("span");
    grid.appendChild(corner);
    for (let h = 0; h < 24; h++) {
      const hl = document.createElement("span");
      hl.className = "hm-hour-label";
      hl.textContent = h % 3 === 0 ? String(h).padStart(2, "0") : "";
      grid.appendChild(hl);
    }

    const dayNames = state.lang === "tr"
      ? ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
      : ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
    const cellMap = new Map();
    for (const c of data.grid || []) {
      cellMap.set(`${c.day_of_week}:${c.hour}`, c);
    }

    for (let d = 0; d < 7; d++) {
      const rowLbl = document.createElement("span");
      rowLbl.className = "hm-row-label";
      rowLbl.textContent = dayNames[d];
      grid.appendChild(rowLbl);

      for (let h = 0; h < 24; h++) {
        const c = cellMap.get(`${d}:${h}`);
        const cell = document.createElement("div");
        let cls = "hm-cell hm-empty";
        let tip = `${dayNames[d]} ${String(h).padStart(2, "0")}:00 • ${t("hm_no_data")}`;
        if (c && c.sample_count > 0) {
          const rtt = Number(c.avg_rtt_ms ?? 0);
          const loss = Number(c.avg_loss_pct ?? 0);
          if (loss >= 5 || rtt > 120) cls = "hm-cell hm-bad";
          else if (rtt >= 60 || loss > 0) cls = "hm-cell hm-warn";
          else if (rtt >= 25) cls = "hm-cell hm-mid";
          else cls = "hm-cell hm-good";
          tip = `${dayNames[d]} ${String(h).padStart(2, "0")}:00 • Avg: ${rtt.toFixed(1)} ms • Loss: ${loss.toFixed(1)}% • n=${c.sample_count}`;
        }
        cell.className = cls;
        cell.title = tip;
        cell.setAttribute("role", "gridcell");
        cell.setAttribute("aria-label", tip);
        grid.appendChild(cell);
      }
    }
  }

  async function loadHeatmap() {
    try {
      const data = await apiJson(`/api/analytics/heatmap?days=7&profile=${encodeURIComponent(state.activeProfile || "all")}`);
      renderHeatmap(data);
    } catch (_) {
      // Non-fatal on older/empty stores
    }
  }

  async function openIncidentDrawer(inc) {
    if (!inc) return;
    const dlg = $("incident-drawer-dialog");
    const summary = $("inc-drawer-summary");
    const traceBox = $("inc-drawer-trace");
    const appsBox = $("inc-drawer-apps");

    summary.replaceChildren();
    const chips = [
      inc.incident_type,
      `${formatDateTimeLocal(inc.started_at)} → ${formatDateTimeLocal(inc.ended_at)}`,
      `${t("col_duration")}: ${formatDuration(inc.duration_sec)}`,
      `${t("col_peak_rtt")}: ${inc.max_rtt_ms !== null && inc.max_rtt_ms !== undefined ? `${Number(inc.max_rtt_ms).toFixed(1)} ms` : "N/A"}`,
      `${t("col_avg_loss")}: ${Number(inc.avg_loss_pct ?? 0).toFixed(1)}%`,
    ];
    for (const txt of chips) {
      const sp = document.createElement("span");
      sp.className = "sla-chip";
      sp.textContent = txt;
      summary.appendChild(sp);
    }

    traceBox.textContent = t("inc_drawer_loading");
    appsBox.textContent = t("inc_drawer_loading");
    dlg.showModal();

    if (!inc.id) {
      traceBox.textContent = t("inc_drawer_none");
      appsBox.textContent = t("inc_drawer_none");
      return;
    }

    try {
      const res = await apiJson(`/api/incidents/${encodeURIComponent(inc.id)}/snapshots`);
      const snaps = res.snapshots || [];
      const traceSnap = snaps.find((s) => s.snapshot_type === "traceroute");
      const appsSnap = snaps.find((s) => s.snapshot_type === "apps");

      if (traceSnap && traceSnap.payload && Array.isArray(traceSnap.payload.hops) && traceSnap.payload.hops.length > 0) {
        traceBox.textContent = traceSnap.payload.hops
          .map((h) => `#${String(h.hop).padStart(2, " ")}  ${(h.ip || "*").padEnd(18, " ")}  ${h.avg_rtt_ms !== null && h.avg_rtt_ms !== undefined ? `${h.avg_rtt_ms} ms` : "TIMEOUT"}`)
          .join("\n");
      } else {
        traceBox.textContent = t("inc_drawer_none");
      }

      if (appsSnap && appsSnap.payload && Array.isArray(appsSnap.payload.apps) && appsSnap.payload.apps.length > 0) {
        appsBox.textContent = appsSnap.payload.apps
          .map((a) => `${String(a.name || "unknown").padEnd(24, " ")}  PID:${String(a.pid ?? "—").padEnd(7, " ")}  Est:${a.established_count ?? 0}/${a.total_sockets ?? 0}`)
          .join("\n");
      } else {
        appsBox.textContent = t("inc_drawer_none");
      }
    } catch (err) {
      traceBox.textContent = err.message;
      appsBox.textContent = err.message;
    }
  }

  async function loadTimeseries(windowSpec) {
    state.seriesWindow = windowSpec;
    state.zoomRange = null;
    if ($("btn-reset-zoom")) $("btn-reset-zoom").hidden = true;
    const data = await apiJson(
      `/api/timeseries?window=${encodeURIComponent(windowSpec)}&profile=${encodeURIComponent(state.activeProfile || "all")}`
    );
    state.points = data.points || [];
    state.incidents = data.incidents || state.incidents;
    state.perTarget = data.per_target || {};
    renderTargetToggles();
    drawLatencyChart();
    drawJitterLossChart();
  }

  async function refreshApps() {
    const includeLocal = $("apps-include-local").checked;
    const snap = await apiJson(`/api/apps?include_local=${includeLocal ? "true" : "false"}&top=40`);
    if (snap.throughput_history) state.throughputHistory = snap.throughput_history;
    renderApps(snap);
    drawBandwidthChart("bandwidth-chart", null);
    drawBandwidthChart("overview-bandwidth-chart", "overview-bw-readout");
  }

  async function refreshIncidents() {
    const win = $("incidents-window").value;
    const typ = $("incidents-type").value;
    const data = await apiJson(`/api/incidents?window=${encodeURIComponent(win)}&type=${encodeURIComponent(typ)}`);
    renderIncidentsTable(data.incidents || []);
  }

  async function refreshReports() {
    const data = await apiJson("/api/reports");
    renderReportsTable(data.reports || []);
  }

  function formatBytesCompact(bytes) {
    const n = Number(bytes || 0);
    if (n < 1024) return `${n} B`;
    if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
    return `${(n / (1024 * 1024)).toFixed(2)} MB`;
  }

  async function refreshDbStats() {
    try {
      const s = await apiJson("/api/maintenance/stats");
      if ($("db-stat-size")) $("db-stat-size").textContent = formatBytesCompact(s.size_bytes);
      if ($("db-stat-measurements")) $("db-stat-measurements").textContent = String(s.measurements_count ?? 0);
      if ($("db-stat-incidents")) $("db-stat-incidents").textContent = String(s.incidents_count ?? 0);
      if ($("db-stat-snapshots")) $("db-stat-snapshots").textContent = String(s.snapshots_count ?? 0);
      if ($("db-stat-journal")) $("db-stat-journal").textContent = String(s.journal_mode || "wal").toUpperCase();
    } catch (_) {
      // Ignore if endpoint unavailable
    }
  }

  /* ---------- SSE Live Stream ---------- */
  function setSseStatus(key, cls) {
    const badge = $("sse-badge");
    badge.className = `sse-badge ${cls}`;
    $("sse-badge-text").textContent = t(key);
  }

  function connectSse() {
    if (state.sse) state.sse.close();
    setSseStatus("sse_connecting", "");
    const es = new EventSource("/api/stream");
    state.sse = es;

    es.onopen = () => {
      setSseStatus(state.paused ? "sse_paused" : "sse_live", state.paused ? "is-paused" : "is-live");
    };

    es.onerror = () => {
      setSseStatus("sse_reconnecting", "");
    };

    es.addEventListener("state", (e) => {
      const payload = JSON.parse(e.data);
      state.running = Boolean(payload.running);
      state.usingTcpFallback = Boolean(payload.using_tcp_fallback);
      if (payload.config) {
        state.config = payload.config;
        populateSettingsForm(payload.config);
        renderQuickTargets();
      }
      renderTopbarState();
      if (!state.running && !payload.last_classification) {
        updateGlobalStatus("IDLE");
      } else if (payload.last_classification) {
        updateGlobalStatus(payload.last_classification);
      }
    });

    es.addEventListener("probe", (e) => {
      if (state.paused) return;
      const p = JSON.parse(e.data);
      state.usingTcpFallback = Boolean(p.using_tcp_fallback);
      if (p.summary_24h) state.summary24h = p.summary_24h;
      if (p.dns_reachable !== undefined) state.dnsReachable = p.dns_reachable;
      if (p.dns_avg_rtt_ms !== undefined) state.dnsAvgRttMs = p.dns_avg_rtt_ms;
      if (p.interface_info) renderInterfaceTelemetry(p.interface_info);
      if (p.targets) {
        state.targets = p.targets.map((item) => ({ ...item, timestamp_utc: p.timestamp_utc }));
      }

      state.points.push({
        ts: p.timestamp_utc,
        public_rtt: p.public_avg_rtt_ms,
        gateway_rtt: p.gateway_rtt_ms,
        jitter: p.public_avg_jitter_ms,
        loss: p.public_avg_loss_pct,
      });
      if (state.points.length > 600) state.points.shift();

      renderTopbarState();
      updateGlobalStatus(p.classification);
      renderKpis();
      renderTargets();
      if (state.activeView === "overview") {
        drawLatencyChart();
        drawJitterLossChart();
      }
    });

    es.addEventListener("log", (e) => {
      if (state.paused) return;
      const entry = JSON.parse(e.data);
      state.logs.push(entry);
      if (state.logs.length > 1000) state.logs.shift();
      renderLogs();
    });

    es.addEventListener("apps", (e) => {
      if (state.paused) return;
      const snap = JSON.parse(e.data);
      if (snap.interface_info) renderInterfaceTelemetry(snap.interface_info);
      if (snap.throughput_history) state.throughputHistory = snap.throughput_history;
      if (!$("apps-include-local").checked) {
        renderApps(snap);
      } else if (state.activeView === "apps") {
        $("apps-dl-rate").textContent = formatRate(snap.download_bps);
        $("apps-ul-rate").textContent = formatRate(snap.upload_bps);
      }
      renderKpis();
      if (state.activeView === "overview") {
        drawBandwidthChart("overview-bandwidth-chart", "overview-bw-readout");
      } else if (state.activeView === "apps") {
        drawBandwidthChart("bandwidth-chart", null);
      }
    });

    es.addEventListener("alert", (e) => {
      if (state.paused) return;
      const payload = JSON.parse(e.data);
      handleAlertEvent(payload);
    });
  }

  const DEFAULT_DOC_TITLE = "StillUp — Live Connectivity Console";

  function playAlertChime() {
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      const ctx = new Ctx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(587.33, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(440, ctx.currentTime + 0.18);
      gain.gain.setValueAtTime(0.08, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.25);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.26);
      osc.onended = () => {
        if (typeof ctx.close === "function") ctx.close().catch(() => {});
      };
    } catch (_) {
      // Ignore Web Audio errors when autoplay is blocked
    }
  }

  function fireDesktopNotification(title, body) {
    if (!("Notification" in window) || Notification.permission !== "granted") return;
    try {
      new Notification(title || "StillUp", { body: body || "" });
    } catch (_) {
      // Ignore notification errors
    }
  }

  function handleAlertEvent(payload) {
    if (!payload) return;
    const kind = String(payload.kind || "");
    const title = payload.title || "StillUp Alert";
    const message = payload.message || "";
    const sev = String(payload.severity || "").toLowerCase();

    if (kind === "INCIDENT_OPENED") {
      document.title = "[OUTAGE] StillUp";
    } else if (kind === "INCIDENT_RESOLVED") {
      document.title = DEFAULT_DOC_TITLE;
    }

    const toastKind = sev === "error" || kind === "INCIDENT_OPENED" ? "error" : sev === "warn" || kind === "HIGH_JITTER" ? "warn" : "ok";
    showToast(message ? `${title}: ${message}` : title, toastKind, 6000);

    const alertsCfg = state.config?.alerts || {};
    if (alertsCfg.sound_enabled) {
      playAlertChime();
    }
    if (alertsCfg.desktop_notifications !== false) {
      fireDesktopNotification(title, message);
    }
  }

  /* ---------- Event Wiring ---------- */
  function bindEvents() {
    for (const btn of document.querySelectorAll(".nav-item")) {
      btn.addEventListener("click", () => switchView(btn.dataset.view));
    }
    for (const btn of document.querySelectorAll("[data-jump-view]")) {
      btn.addEventListener("click", () => switchView(btn.dataset.jumpView));
    }

    $("lang-en").addEventListener("click", () => applyLanguage("en"));
    $("lang-tr").addEventListener("click", () => applyLanguage("tr"));

    $("sidebar-toggle").addEventListener("click", () => {
      const shell = $("app-shell");
      const collapsed = shell.classList.toggle("is-collapsed");
      $("sidebar-toggle").setAttribute("aria-expanded", String(!collapsed));
      setTimeout(() => {
        drawLatencyChart();
        drawJitterLossChart();
        drawBandwidthChart("overview-bandwidth-chart", "overview-bw-readout");
        drawBandwidthChart("bandwidth-chart", null);
      }, 200);
    });

    $("mobile-menu-btn").addEventListener("click", () => {
      $("app-shell").classList.toggle("is-mobile-open");
    });

    $("btn-toggle-monitor").addEventListener("click", async () => {
      try {
        const endpoint = state.running ? "/api/monitor/stop" : "/api/monitor/start";
        const res = await apiJson(endpoint, { method: "POST" });
        state.running = Boolean(res.running);
        renderTopbarState();
        showToast(state.running ? t("btn_start_monitor") : t("btn_stop_monitor"));
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    $("btn-probe-now").addEventListener("click", async () => {
      const btn = $("btn-probe-now");
      btn.disabled = true;
      try {
        const res = await apiJson("/api/monitor/probe", { method: "POST" });
        showToast(`${res.classification} (${res.public_avg_rtt_ms ?? "N/A"} ms)`);
      } catch (err) {
        showToast(err.message, "error");
      } finally {
        btn.disabled = false;
      }
    });

    $("btn-quick-report").addEventListener("click", async () => {
      const btn = $("btn-quick-report");
      btn.disabled = true;
      try {
        const res = await apiJson("/api/reports/generate", {
          method: "POST",
          body: JSON.stringify({ window: "24h", demo: false }),
        });
        showToast(`${res.stem}`);
        await refreshReports();
      } catch (err) {
        showToast(err.message, "error");
      } finally {
        btn.disabled = false;
      }
    });

    $("btn-pause-stream").addEventListener("click", () => {
      state.paused = !state.paused;
      $("btn-pause-stream").setAttribute("aria-pressed", String(state.paused));
      $("btn-pause-stream-label").textContent = state.paused ? t("btn_resume_ui") : t("btn_pause_ui");
      setSseStatus(state.paused ? "sse_paused" : "sse_live", state.paused ? "is-paused" : "is-live");
    });

    for (const btn of document.querySelectorAll(".seg-btn[data-window]")) {
      btn.addEventListener("click", async () => {
        for (const b of document.querySelectorAll(".seg-btn[data-window]")) b.classList.remove("is-active");
        btn.classList.add("is-active");
        try {
          await loadTimeseries(btn.dataset.window);
        } catch (err) {
          showToast(err.message, "error");
        }
      });
    }

    const canvas = $("latency-chart");
    const tooltip = $("latency-tooltip");
    let dragState = null;

    canvas.addEventListener("wheel", (e) => {
      const pts = state.points || [];
      if (pts.length < 2) return;
      e.preventDefault();
      const tsList = pts.map((p) => new Date(p.ts).getTime());
      const dataMin = tsList[0];
      const dataMax = Math.max(dataMin + 1000, tsList[tsList.length - 1]);
      const curMin = state.zoomRange ? state.zoomRange.minTs : dataMin;
      const curMax = state.zoomRange ? state.zoomRange.maxTs : dataMax;
      const curSpan = curMax - curMin;

      const rect = canvas.getBoundingClientRect();
      const padLeft = 54;
      const cw = Math.max(20, rect.width - padLeft - 18);
      const frac = Math.min(1, Math.max(0, (e.clientX - rect.left - padLeft) / cw));
      const anchor = curMin + frac * curSpan;

      const factor = e.deltaY < 0 ? 0.72 : 1.38;
      const nextSpan = Math.min(dataMax - dataMin, Math.max(15000, curSpan * factor));
      if (nextSpan >= dataMax - dataMin - 500) {
        state.zoomRange = null;
        if ($("btn-reset-zoom")) $("btn-reset-zoom").hidden = true;
      } else {
        let nextMin = anchor - frac * nextSpan;
        let nextMax = nextMin + nextSpan;
        if (nextMin < dataMin) {
          nextMin = dataMin;
          nextMax = dataMin + nextSpan;
        }
        if (nextMax > dataMax) {
          nextMax = dataMax;
          nextMin = dataMax - nextSpan;
        }
        state.zoomRange = { minTs: nextMin, maxTs: nextMax };
        if ($("btn-reset-zoom")) $("btn-reset-zoom").hidden = false;
      }
      drawLatencyChart();
    }, { passive: false });

    canvas.addEventListener("mousedown", (e) => {
      const pts = state.points || [];
      if (pts.length < 2) return;
      dragState = {
        startX: e.clientX,
        moved: false,
        initialRange: state.zoomRange ? { ...state.zoomRange } : null,
      };
    });

    window.addEventListener("mouseup", (e) => {
      if (!dragState) return;
      const wasMoved = dragState.moved;
      dragState = null;
      if (!wasMoved && e.target === canvas) {
        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const hit = (state.chartIncidentsRects || []).find((r) => x >= r.x1 && x <= r.x2);
        if (hit && hit.inc) openIncidentDrawer(hit.inc);
      }
    });

    canvas.addEventListener("mousemove", (e) => {
      const pts = state.points || [];
      if (pts.length === 0) return;
      const rect = canvas.getBoundingClientRect();
      const padLeft = 54;
      const cw = Math.max(20, rect.width - padLeft - 18);

      if (dragState && state.zoomRange) {
        const dx = e.clientX - dragState.startX;
        if (Math.abs(dx) > 4) dragState.moved = true;
        if (dragState.moved && dragState.initialRange) {
          const tsList = pts.map((p) => new Date(p.ts).getTime());
          const dataMin = tsList[0];
          const dataMax = Math.max(dataMin + 1000, tsList[tsList.length - 1]);
          const span = dragState.initialRange.maxTs - dragState.initialRange.minTs;
          const shiftMs = -(dx / cw) * span;
          let nextMin = dragState.initialRange.minTs + shiftMs;
          let nextMax = dragState.initialRange.maxTs + shiftMs;
          if (nextMin < dataMin) {
            nextMin = dataMin;
            nextMax = dataMin + span;
          }
          if (nextMax > dataMax) {
            nextMax = dataMax;
            nextMin = dataMax - span;
          }
          state.zoomRange = { minTs: nextMin, maxTs: nextMax };
          drawLatencyChart();
          return;
        }
      }

      const frac = Math.min(1, Math.max(0, (e.clientX - rect.left - padLeft) / cw));
      const tsList = pts.map((p) => new Date(p.ts).getTime());
      const minTs = state.zoomRange ? state.zoomRange.minTs : tsList[0];
      const maxTs = state.zoomRange ? state.zoomRange.maxTs : Math.max(tsList[0] + 1000, tsList[tsList.length - 1]);
      const targetTs = minTs + frac * (maxTs - minTs);
      let idx = 0;
      let bestDist = Infinity;
      for (let i = 0; i < tsList.length; i++) {
        const d = Math.abs(tsList[i] - targetTs);
        if (d < bestDist) {
          bestDist = d;
          idx = i;
        }
      }
      state.hoverPointIdx = idx;
      const p = pts[idx];
      tooltip.hidden = false;
      tooltip.textContent =
        `${formatTimeShort(p.ts)}\n` +
        `Public: ${p.public_rtt !== null ? `${p.public_rtt} ms` : "UNREACHABLE"}\n` +
        `Gateway: ${p.gateway_rtt !== null ? `${p.gateway_rtt} ms` : "UNREACHABLE"}\n` +
        `Jitter: ${p.jitter !== null && p.jitter !== undefined ? `${p.jitter} ms` : "N/A"} | Loss: ${p.loss}%`;
      tooltip.style.left = `${Math.min(rect.width - 190, Math.max(8, e.clientX - rect.left + 12))}px`;
      tooltip.style.top = `${Math.max(8, e.clientY - rect.top - 24)}px`;
      drawLatencyChart();
    });
    canvas.addEventListener("mouseleave", () => {
      state.hoverPointIdx = null;
      tooltip.hidden = true;
      drawLatencyChart();
    });

    if ($("btn-reset-zoom")) {
      $("btn-reset-zoom").addEventListener("click", () => {
        state.zoomRange = null;
        $("btn-reset-zoom").hidden = true;
        drawLatencyChart();
      });
    }

    if ($("profile-selector")) {
      $("profile-selector").addEventListener("change", async (e) => {
        state.activeProfile = e.target.value || "all";
        await Promise.all([
          loadTimeseries(state.seriesWindow).catch(() => {}),
          loadHeatmap().catch(() => {}),
        ]);
      });
    }

    // Diagnostics events
    $("btn-run-ping").addEventListener("click", startPing);
    $("btn-stop-ping").addEventListener("click", stopPing);
    $("btn-run-trace").addEventListener("click", startTraceroute);
    $("btn-stop-trace").addEventListener("click", () => stopTraceroute(true));
    $("btn-run-mtr").addEventListener("click", startMtr);
    $("btn-stop-mtr").addEventListener("click", () => stopMtr(true));
    $("btn-run-bb").addEventListener("click", startBufferbloat);
    $("btn-stop-bb").addEventListener("click", () => stopBufferbloat(true));

    // Logs filters
    $("overview-log-level").addEventListener("change", (e) => {
      state.logFilter.overviewLevel = e.target.value;
      renderLogs();
    });
    for (const chip of document.querySelectorAll("[data-log-level]")) {
      chip.addEventListener("click", () => {
        for (const c of document.querySelectorAll("[data-log-level]")) c.classList.remove("is-active");
        chip.classList.add("is-active");
        state.logFilter.level = chip.dataset.logLevel;
        renderLogs();
      });
    }
    $("logs-category-filter").addEventListener("change", (e) => {
      state.logFilter.category = e.target.value;
      renderLogs();
    });
    $("logs-search").addEventListener("input", (e) => {
      state.logFilter.q = e.target.value;
      renderLogs();
    });
    $("btn-clear-logs").addEventListener("click", () => {
      state.logs = [];
      renderLogs();
    });
    $("btn-copy-logs").addEventListener("click", async () => {
      const lines = Array.from($("full-log-stream").children).map((el) => el.textContent);
      try {
        await navigator.clipboard.writeText(lines.join("\n"));
        showToast(`${lines.length} entries copied.`);
      } catch (_) {
        showToast("Clipboard permission unavailable.", "warn");
      }
    });

    // Apps controls
    $("apps-search").addEventListener("input", () => renderApps(state.appsSnapshot));
    $("apps-include-local").addEventListener("change", refreshApps);
    $("btn-refresh-apps").addEventListener("click", refreshApps);

    // Incidents controls
    $("incidents-window").addEventListener("change", refreshIncidents);
    $("incidents-type").addEventListener("change", refreshIncidents);
    $("btn-refresh-incidents").addEventListener("click", refreshIncidents);

    // Reports & Export controls
    $("btn-generate-report").addEventListener("click", async () => {
      const btn = $("btn-generate-report");
      btn.disabled = true;
      try {
        const res = await apiJson("/api/reports/generate", {
          method: "POST",
          body: JSON.stringify({ window: $("report-window").value, demo: false }),
        });
        showToast(`${res.stem} (${res.summary.uptime_pct}%)`);
        await refreshReports();
      } catch (err) {
        showToast(err.message, "error");
      } finally {
        btn.disabled = false;
      }
    });

    $("btn-generate-demo").addEventListener("click", async () => {
      const btn = $("btn-generate-demo");
      btn.disabled = true;
      try {
        const res = await apiJson("/api/reports/generate", {
          method: "POST",
          body: JSON.stringify({ window: "24h", demo: true }),
        });
        showToast(`${res.stem}`);
        await refreshReports();
      } catch (err) {
        showToast(err.message, "error");
      } finally {
        btn.disabled = false;
      }
    });

    $("btn-export-csv").addEventListener("click", () => {
      const kind = $("export-type").value;
      const win = $("export-window").value;
      window.location.href = `/api/export/csv?type=${encodeURIComponent(kind)}&window=${encodeURIComponent(win)}`;
    });

    if ($("btn-open-evidence")) {
      $("btn-open-evidence").addEventListener("click", () => {
        const win = $("evidence-window")?.value || "7d";
        const url = `/api/reports/evidence?window=${encodeURIComponent(win)}&lang=${encodeURIComponent(state.lang)}&profile=${encodeURIComponent(state.activeProfile || "all")}`;
        window.open(url, "_blank", "noopener");
      });
    }

    $("btn-refresh-reports").addEventListener("click", refreshReports);

    // Settings form
    $("cfg-alert-desktop").addEventListener("change", (e) => {
      if (e.target.checked && "Notification" in window && Notification.permission === "default") {
        Notification.requestPermission().catch(() => {});
      }
    });
    $("btn-test-alert").addEventListener("click", async () => {
      const btn = $("btn-test-alert");
      btn.disabled = true;
      try {
        if ($("cfg-alert-desktop").checked && "Notification" in window && Notification.permission === "default") {
          Notification.requestPermission().catch(() => {});
        }
        const res = await apiJson("/api/alerts/test", { method: "POST" });
        if (state.config?.alerts?.sound_enabled || $("cfg-alert-sound").checked) {
          playAlertChime();
        }
        if ($("cfg-alert-desktop").checked) {
          fireDesktopNotification("StillUp Test Alert", res.message || t("alert_test_sent"));
        }
        showToast(res.message || t("alert_test_sent"));
      } catch (err) {
        showToast(err.message || t("alert_test_failed"), "error");
      } finally {
        btn.disabled = false;
      }
    });
    $("btn-reset-settings").addEventListener("click", () => populateSettingsForm(state.config));
    $("settings-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = {
        probe_interval_sec: Number($("cfg-interval").value),
        packets_per_probe: Number($("cfg-packets").value),
        timeout_sec: Number($("cfg-timeout").value),
        gateway: $("cfg-gateway").value.trim(),
        public_targets: $("cfg-targets").value
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        thresholds: {
          high_latency_ms: Number($("cfg-high-latency").value),
          packet_loss_pct: Number($("cfg-loss").value),
          outage_consecutive_failures: Number($("cfg-fail-streak").value),
          recovery_consecutive_successes: Number($("cfg-rec-streak").value),
        },
        alerts: {
          desktop_notifications: Boolean($("cfg-alert-desktop").checked),
          sound_enabled: Boolean($("cfg-alert-sound").checked),
          jitter_alert_ms: Number($("cfg-alert-jitter").value || 30),
          quiet_hours_start: $("cfg-alert-qh-start").value.trim(),
          quiet_hours_end: $("cfg-alert-qh-end").value.trim(),
          webhook_format: $("cfg-alert-format").value,
          webhook_url: $("cfg-alert-webhook").value.trim(),
        },
        scheduled_report_interval_hours: Number($("cfg-report-hours").value),
        retention_days: Number($("cfg-retention").value),
        sla_target_pct: Number($("cfg-sla-target").value || 99.5),
      };
      try {
        const updated = await apiJson("/api/config", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        state.config = updated;
        populateSettingsForm(updated);
        renderQuickTargets();
        drawLatencyChart();
        showToast("config.yaml updated.");
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    if ($("btn-vacuum-db")) {
      $("btn-vacuum-db").addEventListener("click", async () => {
        const btn = $("btn-vacuum-db");
        btn.disabled = true;
        try {
          const s = await apiJson("/api/maintenance/vacuum", { method: "POST" });
          if ($("db-stat-size")) $("db-stat-size").textContent = formatBytesCompact(s.size_bytes);
          if ($("db-stat-measurements")) $("db-stat-measurements").textContent = String(s.measurements_count ?? 0);
          if ($("db-stat-incidents")) $("db-stat-incidents").textContent = String(s.incidents_count ?? 0);
          if ($("db-stat-snapshots")) $("db-stat-snapshots").textContent = String(s.snapshots_count ?? 0);
          showToast(`${t("vacuum_done")} (${formatBytesCompact(s.size_bytes)})`);
        } catch (err) {
          showToast(err.message, "error");
        } finally {
          btn.disabled = false;
        }
      });
    }

    $("btn-prune-data").addEventListener("click", async () => {
      const days = state.config?.retention_days ?? 90;
      const ok = await askConfirmation(
        t("btn_prune"),
        state.lang === "tr"
          ? `${days} günden eski ölçümler ve çözülmüş kesintiler SQLite veritabanından silinsin mi?`
          : `Delete measurements and resolved incidents older than ${days} days from SQLite storage?`
      );
      if (!ok) return;
      try {
        const res = await apiJson("/api/maintenance/prune", { method: "POST" });
        showToast(`Pruned ${res.deleted_measurements} / ${res.deleted_incidents}`);
        refreshDbStats();
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    if ("ResizeObserver" in window) {
      const ro = new ResizeObserver(() => {
        if (state.activeView === "overview") {
          drawLatencyChart();
          drawJitterLossChart();
          drawBandwidthChart("overview-bandwidth-chart", "overview-bw-readout");
        }
        if (state.activeView === "diagnostics") {
          drawDiagPingChart();
          drawDiagBbChart();
        }
        if (state.activeView === "apps") drawBandwidthChart("bandwidth-chart", null);
      });
      ro.observe($("latency-chart"));
      ro.observe($("jitter-loss-chart"));
      ro.observe($("overview-bandwidth-chart"));
      ro.observe($("bandwidth-chart"));
      ro.observe($("diag-ping-chart"));
      ro.observe($("diag-bb-chart"));
    }

    // Command Palette (Ctrl+K)
    function getCommandItems() {
      const isTr = state.lang === "tr";
      return [
        { label: t("nav_overview"), hint: "View", run: () => switchView("overview") },
        { label: t("nav_diagnostics"), hint: "View", run: () => switchView("diagnostics") },
        { label: t("nav_logs"), hint: "View", run: () => switchView("logs") },
        { label: t("nav_apps"), hint: "View", run: () => switchView("apps") },
        { label: t("nav_incidents"), hint: "View", run: () => switchView("incidents") },
        { label: t("nav_reports"), hint: "View", run: () => switchView("reports") },
        { label: t("nav_settings"), hint: "View", run: () => switchView("settings") },
        { label: state.running ? t("btn_stop_monitor") : t("btn_start_monitor"), hint: "Monitor", run: () => $("btn-toggle-monitor").click() },
        { label: t("btn_probe_now"), hint: "Action", run: () => $("btn-probe-now").click() },
        { label: t("btn_run_ping"), hint: "Diag", run: () => { switchView("diagnostics"); startPing(); } },
        { label: t("btn_run_trace"), hint: "Diag", run: () => { switchView("diagnostics"); startTraceroute(); } },
        { label: t("btn_run_mtr"), hint: "Diag", run: () => { switchView("diagnostics"); startMtr(); } },
        { label: t("btn_run_bb"), hint: "Diag", run: () => { switchView("diagnostics"); startBufferbloat(); } },
        { label: t("btn_gen_report"), hint: "Report", run: () => { switchView("reports"); $("btn-generate-report").click(); } },
        { label: t("btn_open_evidence"), hint: "PDF", run: () => $("btn-open-evidence")?.click() },
        { label: isTr ? "Switch Language → EN" : "Dili Değiştir → TR", hint: "Lang", run: () => applyLanguage(isTr ? "en" : "tr") },
      ];
    }

    function renderCommandPalette(query) {
      const list = $("cmd-palette-list");
      if (!list) return;
      const q = String(query || "").trim().toLowerCase();
      const items = getCommandItems().filter((item) => !q || item.label.toLowerCase().includes(q) || item.hint.toLowerCase().includes(q));
      list.replaceChildren();
      if (items.length === 0) {
        const empty = document.createElement("div");
        empty.className = "empty-inline";
        empty.textContent = t("cmd_empty");
        list.appendChild(empty);
        return;
      }
      state.cmdSelectedIdx = Math.max(0, Math.min(state.cmdSelectedIdx, items.length - 1));
      items.forEach((item, idx) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = `cmd-item${idx === state.cmdSelectedIdx ? " is-selected" : ""}`;
        btn.setAttribute("role", "option");
        const lbl = document.createElement("span");
        lbl.textContent = item.label;
        const hint = document.createElement("span");
        hint.className = "cmd-item-hint";
        hint.textContent = item.hint;
        btn.append(lbl, hint);
        btn.addEventListener("click", () => {
          $("command-palette-dialog").close();
          item.run();
        });
        list.appendChild(btn);
      });
      list._items = items;
    }

    function openCommandPalette() {
      const dlg = $("command-palette-dialog");
      if (!dlg) return;
      state.cmdSelectedIdx = 0;
      const input = $("cmd-palette-input");
      input.value = "";
      renderCommandPalette("");
      dlg.showModal();
      requestAnimationFrame(() => input.focus());
    }

    if ($("btn-cmd-palette")) {
      $("btn-cmd-palette").addEventListener("click", openCommandPalette);
    }
    if ($("cmd-palette-input")) {
      $("cmd-palette-input").addEventListener("input", (e) => {
        state.cmdSelectedIdx = 0;
        renderCommandPalette(e.target.value);
      });
      $("cmd-palette-input").addEventListener("keydown", (e) => {
        const list = $("cmd-palette-list");
        const items = list?._items || [];
        if (e.key === "ArrowDown") {
          e.preventDefault();
          if (items.length > 0) {
            state.cmdSelectedIdx = (state.cmdSelectedIdx + 1) % items.length;
            renderCommandPalette(e.target.value);
          }
        } else if (e.key === "ArrowUp") {
          e.preventDefault();
          if (items.length > 0) {
            state.cmdSelectedIdx = (state.cmdSelectedIdx - 1 + items.length) % items.length;
            renderCommandPalette(e.target.value);
          }
        } else if (e.key === "Enter") {
          e.preventDefault();
          const chosen = items[state.cmdSelectedIdx];
          if (chosen) {
            $("command-palette-dialog").close();
            chosen.run();
          }
        }
      });
    }
    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        const dlg = $("command-palette-dialog");
        if (dlg && dlg.open) dlg.close();
        else openCommandPalette();
      }
    });
  }

  /* ---------- Bootstrap ---------- */
  async function init() {
    setupDialogFallbacks();
    bindEvents();
    applyLanguage(state.lang);
    try {
      const boot = await apiJson("/api/bootstrap");
      $("app-version").textContent = `v${boot.version}`;
      $("footer-version").textContent = `StillUp v${boot.version}`;
      if (boot.author) $("footer-author").textContent = boot.author;
      state.running = Boolean(boot.running);
      state.usingTcpFallback = Boolean(boot.using_tcp_fallback);
      state.detectedGateway = boot.detected_gateway || null;
      state.config = boot.config;
      state.summary24h = boot.summary_24h;
      state.points = boot.series_1h?.points || [];
      state.perTarget = boot.series_1h?.per_target || {};
      state.incidents = boot.incidents || [];
      state.targets = boot.latest_targets || [];
      state.logs = boot.logs || [];
      state.throughputHistory = boot.throughput_history || [];
      populateProfileSelector(boot.profiles || [], boot.current_profile || null);
      renderTargetToggles();
      if (boot.dns_reachable !== undefined) state.dnsReachable = boot.dns_reachable;
      if (boot.dns_avg_rtt_ms !== undefined) state.dnsAvgRttMs = boot.dns_avg_rtt_ms;
      if (boot.interface_info) {
        renderInterfaceTelemetry(boot.interface_info);
      } else {
        apiJson("/api/interface").then((info) => renderInterfaceTelemetry(info)).catch(() => {});
      }

      populateSettingsForm(boot.config);
      renderQuickTargets();
      renderTopbarState();
      updateGlobalStatus(boot.last_classification || (state.running ? "MONITORING" : "IDLE"));
      renderKpis();
      renderTargets();
      renderLogs();
      renderOverviewIncidents();
      renderApps(boot.apps_snapshot);
      renderReportsTable(boot.reports || []);
      drawLatencyChart();
      drawJitterLossChart();
      drawBandwidthChart("overview-bandwidth-chart", "overview-bw-readout");
      loadHeatmap();
      connectSse();
    } catch (err) {
      showToast(`Failed to load StillUp UI: ${err.message}`, "error");
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
