(() => {
  "use strict";

  const I18N = {
    en: {
      skip_to_main: "Skip to main content",
      nav_overview: "Overview",
      nav_diagnostics: "Diagnostics",
      nav_routeplot: "Route Plotter",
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
      diag_bb_title: "StillUp Bufferbloat Test",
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
      bb_cap_web: "Web Browsing",
      bb_cap_calls: "Video Calls",
      bb_cap_stream: "4K Streaming",
      bb_cap_gaming: "Low-Latency Gaming",
      bb_state_good: "Good",
      bb_state_warn: "Fair",
      bb_state_poor: "Poor",
      bb_verdict_none: "Minimal bufferbloat detected — your connection stays responsive under full load.",
      bb_verdict_download: "Download bufferbloat detected (Grade {grade}) — enable SQM (CAKE / fq_codel) on your router's download queue.",
      bb_verdict_upload: "Upload bufferbloat detected (Grade {grade}) — enable SQM (CAKE / fq_codel) on upstream traffic to protect calls & gaming.",
      bb_verdict_both: "Bidirectional bufferbloat detected (Grade {grade}) — enable SQM (CAKE / fq_codel) on both download and upload queues.",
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
      apps_sockets: "TCP / UDP Sockets",
      apps_unique_ips: "Unique Remote IPs",
      apps_flagged_label: "Security / Flagged",
      apps_flagged_clear: "No flagged sockets",
      apps_flagged_click: "Click to filter flagged",
      apps_flagged_filtering: "Filtering flagged only",
      apps_tab_grouped: "By App",
      apps_tab_sockets: "All Sockets (TCP / UDP)",
      apps_tab_feed: "New Activity Feed",
      apps_state_all: "All States",
      apps_state_other: "OTHER",
      apps_flagged_only: "Flagged only",
      apps_rdns: "rDNS",
      apps_export_csv: "CSV",
      apps_spark_title: "Live Throughput Sparkline",
      apps_spark_sub: "Rolling 2-minute system download vs. upload bytes/sec",
      ph_filter_apps: "Filter app, PID, IP, port, or service...",
      apps_include_local: "Include local / listening",
      btn_refresh_now: "Refresh Now",
      col_app: "Application / Service",
      col_app_path: "Application / Path",
      col_tcp_udp: "TCP / UDP",
      col_services: "Services / Ports",
      col_remote_ips: "Remote IPs",
      col_io: "Activity (I/O)",
      col_inspect: "Inspect",
      col_app_pid: "App / PID",
      col_proto: "Proto",
      col_state: "State",
      col_local_ep: "Local IP:Port",
      col_remote_ep: "Remote IP:Port & Hostname",
      col_service: "Service",
      col_zone: "Zone",
      col_risk: "Risk",
      col_actions: "Actions",
      col_established: "Established",
      col_total: "Total",
      col_endpoints: "Remote Endpoints",
      apps_loading: "Loading active network applications...",
      apps_btn_inspect: "Inspect",
      apps_feed_empty: "No new external connection events recorded yet.",
      apps_sockets_empty: "No matching active sockets.",
      app_detail_title: "Process Forensic Inspector",
      app_detail_sockets_title: "Active TCP / UDP Sockets",
      apps_detail_loading: "Loading process forensic details...",
      apps_detail_not_found: "Process exited or access denied.",
      apps_meta_exe: "Executable Path",
      apps_meta_cmd: "Command Line",
      apps_meta_user: "User",
      apps_meta_parent: "Parent Process",
      apps_meta_started: "Started (UTC)",
      apps_meta_cpu_mem: "CPU / Memory",
      apps_risk_normal: "Normal",
      apps_risk_info: "Info",
      apps_risk_warn: "Warning",
      apps_risk_high: "High Risk",
      risk_reason_temp_exec: "Running from temporary/download directory",
      risk_reason_suspicious_port: "Uses commonly abused or flagged port",
      risk_reason_cleartext_port: "Unencrypted cleartext protocol port (FTP/Telnet/HTTP)",
      risk_reason_exposed_listen: "Listening on all interfaces (0.0.0.0 / ::)",
      risk_reason_high_fanout: "High outbound fan-out (>25 unique remote IPs)",
      risk_reason_unknown_process: "Unresolved or masked process identity",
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
      opt_unlimited: "Unlimited (Auto)",
      btn_to_routeplot: "Route Plotter →",
      st_save_ip: "Save IP",
      st_open_book: "Saved IPs",
      st_dialog_title: "Saved Targets & Recent IPs",
      st_field_addr: "IP / Hostname",
      st_field_label: "Friendly Label",
      st_field_cat: "Category",
      st_field_notes: "Notes",
      st_field_pinned: "Pin to quick chips",
      st_btn_save: "Save Target",
      st_btn_update: "Update Target",
      st_ph_search: "Search address, label, notes...",
      st_cat_all: "All Categories",
      st_cat_general: "General",
      st_cat_gaming: "Gaming",
      st_cat_work: "Work",
      st_cat_dns: "DNS",
      st_cat_isp: "ISP",
      st_saved_heading: "Saved Targets",
      st_recent_heading: "Recent Targets",
      st_empty_saved: "No saved targets match your filter.",
      st_empty_recent: "No recent targets recorded yet.",
      st_pin: "Pin",
      st_unpin: "Unpin",
      st_monitor_on: "Monitored",
      st_monitor_off: "Monitor",
      st_edit: "Edit",
      st_delete: "Delete",
      st_saved_toast: "Target saved",
      st_deleted_toast: "Target deleted",
      rp_interval: "Interval",
      rp_autostop: "Auto-stop 5×*",
      rp_rdns: "rDNS",
      rp_btn_trace: "Trace",
      rp_btn_pause: "Pause",
      rp_btn_resume: "Resume",
      rp_btn_reset: "Reset",
      rp_btn_retrace: "Re-trace",
      rp_btn_note: "+ Note",
      rp_btn_png: "PNG",
      rp_btn_csv: "CSV",
      rp_hops_title: "Hop Path & Live Latency Matrix",
      rp_hops_sub: "Click any hop row to focus its timeline below. Shared ms scale across all hops.",
      rp_col_cnt: "Cnt",
      rp_col_pl: "PL%",
      rp_col_host: "IP / Hostname",
      rp_col_cur: "Cur",
      rp_col_min: "Min",
      rp_col_max: "Max",
      rp_col_jitter: "Jitter",
      rp_empty: "Enter a target and click \"Trace\" to start continuous route plotting.",
      rp_timeline_title: "Hop Timeline",
      rp_timeline_sub: "Click anywhere on the timeline to drop a timestamped note. Red bars indicate packet loss.",
      rp_overlay_target: "Overlay Target",
      rp_win_all: "All",
      rp_note_title: "Add Timeline Note",
      rp_note_ts: "Timestamp (UTC)",
      rp_note_hop: "Hop (Optional)",
      rp_note_all_hops: "All Hops / Session",
      rp_note_text: "Note",
      rp_note_save: "Add Note",
      rp_state_idle: "Idle",
      rp_state_discovering: "Discovering...",
      rp_state_running: "Live",
      rp_state_paused: "Paused",
      rp_state_stopped: "Stopped",
      rp_state_error: "Error",
      rp_healthy: "Healthy (0% Loss)",
      rp_ratelimit_only: "ICMP Rate-Limit Only",
      rp_root_cause: "Root Cause",
      rp_max_tabs: "Maximum 4 concurrent Route Plotter tabs allowed.",
    },
    tr: {
      skip_to_main: "Ana içeriğe atla",
      nav_overview: "Genel Bakış",
      nav_diagnostics: "Tanılama (Ping/Trace)",
      nav_routeplot: "Rota Çizer (Route Plotter)",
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
      diag_bb_title: "StillUp Bufferbloat Testi",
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
      bb_cap_web: "Web Gezinme",
      bb_cap_calls: "Görüntülü Görüşme",
      bb_cap_stream: "4K Yayın",
      bb_cap_gaming: "Düşük Gecikmeli Oyun",
      bb_state_good: "İyi",
      bb_state_warn: "Orta",
      bb_state_poor: "Zayıf",
      bb_verdict_none: "Minimal bufferbloat tespit edildi — bağlantınız tam yük altında bile akıcı kalıyor.",
      bb_verdict_download: "İndirme yönünde bufferbloat tespit edildi (Not {grade}) — yönlendiricinizde indirme kuyruğu için SQM (CAKE / fq_codel) etkinleştirin.",
      bb_verdict_upload: "Yükleme yönünde bufferbloat tespit edildi (Not {grade}) — görüntülü arama ve oyun için yükleme yönünde SQM (CAKE / fq_codel) etkinleştirin.",
      bb_verdict_both: "Çift yönlü bufferbloat tespit edildi (Not {grade}) — hem indirme hem yükleme kuyrukları için SQM (CAKE / fq_codel) etkinleştirin.",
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
      apps_sockets: "TCP / UDP Soketleri",
      apps_unique_ips: "Benzersiz Uzak IP",
      apps_flagged_label: "Güvenlik / İşaretli",
      apps_flagged_clear: "İşaretli soket yok",
      apps_flagged_click: "İşaretlileri filtrelemek için tıkla",
      apps_flagged_filtering: "Yalnızca işaretliler gösteriliyor",
      apps_tab_grouped: "Uygulamaya Göre",
      apps_tab_sockets: "Tüm Soketler (TCP / UDP)",
      apps_tab_feed: "Yeni Etkinlik Akışı",
      apps_state_all: "Tüm Durumlar",
      apps_state_other: "DİĞER",
      apps_flagged_only: "Yalnızca işaretli",
      apps_rdns: "rDNS",
      apps_export_csv: "CSV",
      apps_spark_title: "Canlı Bant Genişliği Grafiği",
      apps_spark_sub: "Son 2 dakikalık indirme / yükleme hızı (bayt/sn)",
      ph_filter_apps: "Uygulama, PID, IP, port veya servis filtrele...",
      apps_include_local: "Yerel / dinleyen soketleri dahil et",
      btn_refresh_now: "Şimdi Yenile",
      col_app: "Uygulama / Servis",
      col_app_path: "Uygulama / Yol",
      col_tcp_udp: "TCP / UDP",
      col_services: "Servisler / Portlar",
      col_remote_ips: "Uzak IP'ler",
      col_io: "Etkinlik (G/Ç)",
      col_inspect: "İncele",
      col_app_pid: "Uygulama / PID",
      col_proto: "Protokol",
      col_state: "Durum",
      col_local_ep: "Yerel IP:Port",
      col_remote_ep: "Uzak IP:Port & Alan Adı",
      col_service: "Servis",
      col_zone: "Bölge",
      col_risk: "Risk",
      col_actions: "İşlemler",
      col_established: "Kurulu",
      col_total: "Toplam",
      col_endpoints: "Uzak Adresler",
      apps_loading: "Aktif ağ uygulamaları yükleniyor...",
      apps_btn_inspect: "İncele",
      apps_feed_empty: "Henüz yeni dış bağlantı olayı kaydedilmedi.",
      apps_sockets_empty: "Eşleşen aktif soket yok.",
      app_detail_title: "Süreç Adli İnceleme",
      app_detail_sockets_title: "Aktif TCP / UDP Soketleri",
      apps_detail_loading: "Süreç adli ayrıntıları yükleniyor...",
      apps_detail_not_found: "Süreç sonlandı veya erişim reddedildi.",
      apps_meta_exe: "Çalıştırılabilir Yol",
      apps_meta_cmd: "Komut Satırı",
      apps_meta_user: "Kullanıcı",
      apps_meta_parent: "Üst Süreç",
      apps_meta_started: "Başlangıç (UTC)",
      apps_meta_cpu_mem: "CPU / Bellek",
      apps_risk_normal: "Normal",
      apps_risk_info: "Bilgi",
      apps_risk_warn: "Uyarı",
      apps_risk_high: "Yüksek Risk",
      risk_reason_temp_exec: "Geçici/indirme dizininden çalışıyor",
      risk_reason_suspicious_port: "Sıkça kötüye kullanılan veya işaretli port kullanıyor",
      risk_reason_cleartext_port: "Şifresiz açık metin protokol portu (FTP/Telnet/HTTP)",
      risk_reason_exposed_listen: "Tüm ağ arayüzlerinde dinliyor (0.0.0.0 / ::)",
      risk_reason_high_fanout: "Yüksek dış bağlantı yayılımı (>25 benzersiz uzak IP)",
      risk_reason_unknown_process: "Çözümlenemeyen veya gizlenmiş süreç kimliği",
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
      opt_unlimited: "Sınırsız (Otomatik)",
      btn_to_routeplot: "Rota Çizer →",
      st_save_ip: "IP Kaydet",
      st_open_book: "IP Defteri",
      st_dialog_title: "Kayıtlı Hedefler & Son IP'ler",
      st_field_addr: "IP / Alan Adı",
      st_field_label: "Etiket / İsim",
      st_field_cat: "Kategori",
      st_field_notes: "Notlar",
      st_field_pinned: "Hızlı butonlara sabitle",
      st_btn_save: "Hedefi Kaydet",
      st_btn_update: "Hedefi Güncelle",
      st_ph_search: "Adres, etiket veya not ara...",
      st_cat_all: "Tüm Kategoriler",
      st_cat_general: "Genel",
      st_cat_gaming: "Oyun",
      st_cat_work: "İş",
      st_cat_dns: "DNS",
      st_cat_isp: "İSS / ISP",
      st_saved_heading: "Kayıtlı Hedefler",
      st_recent_heading: "Son Kullanılanlar",
      st_empty_saved: "Filtreyle eşleşen kayıtlı hedef yok.",
      st_empty_recent: "Henüz son kullanılan hedef yok.",
      st_pin: "Sabitle",
      st_unpin: "Kaldır",
      st_monitor_on: "İzleniyor",
      st_monitor_off: "İzle",
      st_edit: "Düzenle",
      st_delete: "Sil",
      st_saved_toast: "Hedef kaydedildi",
      st_deleted_toast: "Hedef silindi",
      rp_interval: "Aralık",
      rp_autostop: "Oto-dur 5×*",
      rp_rdns: "rDNS",
      rp_btn_trace: "İzle",
      rp_btn_pause: "Duraklat",
      rp_btn_resume: "Sürdür",
      rp_btn_reset: "Sıfırla",
      rp_btn_retrace: "Yeniden İzle",
      rp_btn_note: "+ Not",
      rp_btn_png: "PNG",
      rp_btn_csv: "CSV",
      rp_hops_title: "Atlama (Hop) Yolu & Canlı Gecikme Matrisi",
      rp_hops_sub: "Zaman çizelgesini görmek için bir satıra tıklayın. Tüm atlamalar ortak ms ölçeğindedir.",
      rp_col_cnt: "Adet",
      rp_col_pl: "Kayıp%",
      rp_col_host: "IP / Sunucu Adı",
      rp_col_cur: "Anlık",
      rp_col_min: "Min",
      rp_col_max: "Maks",
      rp_col_jitter: "Jitter",
      rp_empty: "Sürekli rota çizimi başlatmak için hedef girip \"İzle\"ye tıklayın.",
      rp_timeline_title: "Atlama Zaman Çizelgesi",
      rp_timeline_sub: "Zaman damgalı not eklemek için grafiğe tıklayın. Kırmızı çubuklar paket kaybını gösterir.",
      rp_overlay_target: "Hedefi Üstüne Çiz",
      rp_win_all: "Tümü",
      rp_note_title: "Zaman Çizelgesi Notu Ekle",
      rp_note_ts: "Zaman Damgası (UTC)",
      rp_note_hop: "Atlama / Hop (İsteğe Bağlı)",
      rp_note_all_hops: "Tüm Atlamalar / Oturum",
      rp_note_text: "Not",
      rp_note_save: "Not Ekle",
      rp_state_idle: "Hazır",
      rp_state_discovering: "Keşfediliyor...",
      rp_state_running: "Canlı",
      rp_state_paused: "Duraklatıldı",
      rp_state_stopped: "Durduruldu",
      rp_state_error: "Hata",
      rp_healthy: "Sağlıklı (%0 Kayıp)",
      rp_ratelimit_only: "Yalnızca ICMP Hız Sınırı",
      rp_root_cause: "Kök Neden",
      rp_max_tabs: "En fazla 4 eşzamanlı Rota Çizer sekmesi açılabilir.",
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
    savedTargets: [],
    recentTargets: [],
    monitoredTargets: [],
    rdapCache: {},
    rpTabs: [],
    rpActiveTabId: null,
    rpNextTabSeq: 1,
    rpHoverPoint: null,
    appsTab: "grouped",
    appsProto: "ALL",
    appsExpandedPids: new Set(),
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
    renderApps(state.appsSnapshot);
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
    if (viewName === "routeplot") {
      ensureRpDefaultTab();
      renderRpQuickTargets();
      renderRpTabsBar();
      renderRpActiveTab();
      drawRpTimeline();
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

  function getSavedTargetByAddress(addr) {
    const norm = String(addr || "").trim().toLowerCase();
    if (!norm) return null;
    return (state.savedTargets || []).find((x) => String(x.address || "").toLowerCase() === norm) || null;
  }

  function formatTargetDisplay(addr) {
    const saved = getSavedTargetByAddress(addr);
    return saved && saved.label ? saved.label : addr;
  }

  function updateSavedTargetsDatalist() {
    const dl = $("saved-targets-datalist");
    if (!dl) return;
    dl.replaceChildren();
    const seen = new Set();
    for (const item of state.savedTargets || []) {
      const addr = String(item.address || "").trim();
      if (!addr || seen.has(addr)) continue;
      seen.add(addr);
      const opt = document.createElement("option");
      opt.value = addr;
      if (item.label) opt.label = `${item.label} (${item.category || "general"})`;
      dl.appendChild(opt);
    }
    for (const rec of state.recentTargets || []) {
      const addr = String(rec.address || "").trim();
      if (!addr || seen.has(addr)) continue;
      seen.add(addr);
      const opt = document.createElement("option");
      opt.value = addr;
      dl.appendChild(opt);
    }
  }

  function renderQuickChipsInto(wrap, inputEl, onPick) {
    if (!wrap) return;
    const targets = [];
    if (state.detectedGateway) targets.push({ label: `GW (${state.detectedGateway})`, val: state.detectedGateway });
    for (const saved of state.savedTargets || []) {
      if (saved.pinned && saved.address && !targets.some((x) => x.val === saved.address)) {
        const lbl = saved.label ? `★ ${saved.label}` : `★ ${saved.address}`;
        targets.push({ label: lbl, val: saved.address });
      }
    }
    for (const pub of state.config?.public_targets || ["1.1.1.1", "8.8.8.8"]) {
      if (!targets.some((x) => x.val === pub)) {
        const saved = getSavedTargetByAddress(pub);
        targets.push({ label: saved && saved.label ? saved.label : pub, val: pub });
      }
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
        if (inputEl) inputEl.value = item.val;
        if (onPick) onPick(item.val);
      });
      wrap.appendChild(btn);
    }
  }

  function renderQuickTargets() {
    renderQuickChipsInto($("diag-quick-targets"), $("diag-target"));
  }

  function renderRpQuickTargets() {
    renderQuickChipsInto($("rp-quick-targets"), $("rp-target"), (val) => {
      const tab = getActiveRpTab();
      if (tab && tab.status === "idle") {
        tab.target = val;
        renderRpTabsBar();
      }
    });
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

  function translateRiskReason(code) {
    const key = `risk_reason_${code}`;
    const translated = t(key);
    return translated !== key ? translated : String(code || "");
  }

  function buildRiskBadge(level, reasons = []) {
    const lvl = String(level || "normal").toLowerCase();
    const span = document.createElement("span");
    const cls = lvl === "high" ? "risk-high" : lvl === "warn" ? "risk-warn" : lvl === "info" ? "risk-info" : "risk-normal";
    span.className = `risk-badge ${cls}`;
    span.textContent = t(`apps_risk_${lvl === "high" || lvl === "warn" || lvl === "info" ? lvl : "normal"}`);
    if (Array.isArray(reasons) && reasons.length > 0) {
      span.title = reasons.map(translateRiskReason).join(" • ");
    }
    return span;
  }

  function buildProtoPill(proto, count = null) {
    const p = String(proto || "OTHER").toUpperCase();
    const span = document.createElement("span");
    const cls = p === "TCP" ? "is-tcp" : p === "UDP" ? "is-udp" : p === "LISTEN" ? "is-listen" : "is-other";
    span.className = `proto-pill ${cls}`;
    span.textContent = count !== null && count !== undefined ? `${p} ${count}` : p;
    return span;
  }

  function formatEndpoint(ip, port) {
    if (ip && port !== null && port !== undefined) return `${ip}:${port}`;
    if (ip) return String(ip);
    if (port !== null && port !== undefined) return `*:${port}`;
    return "—";
  }

  function formatRdapSummary(rdap) {
    if (!rdap || rdap.error) return rdap?.error || "RDAP unavailable";
    const parts = [];
    if (rdap.asn) parts.push(String(rdap.asn).startsWith("AS") ? rdap.asn : `AS${rdap.asn}`);
    if (rdap.name) parts.push(rdap.name);
    else if (rdap.org) parts.push(rdap.org);
    if (rdap.country) parts.push(rdap.country);
    return parts.join(" • ") || "RDAP OK";
  }

  function buildSocketActionsCell(sock, opts = {}) {
    const wrap = document.createElement("div");
    wrap.className = "apps-actions-cell";

    const ip = sock.remote_ip || "";
    const ep = formatEndpoint(sock.remote_ip, sock.remote_port);
    const labelHint = sock.remote_hostname || sock.process_name || "";
    const isExternal = Boolean(ip) && sock.zone !== "loopback" && sock.zone !== "listening";

    if (isExternal) {
      const asnBtn = document.createElement("button");
      asnBtn.type = "button";
      asnBtn.className = "apps-act-btn";
      asnBtn.textContent = "ASN?";
      asnBtn.title = "Lookup ASN / RDAP";

      const asnTag = document.createElement("span");
      asnTag.className = "asn-inline-tag";
      if (state.rdapCache[ip]) {
        asnTag.textContent = formatRdapSummary(state.rdapCache[ip]);
      } else {
        asnTag.hidden = true;
      }

      asnBtn.addEventListener("click", async () => {
        if (!state.rdapCache[ip]) {
          asnBtn.disabled = true;
          asnBtn.textContent = "...";
          try {
            state.rdapCache[ip] = await apiJson(`/api/diagnostics/rdap?ip=${encodeURIComponent(ip)}`);
          } catch (err) {
            state.rdapCache[ip] = { error: err.message };
          } finally {
            asnBtn.disabled = false;
            asnBtn.textContent = "ASN?";
          }
        }
        asnTag.textContent = formatRdapSummary(state.rdapCache[ip]);
        asnTag.hidden = false;
      });

      const routeBtn = document.createElement("button");
      routeBtn.type = "button";
      routeBtn.className = "apps-act-btn";
      routeBtn.textContent = "Route";
      routeBtn.addEventListener("click", () => {
        if (opts.closeModal) $("app-detail-dialog")?.close();
        launchRoutePlotterTarget(ip, true);
      });

      const starBtn = document.createElement("button");
      starBtn.type = "button";
      starBtn.className = "apps-act-btn";
      starBtn.textContent = "★";
      starBtn.title = t("st_open_book");
      starBtn.addEventListener("click", () => {
        if (opts.closeModal) $("app-detail-dialog")?.close();
        openSavedTargetsDialog(ip, labelHint);
      });

      wrap.append(asnBtn, routeBtn, starBtn);

      if (opts.includePing) {
        const pingBtn = document.createElement("button");
        pingBtn.type = "button";
        pingBtn.className = "apps-act-btn";
        pingBtn.textContent = "Ping";
        pingBtn.addEventListener("click", () => {
          if (opts.closeModal) $("app-detail-dialog")?.close();
          switchView("diagnostics");
          const inp = $("diag-target");
          if (inp) inp.value = ip;
          startPing();
        });
        wrap.appendChild(pingBtn);
      }

      wrap.appendChild(asnTag);
    }

    if (ep !== "—") {
      const copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "apps-act-btn";
      copyBtn.textContent = "Copy";
      copyBtn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(ep);
          showToast(`${ep} copied.`);
        } catch (_) {
          showToast("Clipboard permission unavailable.", "warn");
        }
      });
      wrap.appendChild(copyBtn);
    }

    return wrap;
  }

  function switchAppsTab(tabName) {
    state.appsTab = tabName;
    const tabs = [
      ["grouped", "apps-tab-grouped", "apps-panel-grouped"],
      ["sockets", "apps-tab-sockets", "apps-panel-sockets"],
      ["feed", "apps-tab-feed", "apps-panel-feed"],
    ];
    for (const [name, btnId, panelId] of tabs) {
      const active = name === tabName;
      const btn = $(btnId);
      const panel = $(panelId);
      if (btn) {
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-selected", active ? "true" : "false");
      }
      if (panel) panel.hidden = !active;
    }
    if (state.appsSnapshot) renderApps(state.appsSnapshot);
  }

  function renderAppsGrouped(snapshot, q) {
    const tbody = $("apps-table-body");
    if (!tbody) return;
    const rows = (snapshot.apps || []).filter((a) => {
      if (!q) return true;
      const hay = `${a.name} ${a.pid ?? ""} ${a.exe_path || ""} ${(a.services || []).join(" ")} ${(a.remote_endpoints || []).join(" ")}`.toLowerCase();
      return hay.includes(q);
    });

    tbody.replaceChildren();
    if (rows.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 7;
      td.className = "empty-cell";
      td.textContent = state.lang === "tr" ? "Eşleşen aktif ağ bağlantısı yok." : "No matching active network connections.";
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }

    for (const a of rows) {
      const rowKey = String(a.pid !== null && a.pid !== undefined ? a.pid : a.name);
      const hasConns = Array.isArray(a.connections) && a.connections.length > 0;
      const isExpanded = hasConns && state.appsExpandedPids.has(rowKey);

      const tr = document.createElement("tr");

      // Col 1: Application / Path
      const th = document.createElement("th");
      th.scope = "row";
      const cellWrap = document.createElement("div");
      cellWrap.className = "apps-app-cell";

      const expBtn = document.createElement("button");
      expBtn.type = "button";
      expBtn.className = "apps-expand-btn";
      expBtn.textContent = isExpanded ? "▾" : "▸";
      expBtn.disabled = !hasConns;
      expBtn.setAttribute("aria-expanded", isExpanded ? "true" : "false");
      expBtn.addEventListener("click", () => {
        if (state.appsExpandedPids.has(rowKey)) state.appsExpandedPids.delete(rowKey);
        else state.appsExpandedPids.add(rowKey);
        renderAppsGrouped(snapshot, q);
      });

      const info = document.createElement("div");
      info.className = "apps-app-info";
      const nameRow = document.createElement("div");
      nameRow.className = "apps-app-name-row";

      if (a.pid !== null && a.pid !== undefined) {
        const nameBtn = document.createElement("button");
        nameBtn.type = "button";
        nameBtn.className = "apps-app-name-btn";
        nameBtn.textContent = a.name;
        nameBtn.addEventListener("click", () => openAppDetailModal(a.pid));
        nameRow.appendChild(nameBtn);
      } else {
        const nameSpan = document.createElement("span");
        nameSpan.textContent = a.name;
        nameRow.appendChild(nameSpan);
      }

      if (a.risk_level === "warn" || a.risk_level === "high") {
        nameRow.appendChild(buildRiskBadge(a.risk_level, a.risk_reasons));
      }
      info.appendChild(nameRow);

      if (a.exe_path) {
        const exe = document.createElement("span");
        exe.className = "apps-exe-path";
        exe.textContent = a.exe_path;
        exe.title = a.exe_path;
        info.appendChild(exe);
      }

      cellWrap.append(expBtn, info);
      th.appendChild(cellWrap);

      // Col 2: PID
      const tdPid = document.createElement("td");
      tdPid.className = "num mono";
      tdPid.textContent = a.pid !== null && a.pid !== undefined ? String(a.pid) : "—";

      // Col 3: TCP / UDP pills
      const tdProto = document.createElement("td");
      const protoPills = document.createElement("div");
      protoPills.className = "apps-pills-row";
      const tcpCnt = a.tcp_count ?? 0;
      const udpCnt = a.udp_count ?? 0;
      const listenCnt = a.listening_count ?? 0;
      if (tcpCnt > 0) protoPills.appendChild(buildProtoPill("TCP", tcpCnt));
      if (udpCnt > 0) protoPills.appendChild(buildProtoPill("UDP", udpCnt));
      if (listenCnt > 0) protoPills.appendChild(buildProtoPill("LISTEN", listenCnt));
      if (tcpCnt === 0 && udpCnt === 0 && listenCnt === 0) {
        const fallback = document.createElement("span");
        fallback.className = "mono muted";
        fallback.textContent = (a.protocols || []).join("/") || String(a.total_connections ?? 0);
        protoPills.appendChild(fallback);
      }
      tdProto.appendChild(protoPills);

      // Col 4: Services / Ports
      const tdSrv = document.createElement("td");
      const srvWrap = document.createElement("div");
      srvWrap.className = "apps-pills-row";
      const svcs = (a.services || []).slice(0, 4);
      const rports = (a.remote_ports || []).slice(0, 4);
      if (svcs.length > 0) {
        for (const s of svcs) {
          const pill = document.createElement("span");
          pill.className = "service-pill";
          pill.textContent = s;
          srvWrap.appendChild(pill);
        }
      } else if (rports.length > 0) {
        for (const p of rports) {
          const pill = document.createElement("span");
          pill.className = "service-pill";
          pill.textContent = `:${p}`;
          srvWrap.appendChild(pill);
        }
      } else {
        const dash = document.createElement("span");
        dash.className = "muted";
        dash.textContent = "—";
        srvWrap.appendChild(dash);
      }
      tdSrv.appendChild(srvWrap);

      // Col 5: Remote IPs
      const tdEp = document.createElement("td");
      tdEp.className = "mono";
      const ipCnt = a.external_ip_count ?? 0;
      const preview = (a.remote_endpoints || []).slice(0, 3).join(", ");
      if (ipCnt > 0 && preview) {
        tdEp.textContent = `${ipCnt} IP • ${preview}`;
      } else if (preview) {
        tdEp.textContent = preview;
      } else {
        tdEp.textContent = "—";
      }

      // Col 6: Activity (I/O)
      const tdIo = document.createElement("td");
      tdIo.className = "mono";
      if (a.io_read_bps !== null && a.io_read_bps !== undefined || a.io_write_bps !== null && a.io_write_bps !== undefined) {
        tdIo.textContent = `↓${formatRate(a.io_read_bps || 0)} ↑${formatRate(a.io_write_bps || 0)}`;
      } else {
        tdIo.textContent = "—";
      }

      // Col 7: Inspect
      const tdInspect = document.createElement("td");
      const btnInsp = document.createElement("button");
      btnInsp.type = "button";
      btnInsp.className = "btn btn-sm btn-secondary";
      btnInsp.textContent = t("apps_btn_inspect");
      btnInsp.disabled = a.pid === null || a.pid === undefined;
      if (a.pid !== null && a.pid !== undefined) {
        btnInsp.addEventListener("click", () => openAppDetailModal(a.pid));
      }
      tdInspect.appendChild(btnInsp);

      tr.append(th, tdPid, tdProto, tdSrv, tdEp, tdIo, tdInspect);
      tbody.appendChild(tr);

      // Expanded inline sockets table
      if (isExpanded) {
        const expTr = document.createElement("tr");
        expTr.className = "apps-expand-row";
        const expTd = document.createElement("td");
        expTd.colSpan = 7;

        const subTable = document.createElement("table");
        subTable.className = "apps-nested-table";
        const thead = document.createElement("thead");
        const htr = document.createElement("tr");
        for (const hKey of ["col_proto", "col_state", "col_local_ep", "col_remote_ep", "col_service", "col_zone", "col_risk", "col_actions"]) {
          const thSub = document.createElement("th");
          thSub.scope = "col";
          thSub.textContent = t(hKey);
          htr.appendChild(thSub);
        }
        thead.appendChild(htr);

        const subBody = document.createElement("tbody");
        for (const s of a.connections) {
          const sTr = document.createElement("tr");

          const tdP = document.createElement("td");
          tdP.appendChild(buildProtoPill(s.protocol));

          const tdSt = document.createElement("td");
          tdSt.className = "mono";
          tdSt.textContent = s.status || "—";

          const tdLoc = document.createElement("td");
          tdLoc.className = "mono";
          tdLoc.textContent = formatEndpoint(s.local_ip, s.local_port);

          const tdRem = document.createElement("td");
          tdRem.className = "mono";
          tdRem.textContent = formatEndpoint(s.remote_ip, s.remote_port);
          if (s.remote_hostname) {
            const hSpan = document.createElement("span");
            hSpan.className = "apps-ep-host";
            hSpan.textContent = s.remote_hostname;
            tdRem.appendChild(hSpan);
          }

          const tdSvc = document.createElement("td");
          tdSvc.className = "mono";
          tdSvc.textContent = s.service || "—";

          const tdZn = document.createElement("td");
          const zn = document.createElement("span");
          zn.className = `zone-pill zone-${String(s.zone || "wan").toLowerCase()}`;
          zn.textContent = s.zone || "—";
          tdZn.appendChild(zn);

          const tdRk = document.createElement("td");
          tdRk.appendChild(buildRiskBadge(s.risk_level, s.risk_reasons));

          const tdAct = document.createElement("td");
          tdAct.appendChild(buildSocketActionsCell(s));

          sTr.append(tdP, tdSt, tdLoc, tdRem, tdSvc, tdZn, tdRk, tdAct);
          subBody.appendChild(sTr);
        }

        subTable.append(thead, subBody);
        expTd.appendChild(subTable);
        expTr.appendChild(expTd);
        tbody.appendChild(expTr);
      }
    }
  }

  function renderAppsSockets(snapshot, q) {
    const tbody = $("apps-sockets-body");
    if (!tbody) return;
    const sockets = (snapshot.connections || []).filter((s) => {
      if (!q) return true;
      const hay = `${s.process_name || ""} ${s.pid ?? ""} ${s.protocol || ""} ${s.status || ""} ${s.local_ip || ""}:${s.local_port ?? ""} ${s.remote_ip || ""}:${s.remote_port ?? ""} ${s.remote_hostname || ""} ${s.service || ""} ${s.zone || ""}`.toLowerCase();
      return hay.includes(q);
    });

    tbody.replaceChildren();
    if (sockets.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 9;
      td.className = "empty-cell";
      td.textContent = t("apps_sockets_empty");
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }

    for (const s of sockets) {
      const tr = document.createElement("tr");

      const tdApp = document.createElement("td");
      if (s.pid !== null && s.pid !== undefined) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "apps-app-name-btn";
        btn.textContent = `${s.process_name || "unknown"} (${s.pid})`;
        btn.addEventListener("click", () => openAppDetailModal(s.pid));
        tdApp.appendChild(btn);
      } else {
        tdApp.textContent = s.process_name || "unknown";
      }

      const tdProto = document.createElement("td");
      tdProto.appendChild(buildProtoPill(s.protocol));

      const tdState = document.createElement("td");
      tdState.className = "mono";
      tdState.textContent = s.status || "—";

      const tdLocal = document.createElement("td");
      tdLocal.className = "mono";
      tdLocal.textContent = formatEndpoint(s.local_ip, s.local_port);

      const tdRemote = document.createElement("td");
      tdRemote.className = "mono";
      tdRemote.textContent = formatEndpoint(s.remote_ip, s.remote_port);
      if (s.remote_hostname) {
        const hSpan = document.createElement("span");
        hSpan.className = "apps-ep-host";
        hSpan.textContent = s.remote_hostname;
        tdRemote.appendChild(hSpan);
      }

      const tdSvc = document.createElement("td");
      tdSvc.className = "mono";
      tdSvc.textContent = s.service || "—";

      const tdZone = document.createElement("td");
      const zn = document.createElement("span");
      zn.className = `zone-pill zone-${String(s.zone || "wan").toLowerCase()}`;
      zn.textContent = s.zone || "—";
      tdZone.appendChild(zn);

      const tdRisk = document.createElement("td");
      tdRisk.appendChild(buildRiskBadge(s.risk_level, s.risk_reasons));

      const tdAct = document.createElement("td");
      tdAct.appendChild(buildSocketActionsCell(s));

      tr.append(tdApp, tdProto, tdState, tdLocal, tdRemote, tdSvc, tdZone, tdRisk, tdAct);
      tbody.appendChild(tr);
    }
  }

  function renderAppsFeed(snapshot, q) {
    const list = $("apps-feed-list");
    if (!list) return;
    const events = (snapshot.recent_events || []).filter((ev) => {
      if (!q) return true;
      const hay = `${ev.process_name || ""} ${ev.pid ?? ""} ${ev.remote_ip || ""} ${ev.remote_hostname || ""} ${ev.service || ""}`.toLowerCase();
      return hay.includes(q);
    });

    list.replaceChildren();
    if (events.length === 0) {
      const empty = document.createElement("div");
      empty.className = "empty-cell";
      empty.textContent = t("apps_feed_empty");
      list.appendChild(empty);
      return;
    }

    for (const ev of events) {
      const item = document.createElement("div");
      item.className = "apps-feed-item";

      const main = document.createElement("div");
      main.className = "apps-feed-main";

      const ts = document.createElement("span");
      ts.className = "apps-feed-time";
      ts.textContent = formatTimeShort(ev.timestamp_utc);

      const appSpan = document.createElement("strong");
      appSpan.textContent = ev.pid ? `${ev.process_name} (${ev.pid})` : (ev.process_name || "unknown");

      const proto = buildProtoPill(ev.protocol);

      const ep = document.createElement("span");
      ep.className = "mono";
      ep.textContent = formatEndpoint(ev.remote_ip, ev.remote_port);

      main.append(ts, appSpan, proto, ep);

      if (ev.remote_hostname) {
        const host = document.createElement("span");
        host.className = "muted mono";
        host.textContent = `(${ev.remote_hostname})`;
        main.appendChild(host);
      }

      if (ev.service) {
        const svc = document.createElement("span");
        svc.className = "service-pill";
        svc.textContent = ev.service;
        main.appendChild(svc);
      }

      main.appendChild(buildRiskBadge(ev.risk_level, ev.risk_reasons));

      const act = buildSocketActionsCell(ev);
      item.append(main, act);
      list.appendChild(item);
    }
  }

  function renderApps(snapshot) {
    if (!snapshot) return;
    state.appsSnapshot = snapshot;
    $("nav-badge-apps").textContent = String((snapshot.apps || []).length);
    $("apps-dl-rate").textContent = formatRate(snapshot.download_bps);
    $("apps-ul-rate").textContent = formatRate(snapshot.upload_bps);
    $("apps-total-sockets").textContent = String(snapshot.total_active_connections ?? 0);

    const tcpT = snapshot.tcp_total ?? 0;
    const udpT = snapshot.udp_total ?? 0;
    const lisT = snapshot.listening_total ?? 0;
    $("apps-proto-sub").textContent = `TCP ${tcpT} • UDP ${udpT} • LISTEN ${lisT}`;
    $("apps-unique-ips").textContent = String(snapshot.external_ips_total ?? 0);
    $("apps-updated-sub").textContent = `${state.lang === "tr" ? "Güncellendi" : "Updated"}: ${formatTimeShort(snapshot.timestamp_utc)}`;

    const flaggedCount = snapshot.flagged_apps_count ?? 0;
    const flaggedValEl = $("apps-flagged-count");
    const flaggedCard = $("apps-flagged-card");
    const flaggedSub = $("apps-flagged-sub");
    const flaggedOnlyChecked = Boolean($("apps-flagged-only")?.checked);

    flaggedValEl.textContent = String(flaggedCount);
    flaggedValEl.classList.remove("accent-ok", "accent-warn", "accent-error");
    flaggedValEl.classList.add(flaggedCount === 0 ? "accent-ok" : flaggedCount >= 3 ? "accent-error" : "accent-warn");
    if (flaggedCard) {
      flaggedCard.classList.toggle("is-active", flaggedOnlyChecked);
      flaggedCard.setAttribute("aria-pressed", flaggedOnlyChecked ? "true" : "false");
    }
    if (flaggedSub) {
      flaggedSub.textContent = flaggedOnlyChecked
        ? t("apps_flagged_filtering")
        : flaggedCount > 0
          ? t("apps_flagged_click")
          : t("apps_flagged_clear");
    }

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
    if (state.appsTab === "sockets") {
      renderAppsSockets(snapshot, q);
    } else if (state.appsTab === "feed") {
      renderAppsFeed(snapshot, q);
    } else {
      renderAppsGrouped(snapshot, q);
    }
  }

  async function openAppDetailModal(pid) {
    const dlg = $("app-detail-dialog");
    if (!dlg) return;
    const titleEl = $("app-detail-title");
    const riskEl = $("app-detail-risk-banner");
    const metaEl = $("app-detail-meta");
    const tbody = $("app-detail-sockets-body");

    titleEl.textContent = `${t("app_detail_title")} (PID ${pid})`;
    riskEl.hidden = true;
    metaEl.replaceChildren();
    tbody.replaceChildren();

    const loadTr = document.createElement("tr");
    const loadTd = document.createElement("td");
    loadTd.colSpan = 8;
    loadTd.className = "empty-cell";
    loadTd.textContent = t("apps_detail_loading");
    loadTr.appendChild(loadTd);
    tbody.appendChild(loadTr);

    dlg.showModal();

    try {
      const detail = await apiJson(`/api/apps/process/${encodeURIComponent(pid)}`);
      titleEl.textContent = `${detail.name || "Process"} (PID ${detail.pid})`;

      const rLevel = String(detail.risk_level || "normal").toLowerCase();
      riskEl.className = `app-risk-banner risk-${rLevel === "high" || rLevel === "warn" ? rLevel : "normal"}`;
      riskEl.replaceChildren();
      const rHead = document.createElement("strong");
      rHead.textContent = `${t("col_risk")}: ${t(`apps_risk_${rLevel === "high" || rLevel === "warn" ? rLevel : "normal"}`)}`;
      riskEl.appendChild(rHead);
      if (Array.isArray(detail.risk_reasons) && detail.risk_reasons.length > 0) {
        const rList = document.createElement("span");
        rList.textContent = detail.risk_reasons.map(translateRiskReason).join(" • ");
        riskEl.appendChild(rList);
      }
      riskEl.hidden = false;

      const metaFields = [
        [t("apps_meta_exe"), detail.exe_path || "—"],
        [t("apps_meta_cmd"), Array.isArray(detail.cmdline) ? detail.cmdline.join(" ") : (detail.cmdline || "—")],
        [t("apps_meta_user"), detail.username || "—"],
        [t("apps_meta_parent"), detail.parent_name ? `${detail.parent_name} (${detail.parent_pid ?? "?"})` : (detail.parent_pid ? String(detail.parent_pid) : "—")],
        [t("apps_meta_started"), detail.started_at_utc ? formatDateTimeLocal(detail.started_at_utc) : "—"],
        [t("apps_meta_cpu_mem"), `${detail.cpu_pct !== null && detail.cpu_pct !== undefined ? `${Number(detail.cpu_pct).toFixed(1)}%` : "—"} / ${detail.memory_mb !== null && detail.memory_mb !== undefined ? `${Number(detail.memory_mb).toFixed(1)} MB` : "—"}`],
      ];
      metaEl.replaceChildren();
      for (const [lbl, val] of metaFields) {
        const item = document.createElement("div");
        item.className = "app-detail-meta-item";
        const lSpan = document.createElement("span");
        lSpan.className = "app-detail-meta-label";
        lSpan.textContent = lbl;
        const vSpan = document.createElement("span");
        vSpan.className = "app-detail-meta-val mono";
        vSpan.textContent = val;
        item.append(lSpan, vSpan);
        metaEl.appendChild(item);
      }

      tbody.replaceChildren();
      const conns = detail.connections || [];
      if (conns.length === 0) {
        const tr = document.createElement("tr");
        const td = document.createElement("td");
        td.colSpan = 8;
        td.className = "empty-cell";
        td.textContent = t("apps_sockets_empty");
        tr.appendChild(td);
        tbody.appendChild(tr);
      } else {
        for (const s of conns) {
          const tr = document.createElement("tr");

          const tdP = document.createElement("td");
          tdP.appendChild(buildProtoPill(s.protocol));

          const tdSt = document.createElement("td");
          tdSt.className = "mono";
          tdSt.textContent = s.status || "—";

          const tdLoc = document.createElement("td");
          tdLoc.className = "mono";
          tdLoc.textContent = formatEndpoint(s.local_ip, s.local_port);

          const tdRem = document.createElement("td");
          tdRem.className = "mono";
          tdRem.textContent = formatEndpoint(s.remote_ip, s.remote_port);
          if (s.remote_hostname) {
            const hSpan = document.createElement("span");
            hSpan.className = "apps-ep-host";
            hSpan.textContent = s.remote_hostname;
            tdRem.appendChild(hSpan);
          }

          const tdSvc = document.createElement("td");
          tdSvc.className = "mono";
          tdSvc.textContent = s.service || "—";

          const tdZn = document.createElement("td");
          const zn = document.createElement("span");
          zn.className = `zone-pill zone-${String(s.zone || "wan").toLowerCase()}`;
          zn.textContent = s.zone || "—";
          tdZn.appendChild(zn);

          const tdRk = document.createElement("td");
          tdRk.appendChild(buildRiskBadge(s.risk_level, s.risk_reasons));

          const tdAct = document.createElement("td");
          tdAct.appendChild(buildSocketActionsCell(s, { closeModal: true, includePing: true }));

          tr.append(tdP, tdSt, tdLoc, tdRem, tdSvc, tdZn, tdRk, tdAct);
          tbody.appendChild(tr);
        }
      }
    } catch (err) {
      tbody.replaceChildren();
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 8;
      td.className = "empty-cell";
      td.textContent = `${t("apps_detail_not_found")} (${err.message})`;
      tr.appendChild(td);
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

  function formatMedP95(medVal, p95Val) {
    const medStr = medVal !== null && medVal !== undefined ? `${Number(medVal).toFixed(1)} ms` : "—";
    const p95Str = p95Val !== null && p95Val !== undefined ? `${Number(p95Val).toFixed(1)} ms` : "—";
    return `Med: ${medStr} • P95: ${p95Str}`;
  }

  function applyBbCapabilities(caps) {
    const mapping = [
      ["bb-cap-web", caps && caps.web_browsing],
      ["bb-cap-calls", caps && caps.video_calls],
      ["bb-cap-stream", caps && caps.video_streaming],
      ["bb-cap-gaming", caps && caps.low_latency_gaming],
    ];
    for (const [id, status] of mapping) {
      const el = $(id);
      if (!el) continue;
      el.classList.remove("is-good", "is-warn", "is-poor");
      const stateEl = el.querySelector(".bb-cap-state");
      if (status === "good") {
        el.classList.add("is-good");
        if (stateEl) stateEl.textContent = t("bb_state_good");
      } else if (status === "warn") {
        el.classList.add("is-warn");
        if (stateEl) stateEl.textContent = t("bb_state_warn");
      } else if (status === "poor") {
        el.classList.add("is-poor");
        if (stateEl) stateEl.textContent = t("bb_state_poor");
      } else if (stateEl) {
        stateEl.textContent = "—";
      }
    }
  }

  function applyBbVerdict(direction, grade) {
    const verdictEl = $("bb-verdict");
    if (!verdictEl) return;
    if (!grade && !direction) {
      verdictEl.textContent = "";
      verdictEl.className = "bb-verdict";
      verdictEl.hidden = true;
      return;
    }
    const g = String(grade || "—").toUpperCase();
    const dir = String(direction || "none").toLowerCase();
    let key = "bb_verdict_none";
    if (dir === "download") key = "bb_verdict_download";
    else if (dir === "upload") key = "bb_verdict_upload";
    else if (dir === "both") key = "bb_verdict_both";
    else if (g !== "A+" && g !== "A" && g !== "—") key = "bb_verdict_both";

    verdictEl.textContent = t(key).replace("{grade}", g);
    let tone = "is-good";
    if (g.startsWith("D") || g.startsWith("F")) tone = "is-poor";
    else if (g.startsWith("B") || g.startsWith("C")) tone = "is-warn";
    verdictEl.className = `bb-verdict ${tone}`;
    verdictEl.hidden = false;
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
    if (d.idle_median_ms !== undefined || d.idle_p95_ms !== undefined) {
      $("bb-idle-stats").textContent = formatMedP95(d.idle_median_ms, d.idle_p95_ms);
    }
    if (d.dl_server !== undefined) {
      const dlSrvEl = $("bb-dl-server");
      if (dlSrvEl) {
        dlSrvEl.textContent = d.dl_server || "";
        dlSrvEl.hidden = !d.dl_server;
      }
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
    if (d.dl_median_ms !== undefined || d.dl_p95_ms !== undefined) {
      $("bb-dl-stats").textContent = formatMedP95(d.dl_median_ms, d.dl_p95_ms);
    }
    if (d.ul_server !== undefined) {
      const ulSrvEl = $("bb-ul-server");
      if (ulSrvEl) {
        ulSrvEl.textContent = d.ul_server || "";
        ulSrvEl.hidden = !d.ul_server;
      }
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
    if (d.ul_median_ms !== undefined || d.ul_p95_ms !== undefined) {
      $("bb-ul-stats").textContent = formatMedP95(d.ul_median_ms, d.ul_p95_ms);
    }
    if (d.grade !== undefined) {
      const badge = $("diag-bb-grade");
      badge.textContent = d.grade || "—";
      badge.className = gradeBadgeClass(d.grade);
    }
    if (d.capabilities !== undefined) {
      applyBbCapabilities(d.capabilities);
    }
    if (d.bloat_direction !== undefined || d.grade !== undefined) {
      applyBbVerdict(d.bloat_direction, d.grade);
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
    $("bb-idle-stats").textContent = "Med: — • P95: —";
    $("bb-download-mbps").textContent = "—";
    $("bb-dl-latency").textContent = "RTT: — • Δ —";
    $("bb-dl-stats").textContent = "Med: — • P95: —";
    $("bb-dl-server").textContent = "";
    $("bb-dl-server").hidden = true;
    $("bb-upload-mbps").textContent = "—";
    $("bb-ul-latency").textContent = "RTT: — • Δ —";
    $("bb-ul-stats").textContent = "Med: — • P95: —";
    $("bb-ul-server").textContent = "";
    $("bb-ul-server").hidden = true;
    $("diag-bb-grade").textContent = "—";
    $("diag-bb-grade").className = "bb-grade-badge mono";
    applyBbCapabilities(null);
    applyBbVerdict(null, null);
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
    const includeLocal = Boolean($("apps-include-local")?.checked);
    const proto = state.appsProto || "ALL";
    const sockState = $("apps-state-filter")?.value || "ALL";
    const risk = $("apps-flagged-only")?.checked ? "FLAGGED" : "ALL";
    const rdns = $("apps-rdns") ? Boolean($("apps-rdns").checked) : true;
    const params = new URLSearchParams({
      include_local: includeLocal ? "true" : "false",
      protocol: proto,
      state: sockState,
      risk,
      resolve_dns: rdns ? "true" : "false",
      top: "100",
    });
    const snap = await apiJson(`/api/apps?${params.toString()}`);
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

  /* ---------- Saved Targets Book (IP Defteri) ---------- */
  async function refreshSavedTargets() {
    try {
      const res = await apiJson("/api/targets");
      state.savedTargets = res.saved || [];
      state.recentTargets = res.recent || [];
      state.monitoredTargets = res.monitored || [];
      if (res.gateway) state.detectedGateway = res.gateway;
      updateSavedTargetsDatalist();
      renderQuickTargets();
      renderRpQuickTargets();
      renderRpTabsBar();
      const dlg = $("saved-targets-dialog");
      if (dlg && dlg.open) renderSavedTargetsDialog();
    } catch (_) {
      // Ignore transient errors
    }
  }

  function resetSavedTargetForm(prefillAddr = "", prefillLabel = "") {
    $("st-edit-id").value = "";
    $("st-form-address").value = prefillAddr || "";
    $("st-form-label").value = prefillLabel || "";
    $("st-form-category").value = "general";
    $("st-form-notes").value = "";
    $("st-form-pinned").checked = false;
    $("st-form-cancel").hidden = true;
    $("st-form-save").textContent = t("st_btn_save");
  }

  function populateSavedTargetFormForEdit(item) {
    $("st-edit-id").value = String(item.id);
    $("st-form-address").value = item.address || "";
    $("st-form-label").value = item.label || "";
    $("st-form-category").value = item.category || "general";
    $("st-form-notes").value = item.notes || "";
    $("st-form-pinned").checked = Boolean(item.pinned);
    $("st-form-cancel").hidden = false;
    $("st-form-save").textContent = t("st_btn_update");
    $("st-form-label").focus();
  }

  function openSavedTargetsDialog(prefillAddr = "", prefillLabel = "") {
    const dlg = $("saved-targets-dialog");
    if (!dlg) return;
    const existing = prefillAddr ? getSavedTargetByAddress(prefillAddr) : null;
    if (existing) {
      populateSavedTargetFormForEdit(existing);
    } else {
      resetSavedTargetForm(prefillAddr, prefillLabel);
    }
    renderSavedTargetsDialog();
    dlg.showModal();
    refreshSavedTargets();
  }

  function launchRoutePlotterTarget(addr, autoTrace = true) {
    const clean = String(addr || "").trim();
    if (!clean) return;
    switchView("routeplot");
    let tab = getActiveRpTab();
    if (!tab || (tab.status === "running" || tab.status === "discovering" || tab.status === "paused")) {
      if (state.rpTabs.length < MAX_RP_TABS) {
        tab = createRpTab(clean);
        state.rpTabs.push(tab);
        state.rpActiveTabId = tab.id;
      } else if (!tab) {
        tab = state.rpTabs[0];
      }
    }
    tab.target = clean;
    $("rp-target").value = clean;
    renderRpTabsBar();
    renderRpActiveTab();
    if (autoTrace) startRpTrace(tab);
  }

  async function toggleSavedTargetMonitor(item) {
    try {
      const res = await apiJson(`/api/targets/${encodeURIComponent(item.id)}/monitor`, { method: "POST" });
      if (res.public_targets && state.config) {
        state.config.public_targets = res.public_targets;
      }
      state.monitoredTargets = res.public_targets || state.monitoredTargets;
      renderQuickTargets();
      renderRpQuickTargets();
      renderSavedTargetsDialog();
      showToast(`${item.address}: ${res.monitored ? t("st_monitor_on") : t("st_monitor_off")}`);
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  function renderSavedTargetsDialog() {
    const savedList = $("st-saved-list");
    const recentList = $("st-recent-list");
    if (!savedList || !recentList) return;

    const q = ($("st-search-input")?.value || "").trim().toLowerCase();
    const cat = $("st-category-filter")?.value || "all";
    const monitoredSet = new Set((state.monitoredTargets || state.config?.public_targets || []).map((x) => String(x).toLowerCase()));

    const filtered = (state.savedTargets || []).filter((item) => {
      if (cat !== "all" && (item.category || "general") !== cat) return false;
      if (!q) return true;
      return (
        String(item.address || "").toLowerCase().includes(q) ||
        String(item.label || "").toLowerCase().includes(q) ||
        String(item.notes || "").toLowerCase().includes(q)
      );
    });

    savedList.replaceChildren();
    if (filtered.length === 0) {
      const empty = document.createElement("div");
      empty.className = "empty-inline";
      empty.textContent = t("st_empty_saved");
      savedList.appendChild(empty);
    } else {
      for (const item of filtered) {
        const card = document.createElement("div");
        card.className = "st-item";

        const head = document.createElement("div");
        head.className = "st-item-head";

        const title = document.createElement("div");
        title.className = "st-item-title";
        const addrEl = document.createElement("span");
        addrEl.className = "st-item-addr mono";
        addrEl.textContent = item.address;
        title.appendChild(addrEl);
        if (item.label) {
          const lblEl = document.createElement("span");
          lblEl.className = "st-item-label";
          lblEl.textContent = item.label;
          title.appendChild(lblEl);
        }
        const catBadge = document.createElement("span");
        catBadge.className = "st-cat-badge";
        catBadge.textContent = item.category || "general";
        title.appendChild(catBadge);
        head.appendChild(title);

        const meta = document.createElement("div");
        meta.className = "st-item-meta mono";
        const parts = [];
        if (item.use_count) parts.push(`${item.use_count}×`);
        if (item.notes) parts.push(item.notes);
        meta.textContent = parts.join(" • ");

        const actions = document.createElement("div");
        actions.className = "st-item-actions";

        const pinBtn = document.createElement("button");
        pinBtn.type = "button";
        pinBtn.className = "rp-hop-action-btn";
        pinBtn.textContent = item.pinned ? `★ ${t("st_unpin")}` : `☆ ${t("st_pin")}`;
        pinBtn.addEventListener("click", async () => {
          try {
            await apiJson(`/api/targets/${encodeURIComponent(item.id)}`, {
              method: "PUT",
              body: JSON.stringify({ pinned: !item.pinned }),
            });
            await refreshSavedTargets();
          } catch (err) {
            showToast(err.message, "error");
          }
        });

        const rpBtn = document.createElement("button");
        rpBtn.type = "button";
        rpBtn.className = "rp-hop-action-btn";
        rpBtn.textContent = "Route Plotter";
        rpBtn.addEventListener("click", () => {
          $("saved-targets-dialog").close();
          launchRoutePlotterTarget(item.address, true);
        });

        const pingBtn = document.createElement("button");
        pingBtn.type = "button";
        pingBtn.className = "rp-hop-action-btn";
        pingBtn.textContent = t("ping_btn");
        pingBtn.addEventListener("click", () => {
          $("saved-targets-dialog").close();
          launchDiagFromTarget(item.address, "ping");
        });

        const isMon = monitoredSet.has(String(item.address || "").toLowerCase());
        const monBtn = document.createElement("button");
        monBtn.type = "button";
        monBtn.className = "rp-hop-action-btn";
        monBtn.textContent = isMon ? `● ${t("st_monitor_on")}` : t("st_monitor_off");
        monBtn.addEventListener("click", () => toggleSavedTargetMonitor(item));

        const editBtn = document.createElement("button");
        editBtn.type = "button";
        editBtn.className = "rp-hop-action-btn";
        editBtn.textContent = t("st_edit");
        editBtn.addEventListener("click", () => populateSavedTargetFormForEdit(item));

        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "rp-hop-action-btn";
        delBtn.textContent = t("st_delete");
        delBtn.addEventListener("click", async () => {
          try {
            await apiJson(`/api/targets/${encodeURIComponent(item.id)}`, { method: "DELETE" });
            showToast(t("st_deleted_toast"));
            await refreshSavedTargets();
          } catch (err) {
            showToast(err.message, "error");
          }
        });

        actions.append(pinBtn, rpBtn, pingBtn, monBtn, editBtn, delBtn);
        card.append(head);
        if (meta.textContent) card.appendChild(meta);
        card.appendChild(actions);
        savedList.appendChild(card);
      }
    }

    recentList.replaceChildren();
    const recents = (state.recentTargets || []).filter((item) => {
      if (!q) return true;
      return (
        String(item.address || "").toLowerCase().includes(q) ||
        String(item.label || "").toLowerCase().includes(q)
      );
    });
    if (recents.length === 0) {
      const empty = document.createElement("div");
      empty.className = "empty-inline";
      empty.textContent = t("st_empty_recent");
      recentList.appendChild(empty);
    } else {
      for (const rec of recents) {
        const card = document.createElement("div");
        card.className = "st-item";

        const head = document.createElement("div");
        head.className = "st-item-head";
        const title = document.createElement("div");
        title.className = "st-item-title";
        const addrEl = document.createElement("span");
        addrEl.className = "st-item-addr mono";
        addrEl.textContent = rec.address;
        title.appendChild(addrEl);
        if (rec.label) {
          const lblEl = document.createElement("span");
          lblEl.className = "st-item-label";
          lblEl.textContent = rec.label;
          title.appendChild(lblEl);
        }
        const meta = document.createElement("span");
        meta.className = "st-item-meta mono";
        meta.textContent = `${rec.use_count || 1}×`;
        head.append(title, meta);

        const actions = document.createElement("div");
        actions.className = "st-item-actions";

        if (!rec.saved_id && !getSavedTargetByAddress(rec.address)) {
          const saveBtn = document.createElement("button");
          saveBtn.type = "button";
          saveBtn.className = "rp-hop-action-btn";
          saveBtn.textContent = `★ ${t("st_save_ip")}`;
          saveBtn.addEventListener("click", () => resetSavedTargetForm(rec.address, rec.label || ""));
          actions.appendChild(saveBtn);
        }

        const rpBtn = document.createElement("button");
        rpBtn.type = "button";
        rpBtn.className = "rp-hop-action-btn";
        rpBtn.textContent = "Route Plotter";
        rpBtn.addEventListener("click", () => {
          $("saved-targets-dialog").close();
          launchRoutePlotterTarget(rec.address, true);
        });

        const pingBtn = document.createElement("button");
        pingBtn.type = "button";
        pingBtn.className = "rp-hop-action-btn";
        pingBtn.textContent = t("ping_btn");
        pingBtn.addEventListener("click", () => {
          $("saved-targets-dialog").close();
          launchDiagFromTarget(rec.address, "ping");
        });

        actions.append(rpBtn, pingBtn);
        card.append(head, actions);
        recentList.appendChild(card);
      }
    }
  }

  /* ---------- PingPlotter 5 Route Plotter ---------- */
  const MAX_RP_TABS = 4;
  const RP_RING_MAX = 3600;

  function createRpTab(target = "1.1.1.1") {
    const id = `rp-${state.rpNextTabSeq++}`;
    return {
      id,
      target: String(target || "1.1.1.1").trim() || "1.1.1.1",
      resolvedIp: null,
      status: "idle", // idle | discovering | running | paused | stopped | error
      sessionId: null,
      es: null,
      intervalSec: 2.5,
      autoStop: true,
      resolveDns: true,
      cycles: 0,
      hops: [],
      hopBuffers: {},
      selectedHop: null,
      overlayTarget: false,
      windowSec: 300,
      annotations: [],
      routeChanges: [],
    };
  }

  function ensureRpDefaultTab() {
    if (state.rpTabs.length === 0) {
      const firstPub = (state.config?.public_targets && state.config.public_targets[0]) || "1.1.1.1";
      const tab = createRpTab(firstPub);
      state.rpTabs.push(tab);
      state.rpActiveTabId = tab.id;
    }
  }

  function getActiveRpTab() {
    ensureRpDefaultTab();
    return state.rpTabs.find((x) => x.id === state.rpActiveTabId) || state.rpTabs[0];
  }

  function updateRpNavBadge() {
    const badge = $("nav-badge-routeplot");
    if (!badge) return;
    const activeCount = state.rpTabs.filter((tItem) =>
      tItem.status === "running" || tItem.status === "discovering" || tItem.status === "paused"
    ).length;
    badge.textContent = String(activeCount);
  }

  function getRpDestHop(tab) {
    if (!tab || !tab.hops || tab.hops.length === 0) return null;
    if (tab.resolvedIp) {
      const exact = tab.hops.find((h) => h.ip === tab.resolvedIp);
      if (exact) return exact;
    }
    for (let i = tab.hops.length - 1; i >= 0; i -= 1) {
      if (tab.hops[i].ip) return tab.hops[i];
    }
    return tab.hops[tab.hops.length - 1];
  }

  function renderRpTabsBar() {
    const bar = $("rp-tabs-bar");
    if (!bar) return;
    ensureRpDefaultTab();
    bar.replaceChildren();

    for (const tab of state.rpTabs) {
      const pill = document.createElement("div");
      pill.className = `rp-tab${tab.id === state.rpActiveTabId ? " is-active" : ""}`;
      pill.setAttribute("role", "tab");
      pill.setAttribute("aria-selected", String(tab.id === state.rpActiveTabId));
      pill.tabIndex = 0;

      const dot = document.createElement("span");
      dot.className = `rp-tab-dot${
        tab.status === "running" || tab.status === "discovering"
          ? " is-running"
          : tab.status === "paused"
          ? " is-paused"
          : tab.status === "error"
          ? " is-error"
          : ""
      }`;

      const lbl = document.createElement("span");
      lbl.textContent = formatTargetDisplay(tab.target);

      const metrics = document.createElement("span");
      metrics.className = "rp-tab-metrics mono";
      const dest = getRpDestHop(tab);
      if (dest && (tab.cycles > 0 || dest.cur_rtt_ms !== undefined)) {
        const curVal = dest.cur_rtt_ms ?? dest.last_rtt_ms;
        const curTxt = curVal !== null && curVal !== undefined ? `${Number(curVal).toFixed(1)}ms` : "*";
        const plTxt = dest.loss_pct !== undefined && dest.loss_pct !== null ? `${Number(dest.loss_pct).toFixed(0)}%` : "0%";
        metrics.textContent = `${curTxt} • ${plTxt}`;
      }

      const closeBtn = document.createElement("button");
      closeBtn.type = "button";
      closeBtn.className = "rp-tab-close";
      closeBtn.setAttribute("aria-label", "Close tab");
      closeBtn.textContent = "×";
      closeBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        closeRpTab(tab.id);
      });

      pill.append(dot, lbl, metrics, closeBtn);
      pill.addEventListener("click", () => selectRpTab(tab.id));
      pill.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          selectRpTab(tab.id);
        }
      });
      bar.appendChild(pill);
    }

    const addBtn = document.createElement("button");
    addBtn.type = "button";
    addBtn.id = "rp-add-tab-btn";
    addBtn.className = "rp-tab-add";
    addBtn.textContent = "+";
    addBtn.title = "New Route Plotter tab";
    addBtn.disabled = state.rpTabs.length >= MAX_RP_TABS;
    addBtn.addEventListener("click", () => {
      if (state.rpTabs.length >= MAX_RP_TABS) {
        showToast(t("rp_max_tabs"), "warn");
        return;
      }
      const next = createRpTab("1.1.1.1");
      state.rpTabs.push(next);
      selectRpTab(next.id);
    });
    bar.appendChild(addBtn);
    updateRpNavBadge();
  }

  function selectRpTab(tabId) {
    state.rpActiveTabId = tabId;
    renderRpTabsBar();
    renderRpActiveTab();
    drawRpTimeline();
  }

  async function closeRpTab(tabId) {
    const idx = state.rpTabs.findIndex((x) => x.id === tabId);
    if (idx < 0) return;
    const tab = state.rpTabs[idx];
    await stopRpTab(tab);
    state.rpTabs.splice(idx, 1);
    if (state.rpTabs.length === 0) {
      ensureRpDefaultTab();
    } else if (state.rpActiveTabId === tabId) {
      state.rpActiveTabId = state.rpTabs[Math.max(0, idx - 1)].id;
    }
    renderRpTabsBar();
    renderRpActiveTab();
    drawRpTimeline();
  }

  function syncRpControlsFromTab(tab) {
    if (!tab) return;
    $("rp-target").value = tab.target;
    $("rp-interval").value = String(tab.intervalSec);
    $("rp-autostop").checked = Boolean(tab.autoStop);
    $("rp-rdns").checked = Boolean(tab.resolveDns);
    $("rp-overlay-target").checked = Boolean(tab.overlayTarget);

    for (const btn of document.querySelectorAll("[data-rp-window]")) {
      btn.classList.toggle("is-active", Number(btn.dataset.rpWindow) === tab.windowSec);
    }

    const isStreaming = tab.status === "running" || tab.status === "discovering";
    const isPaused = tab.status === "paused";
    $("btn-rp-trace").hidden = isStreaming || isPaused;
    $("btn-rp-pause").hidden = !isStreaming;
    $("btn-rp-resume").hidden = !isPaused;
    $("btn-rp-stop").hidden = !(isStreaming || isPaused);
    $("btn-rp-export-csv").disabled = !tab.sessionId;
  }

  function pushRpSample(tab, hopNum, tsIso, rtt) {
    if (!tab.hopBuffers[hopNum]) tab.hopBuffers[hopNum] = [];
    const buf = tab.hopBuffers[hopNum];
    buf.push({ ts: new Date(tsIso).getTime(), tsIso, rtt });
    if (buf.length > RP_RING_MAX) {
      buf.splice(0, buf.length - RP_RING_MAX);
    }
  }

  function startRpTrace(tabObj = null) {
    const tab = tabObj || getActiveRpTab();
    const targetInput = ($("rp-target")?.value || tab.target || "").trim();
    if (!targetInput) {
      showToast("Target IP / host required.", "warn");
      return;
    }
    if (tab.id === state.rpActiveTabId) {
      tab.target = targetInput;
      tab.intervalSec = Number($("rp-interval").value || 2.5);
      tab.autoStop = $("rp-autostop").checked;
      tab.resolveDns = $("rp-rdns").checked;
    }

    if (tab.es) {
      tab.es.close();
      tab.es = null;
    }

    tab.status = "discovering";
    tab.sessionId = null;
    tab.resolvedIp = null;
    tab.cycles = 0;
    tab.hops = [];
    tab.hopBuffers = {};
    tab.selectedHop = null;
    tab.annotations = [];
    tab.routeChanges = [];

    const stopAfter = tab.autoStop ? 5 : 0;
    const url = `/api/diagnostics/routeplot?target=${encodeURIComponent(tab.target)}&interval=${encodeURIComponent(tab.intervalSec)}&max_hops=0&stop_after_timeouts=${stopAfter}&resolve=${tab.resolveDns ? "true" : "false"}`;

    const es = new EventSource(url);
    tab.es = es;

    const refreshIfActive = () => {
      renderRpTabsBar();
      if (tab.id === state.rpActiveTabId) {
        renderRpActiveTab();
        drawRpTimeline();
      }
    };

    es.addEventListener("start", (e) => {
      const d = JSON.parse(e.data);
      tab.sessionId = d.session_id || tab.sessionId;
      tab.resolvedIp = d.resolved_ip || tab.resolvedIp;
      tab.status = "discovering";
      refreshIfActive();
    });

    es.addEventListener("discovering", (e) => {
      const d = JSON.parse(e.data);
      if (d.session_id) tab.sessionId = d.session_id;
      tab.status = "discovering";
      refreshIfActive();
    });

    es.addEventListener("route_ready", (e) => {
      const d = JSON.parse(e.data);
      if (d.session_id) tab.sessionId = d.session_id;
      if (d.resolved_ip) tab.resolvedIp = d.resolved_ip;
      tab.hops = d.hops || tab.hops;
      tab.status = "running";
      if (!tab.selectedHop && tab.hops.length > 0) {
        const dest = getRpDestHop(tab);
        tab.selectedHop = dest ? dest.hop : tab.hops[0].hop;
      }
      refreshIfActive();
    });

    es.addEventListener("sample", (e) => {
      const d = JSON.parse(e.data);
      tab.status = "running";
      if (d.cycle !== undefined) tab.cycles = d.cycle;
      if (d.resolved_ip) tab.resolvedIp = d.resolved_ip;
      if (Array.isArray(d.hops)) tab.hops = d.hops;

      const tsIso = d.timestamp_utc || new Date().toISOString();
      const sampleRtts = d.sample_rtts || {};
      for (const h of tab.hops) {
        let rtt = null;
        if (Object.prototype.hasOwnProperty.call(sampleRtts, h.hop)) {
          rtt = sampleRtts[h.hop];
        } else if (Object.prototype.hasOwnProperty.call(sampleRtts, String(h.hop))) {
          rtt = sampleRtts[String(h.hop)];
        } else if (h.cur_rtt_ms !== undefined) {
          rtt = h.cur_rtt_ms;
        } else if (h.last_rtt_ms !== undefined) {
          rtt = h.last_rtt_ms;
        }
        pushRpSample(tab, h.hop, tsIso, rtt === undefined ? null : rtt);
      }

      if (!tab.selectedHop && tab.hops.length > 0) {
        const dest = getRpDestHop(tab);
        tab.selectedHop = dest ? dest.hop : tab.hops[0].hop;
      }
      refreshIfActive();
    });

    es.addEventListener("route_change", (e) => {
      const d = JSON.parse(e.data);
      tab.routeChanges.push({
        ts: new Date(d.timestamp_utc || Date.now()).getTime(),
        tsIso: d.timestamp_utc || new Date().toISOString(),
        message: d.message || `Route changed (hop ${d.hop ?? "?"})`,
      });
      refreshIfActive();
    });

    es.addEventListener("annotation", (e) => {
      const d = JSON.parse(e.data);
      const ann = d.annotation || d;
      if (ann && ann.text) {
        const tsIso = ann.timestamp_utc || new Date().toISOString();
        const exists = tab.annotations.some((a) => a.tsIso === tsIso && a.text === ann.text);
        if (!exists) {
          tab.annotations.push({
            ts: new Date(tsIso).getTime(),
            tsIso,
            hop: ann.hop ?? null,
            text: ann.text,
          });
        }
        refreshIfActive();
      }
    });

    es.addEventListener("status", (e) => {
      const d = JSON.parse(e.data);
      if (d.state) tab.status = d.state;
      else if (d.paused === true) tab.status = "paused";
      else if (d.paused === false && tab.status === "paused") tab.status = "running";
      refreshIfActive();
    });

    es.addEventListener("done", () => {
      if (tab.es) {
        tab.es.close();
        tab.es = null;
      }
      tab.status = "stopped";
      refreshIfActive();
    });

    es.onerror = () => {
      if (tab.es) {
        tab.es.close();
        tab.es = null;
      }
      if (tab.cycles === 0 && tab.hops.length === 0) {
        tab.status = "error";
        showToast("Route Plotter stream error. Check target or max active sessions (4).", "error");
      } else {
        tab.status = "stopped";
      }
      refreshIfActive();
    };

    refreshIfActive();
    refreshSavedTargets();
  }

  async function controlRpTab(tab, action, extra = {}) {
    if (!tab || !tab.sessionId) return;
    try {
      await apiJson(`/api/diagnostics/routeplot/${encodeURIComponent(tab.sessionId)}/control`, {
        method: "POST",
        body: JSON.stringify({ action, ...extra }),
      });
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  async function stopRpTab(tab) {
    if (!tab) return;
    if (tab.sessionId && (tab.status === "running" || tab.status === "discovering" || tab.status === "paused")) {
      await controlRpTab(tab, "stop");
    }
    if (tab.es) {
      tab.es.close();
      tab.es = null;
    }
    tab.status = "stopped";
    renderRpTabsBar();
    if (tab.id === state.rpActiveTabId) renderRpActiveTab();
  }

  function computeRpScaleMax(hops) {
    let peak = 20;
    for (const h of hops || []) {
      for (const v of [h.max_rtt_ms, h.worst_rtt_ms, h.cur_rtt_ms, h.last_rtt_ms, h.avg_rtt_ms]) {
        if (typeof v === "number" && Number.isFinite(v) && v > peak) peak = v;
      }
    }
    const steps = [20, 50, 100, 150, 200, 300, 500, 750, 1000, 1500, 2000, 3000];
    for (const s of steps) {
      if (peak <= s) return s;
    }
    return Math.ceil(peak / 500) * 500;
  }

  function renderRpKpis(tab) {
    const stateMap = {
      idle: t("rp_state_idle"),
      discovering: t("rp_state_discovering"),
      running: t("rp_state_running"),
      paused: t("rp_state_paused"),
      stopped: t("rp_state_stopped"),
      error: t("rp_state_error"),
    };
    $("rp-kpi-state").textContent = stateMap[tab.status] || tab.status;
    $("rp-kpi-resolved").textContent = `IP: ${tab.resolvedIp || "—"}`;
    $("rp-kpi-hops").textContent = `Hops: ${(tab.hops || []).length}`;
    $("rp-kpi-cycles").textContent = `Cycles: ${tab.cycles || 0}`;

    const dest = getRpDestHop(tab);
    const curVal = dest ? (dest.cur_rtt_ms ?? dest.last_rtt_ms) : null;
    const avgVal = dest ? dest.avg_rtt_ms : null;
    const lossVal = dest ? dest.loss_pct : null;
    $("rp-kpi-cur").textContent = `Cur: ${curVal !== null && curVal !== undefined ? `${Number(curVal).toFixed(1)} ms` : "—"}`;
    $("rp-kpi-avg").textContent = `Avg: ${avgVal !== null && avgVal !== undefined ? `${Number(avgVal).toFixed(1)} ms` : "—"}`;
    $("rp-kpi-loss").textContent = `Loss: ${lossVal !== null && lossVal !== undefined ? `${Number(lossVal).toFixed(1)}%` : "—"}`;

    const rcChip = $("rp-kpi-rootcause");
    rcChip.className = "sla-chip rp-rootcause-chip";
    const rootHop = (tab.hops || []).find((h) => h.is_root_cause);
    const hasRateLimit = (tab.hops || []).some((h) => h.loss_kind === "icmp_ratelimit");
    if (rootHop) {
      rcChip.classList.add("is-alert");
      rcChip.textContent = `${t("rp_root_cause")}: Hop ${rootHop.hop} (${Number(rootHop.loss_pct || 0).toFixed(1)}%)`;
    } else if (hasRateLimit) {
      rcChip.classList.add("is-ratelimit");
      rcChip.textContent = t("rp_ratelimit_only");
    } else {
      rcChip.classList.add("is-ok");
      rcChip.textContent = t("rp_healthy");
    }
  }

  async function fetchHopRdap(ip, tabId) {
    if (!ip) return;
    if (!state.rdapCache[ip]) {
      try {
        const res = await apiJson(`/api/diagnostics/rdap?ip=${encodeURIComponent(ip)}`);
        state.rdapCache[ip] = res;
      } catch (err) {
        state.rdapCache[ip] = { error: err.message };
      }
    }
    if (tabId === state.rpActiveTabId) {
      renderRpHopTable(getActiveRpTab());
    }
  }

  function renderRpHopTable(tab) {
    const tbody = $("rp-hop-body");
    if (!tbody) return;
    const hops = tab.hops || [];
    const scaleMax = computeRpScaleMax(hops);

    $("rp-scale-label").textContent = `Scale: 0 – ${scaleMax} ms`;
    const scaleHdr = $("rp-scale-header");
    if (scaleHdr) {
      const spans = scaleHdr.querySelectorAll("span");
      if (spans.length === 5) {
        spans[0].textContent = "0";
        spans[1].textContent = String(Math.round(scaleMax * 0.25));
        spans[2].textContent = String(Math.round(scaleMax * 0.5));
        spans[3].textContent = String(Math.round(scaleMax * 0.75));
        spans[4].textContent = `${scaleMax}ms`;
      }
    }

    tbody.replaceChildren();
    if (hops.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 10;
      td.className = "empty-cell";
      td.textContent = tab.status === "discovering" ? t("rp_state_discovering") : t("rp_empty");
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }

    for (const h of hops) {
      const tr = document.createElement("tr");
      if (tab.selectedHop === h.hop) tr.classList.add("rp-row-selected");
      if (h.is_root_cause) tr.classList.add("rp-row-rootcause");
      tr.addEventListener("click", () => {
        tab.selectedHop = h.hop;
        renderRpHopTable(tab);
        updateRpTimelineHopLabel(tab);
        drawRpTimeline();
      });

      const thHop = document.createElement("th");
      thHop.scope = "row";
      thHop.className = "num mono";
      thHop.textContent = String(h.hop);

      const tdCnt = document.createElement("td");
      tdCnt.className = "num mono";
      tdCnt.textContent = String(h.sent ?? h.cnt ?? tab.cycles ?? 0);

      const tdPl = document.createElement("td");
      tdPl.className = "num mono";
      const lossPct = h.loss_pct !== null && h.loss_pct !== undefined ? Number(h.loss_pct) : 0;
      const plSpan = document.createElement("span");
      plSpan.textContent = `${lossPct.toFixed(1)}%`;
      tdPl.appendChild(plSpan);
      if (h.loss_kind === "icmp_ratelimit") {
        const b = document.createElement("span");
        b.className = "rp-loss-badge rp-loss-ratelimit";
        b.title = "ICMP rate-limiting (downstream loss is low)";
        b.textContent = "RL";
        tdPl.appendChild(b);
      } else if (h.loss_kind === "real_loss") {
        const b = document.createElement("span");
        b.className = "rp-loss-badge rp-loss-real";
        b.title = h.is_root_cause ? "Root cause of downstream packet loss" : "Real packet loss";
        b.textContent = h.is_root_cause ? "ROOT" : "LOSS";
        tdPl.appendChild(b);
      }

      const tdHost = document.createElement("td");
      const hostCell = document.createElement("div");
      hostCell.className = "rp-host-cell";
      const hostMain = document.createElement("div");
      hostMain.className = "rp-host-main";

      const zone = (h.zone || (h.ip ? "wan" : "timeout")).toLowerCase();
      const zoneBadge = document.createElement("span");
      zoneBadge.className = `rp-zone-badge rp-zone-${zone}`;
      zoneBadge.textContent = zone.toUpperCase();
      hostMain.appendChild(zoneBadge);

      const hostText = document.createElement("span");
      hostText.className = "mono";
      if (h.ip) {
        hostText.textContent = h.hostname && h.hostname !== h.ip ? `${h.hostname} (${h.ip})` : h.ip;
      } else {
        hostText.textContent = "* (Request timed out)";
      }
      hostMain.appendChild(hostText);
      hostCell.appendChild(hostMain);

      if (h.ip && state.rdapCache[h.ip]) {
        const rd = state.rdapCache[h.ip];
        const rdEl = document.createElement("div");
        rdEl.className = "rp-hop-rdap mono";
        if (rd.error) {
          rdEl.textContent = `ASN: ${rd.error}`;
        } else {
          const bits = [rd.asn, rd.org || rd.name, rd.country, rd.cidr].filter(Boolean);
          rdEl.textContent = bits.join(" • ") || rd.source || "Local";
        }
        hostCell.appendChild(rdEl);
      }

      if (h.ip) {
        const actRow = document.createElement("div");
        actRow.className = "rp-hop-actions";

        const makeAct = (label, fn) => {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "rp-hop-action-btn";
          btn.textContent = label;
          btn.addEventListener("click", (ev) => {
            ev.stopPropagation();
            fn();
          });
          return btn;
        };

        actRow.append(
          makeAct("★", () => openSavedTargetsDialog(h.ip, h.hostname || "")),
          makeAct("Ping", () => launchDiagFromTarget(h.ip, "ping")),
          makeAct("Monitor", async () => {
            try {
              const saved = await apiJson("/api/targets", {
                method: "POST",
                body: JSON.stringify({ address: h.ip, label: h.hostname || "" }),
              });
              if (saved.target?.id) {
                await toggleSavedTargetMonitor(saved.target);
                await refreshSavedTargets();
              }
            } catch (err) {
              showToast(err.message, "error");
            }
          }),
          makeAct("Copy", async () => {
            try {
              await navigator.clipboard.writeText(h.ip);
              showToast(`Copied ${h.ip}`);
            } catch (_) {
              showToast(h.ip);
            }
          }),
          makeAct("ASN?", () => fetchHopRdap(h.ip, tab.id))
        );
        hostCell.appendChild(actRow);
      }
      tdHost.appendChild(hostCell);

      const curVal = h.cur_rtt_ms ?? h.last_rtt_ms;
      const minVal = h.min_rtt_ms ?? h.best_rtt_ms;
      const maxVal = h.max_rtt_ms ?? h.worst_rtt_ms;

      const makeMsCell = (val) => {
        const td = document.createElement("td");
        td.className = "num mono";
        td.textContent = val !== null && val !== undefined ? Number(val).toFixed(1) : "—";
        return td;
      };

      const tdBar = document.createElement("td");
      tdBar.className = "rp-bar-col";
      const barWrap = document.createElement("div");
      barWrap.className = "rp-inline-bar-wrap";
      const grid = document.createElement("div");
      grid.className = "rp-inline-bar-grid";
      barWrap.appendChild(grid);

      const pct = (v) => Math.max(0, Math.min(100, (Number(v) / scaleMax) * 100));
      if (minVal !== null && minVal !== undefined && maxVal !== null && maxVal !== undefined) {
        const left = pct(minVal);
        const right = pct(maxVal);
        const rangeEl = document.createElement("div");
        rangeEl.className = "rp-inline-bar-range";
        rangeEl.style.left = `${left}%`;
        rangeEl.style.width = `${Math.max(1.5, right - left)}%`;
        barWrap.appendChild(rangeEl);
      }
      if (h.avg_rtt_ms !== null && h.avg_rtt_ms !== undefined) {
        const avgEl = document.createElement("div");
        avgEl.className = "rp-inline-bar-avg";
        avgEl.style.left = `${pct(h.avg_rtt_ms)}%`;
        barWrap.appendChild(avgEl);
      }
      if (curVal !== null && curVal !== undefined) {
        const curEl = document.createElement("div");
        curEl.className = "rp-inline-bar-cur";
        curEl.style.left = `${pct(curVal)}%`;
        barWrap.appendChild(curEl);
      }
      tdBar.appendChild(barWrap);

      tr.append(
        thHop,
        tdCnt,
        tdPl,
        tdHost,
        makeMsCell(curVal),
        makeMsCell(h.avg_rtt_ms),
        makeMsCell(minVal),
        makeMsCell(maxVal),
        makeMsCell(h.jitter_ms),
        tdBar
      );
      tbody.appendChild(tr);
    }
  }

  function updateRpTimelineHopLabel(tab) {
    const lbl = $("rp-timeline-hop-label");
    if (!lbl) return;
    if (!tab || !tab.selectedHop) {
      lbl.textContent = "—";
      return;
    }
    const hop = (tab.hops || []).find((h) => h.hop === tab.selectedHop);
    if (!hop) {
      lbl.textContent = `Hop ${tab.selectedHop}`;
      return;
    }
    lbl.textContent = hop.ip ? `Hop ${hop.hop} • ${hop.hostname && hop.hostname !== hop.ip ? `${hop.hostname} (${hop.ip})` : hop.ip}` : `Hop ${hop.hop} • *`;
  }

  function renderRpActiveTab() {
    const tab = getActiveRpTab();
    if (!tab) return;
    syncRpControlsFromTab(tab);
    renderRpKpis(tab);
    renderRpHopTable(tab);
    updateRpTimelineHopLabel(tab);
  }

  function getRpVisibleSamples(tab, hopNum) {
    const buf = (tab.hopBuffers && tab.hopBuffers[hopNum]) || [];
    if (buf.length === 0) return [];
    if (!tab.windowSec || tab.windowSec <= 0) return buf;
    const cutoff = Date.now() - tab.windowSec * 1000;
    return buf.filter((s) => s.ts >= cutoff);
  }

  function drawRpTimeline(targetCanvas = null, targetTab = null, customSize = null) {
    const canvas = targetCanvas || $("rp-timeline-canvas");
    const tab = targetTab || getActiveRpTab();
    if (!canvas || !tab) return;

    const { ctx, w, h } = customSize
      ? { ctx: canvas.getContext("2d"), w: customSize.w, h: customSize.h }
      : setupCanvasSize(canvas);
    if (!customSize) ctx.clearRect(0, 0, w, h);

    const hopNum = tab.selectedHop || (getRpDestHop(tab)?.hop ?? null);
    const samples = hopNum ? getRpVisibleSamples(tab, hopNum) : [];

    const pad = { left: 50, right: 16, top: 18, bottom: 26 };
    const cw = Math.max(20, w - pad.left - pad.right);
    const ch = Math.max(20, h - pad.top - pad.bottom);

    if (samples.length === 0) {
      ctx.fillStyle = "#94A3B8";
      ctx.font = "12px 'Fira Sans', sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("Waiting for Route Plotter samples...", w / 2, h / 2);
      canvas._rpMeta = null;
      return;
    }

    const destHop = getRpDestHop(tab);
    const showOverlay = tab.overlayTarget && destHop && destHop.hop !== hopNum;
    const overlaySamples = showOverlay ? getRpVisibleSamples(tab, destHop.hop) : [];

    let maxRtt = 20;
    for (const s of samples) {
      if (s.rtt !== null && s.rtt > maxRtt) maxRtt = s.rtt;
    }
    for (const s of overlaySamples) {
      if (s.rtt !== null && s.rtt > maxRtt) maxRtt = s.rtt;
    }
    maxRtt = Math.ceil((maxRtt * 1.15) / 10) * 10;

    const minTs = samples[0].ts;
    const maxTs = Math.max(minTs + 1000, samples[samples.length - 1].ts);
    const xForTs = (ts) => pad.left + ((ts - minTs) / (maxTs - minTs)) * cw;
    const yForRtt = (rtt) => pad.top + ch - (Math.min(maxRtt, Math.max(0, rtt)) / maxRtt) * ch;

    // Horizontal grid & Y labels
    ctx.strokeStyle = "rgba(148, 163, 184, 0.14)";
    ctx.lineWidth = 1;
    ctx.fillStyle = "#94A3B8";
    ctx.font = "10px 'Fira Code', monospace";
    ctx.textAlign = "right";
    for (let i = 0; i <= 4; i += 1) {
      const val = (maxRtt * i) / 4;
      const y = pad.top + ch - (ch * i) / 4;
      ctx.beginPath();
      ctx.moveTo(pad.left, y);
      ctx.lineTo(pad.left + cw, y);
      ctx.stroke();
      ctx.fillText(`${Math.round(val)}ms`, pad.left - 6, y + 3);
    }

    // X-axis time labels
    ctx.textAlign = "center";
    for (let i = 0; i <= 4; i += 1) {
      const ts = minTs + ((maxTs - minTs) * i) / 4;
      const x = pad.left + (cw * i) / 4;
      ctx.fillText(formatTimeShort(new Date(ts).toISOString()), x, h - 8);
    }

    // Packet loss full-height red bars
    const barW = Math.max(2, Math.min(8, cw / Math.max(10, samples.length)));
    ctx.fillStyle = "rgba(239, 68, 68, 0.48)";
    for (const s of samples) {
      if (s.rtt === null) {
        const x = xForTs(s.ts);
        ctx.fillRect(x - barW / 2, pad.top, barW, ch);
      }
    }

    // Focused hop RTT area fill & line
    ctx.strokeStyle = "#38BDF8";
    ctx.lineWidth = 2;
    ctx.beginPath();
    let started = false;
    let firstX = null;
    let lastX = null;
    for (const s of samples) {
      if (s.rtt === null) {
        started = false;
        continue;
      }
      const x = xForTs(s.ts);
      const y = yForRtt(s.rtt);
      if (firstX === null) firstX = x;
      lastX = x;
      if (!started) {
        ctx.moveTo(x, y);
        started = true;
      } else {
        ctx.lineTo(x, y);
      }
    }
    ctx.stroke();

    if (firstX !== null && lastX !== null) {
      ctx.save();
      ctx.fillStyle = "rgba(56, 189, 248, 0.12)";
      ctx.beginPath();
      let segStart = null;
      let prevX = null;
      for (const s of samples) {
        if (s.rtt === null) {
          if (segStart !== null && prevX !== null) {
            ctx.lineTo(prevX, pad.top + ch);
            ctx.lineTo(segStart, pad.top + ch);
            ctx.closePath();
          }
          segStart = null;
          continue;
        }
        const x = xForTs(s.ts);
        const y = yForRtt(s.rtt);
        if (segStart === null) {
          segStart = x;
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }
        prevX = x;
      }
      if (segStart !== null && prevX !== null) {
        ctx.lineTo(prevX, pad.top + ch);
        ctx.lineTo(segStart, pad.top + ch);
        ctx.closePath();
      }
      ctx.fill();
      ctx.restore();
    }

    // Overlay Target dashed line
    if (showOverlay && overlaySamples.length > 0) {
      ctx.save();
      ctx.strokeStyle = "#F59E0B";
      ctx.lineWidth = 1.5;
      ctx.setLineDash([5, 4]);
      ctx.beginPath();
      let oStarted = false;
      for (const s of overlaySamples) {
        if (s.rtt === null) {
          oStarted = false;
          continue;
        }
        const x = xForTs(s.ts);
        const y = yForRtt(s.rtt);
        if (!oStarted) {
          ctx.moveTo(x, y);
          oStarted = true;
        } else {
          ctx.lineTo(x, y);
        }
      }
      ctx.stroke();
      ctx.restore();
    }

    // Route change purple dashed vertical lines
    for (const rc of tab.routeChanges || []) {
      if (rc.ts < minTs || rc.ts > maxTs) continue;
      const x = xForTs(rc.ts);
      ctx.save();
      ctx.strokeStyle = "#A855F7";
      ctx.lineWidth = 1.5;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(x, pad.top);
      ctx.lineTo(x, pad.top + ch);
      ctx.stroke();
      ctx.restore();
    }

    // Annotation flag markers
    for (const ann of tab.annotations || []) {
      if (ann.ts < minTs || ann.ts > maxTs) continue;
      const x = xForTs(ann.ts);
      ctx.save();
      ctx.strokeStyle = "#F59E0B";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(x, pad.top);
      ctx.lineTo(x, pad.top + ch);
      ctx.stroke();

      ctx.fillStyle = "#F59E0B";
      ctx.beginPath();
      ctx.moveTo(x, pad.top);
      ctx.lineTo(x + 10, pad.top + 5);
      ctx.lineTo(x, pad.top + 10);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    if (!customSize) {
      canvas._rpMeta = { pad, cw, ch, minTs, maxTs, samples };
    }
  }

  function openRpNoteDialog(timestampUtc = null) {
    const tab = getActiveRpTab();
    const dlg = $("rp-note-dialog");
    if (!dlg || !tab) return;
    $("rp-note-ts").value = timestampUtc || new Date().toISOString();
    $("rp-note-text").value = "";

    const hopSel = $("rp-note-hop");
    hopSel.replaceChildren();
    const allOpt = document.createElement("option");
    allOpt.value = "";
    allOpt.textContent = t("rp_note_all_hops");
    hopSel.appendChild(allOpt);
    for (const h of tab.hops || []) {
      const opt = document.createElement("option");
      opt.value = String(h.hop);
      opt.textContent = `Hop ${h.hop}${h.ip ? ` (${h.ip})` : ""}`;
      if (tab.selectedHop === h.hop) opt.selected = true;
      hopSel.appendChild(opt);
    }
    dlg.showModal();
    requestAnimationFrame(() => $("rp-note-text").focus());
  }

  function exportRpCsv(tab) {
    if (!tab || !tab.sessionId) {
      showToast("Start a Route Plotter trace first.", "warn");
      return;
    }
    const a = document.createElement("a");
    a.href = `/api/diagnostics/routeplot/${encodeURIComponent(tab.sessionId)}/export?format=csv`;
    a.download = `routeplot-${tab.target.replace(/[^a-zA-Z0-9._-]/g, "_")}.csv`;
    document.body.appendChild(a);
    a.click();
    a.remove();
  }

  function exportRpPng(tab) {
    if (!tab) return;
    const hops = tab.hops || [];
    const rowH = 26;
    const tableH = Math.max(1, hops.length) * rowH + 34;
    const timelineH = 220;
    const annCount = (tab.annotations || []).length;
    const annH = annCount > 0 ? 32 + annCount * 18 : 0;
    const W = 1140;
    const H = 86 + tableH + timelineH + annH + 24;

    const out = document.createElement("canvas");
    out.width = W;
    out.height = H;
    const ctx = out.getContext("2d");

    // #0F172A OLED background
    ctx.fillStyle = "#0F172A";
    ctx.fillRect(0, 0, W, H);

    // Header
    ctx.fillStyle = "#F8FAFC";
    ctx.font = "bold 18px 'Fira Sans', sans-serif";
    ctx.fillText(`StillUp Route Plotter — ${formatTargetDisplay(tab.target)} (${tab.resolvedIp || tab.target})`, 24, 34);
    ctx.fillStyle = "#94A3B8";
    ctx.font = "12px 'Fira Code', monospace";
    const dest = getRpDestHop(tab);
    const curTxt = dest && (dest.cur_rtt_ms ?? dest.last_rtt_ms) != null ? `${Number(dest.cur_rtt_ms ?? dest.last_rtt_ms).toFixed(1)} ms` : "—";
    const lossTxt = dest && dest.loss_pct != null ? `${Number(dest.loss_pct).toFixed(1)}%` : "0%";
    ctx.fillText(`Cycles: ${tab.cycles || 0}  •  Dest Cur: ${curTxt}  •  Dest Loss: ${lossTxt}  •  Generated: ${new Date().toISOString()}`, 24, 56);

    // Hop Table Header
    const scaleMax = computeRpScaleMax(hops);
    let y = 84;
    ctx.fillStyle = "#1E293B";
    ctx.fillRect(24, y, W - 48, 28);
    ctx.fillStyle = "#CBD5E1";
    ctx.font = "bold 11px 'Fira Code', monospace";
    ctx.fillText("Hop", 32, y + 18);
    ctx.fillText("Cnt", 72, y + 18);
    ctx.fillText("PL%", 120, y + 18);
    ctx.fillText("IP / Hostname", 180, y + 18);
    ctx.fillText("Cur", 540, y + 18);
    ctx.fillText("Avg", 605, y + 18);
    ctx.fillText("Min", 670, y + 18);
    ctx.fillText("Max", 735, y + 18);
    ctx.fillText(`Latency (0-${scaleMax}ms)`, 810, y + 18);
    y += 30;

    ctx.font = "12px 'Fira Code', monospace";
    for (const h of hops) {
      if (h.is_root_cause) {
        ctx.fillStyle = "rgba(239, 68, 68, 0.16)";
        ctx.fillRect(24, y, W - 48, rowH - 2);
      }
      ctx.fillStyle = "#F8FAFC";
      ctx.fillText(String(h.hop), 32, y + 17);
      ctx.fillText(String(h.sent ?? tab.cycles ?? 0), 72, y + 17);
      ctx.fillStyle = h.loss_kind === "real_loss" ? "#FCA5A5" : "#CBD5E1";
      ctx.fillText(`${Number(h.loss_pct || 0).toFixed(1)}%`, 120, y + 17);

      ctx.fillStyle = "#E2E8F0";
      const hostStr = h.ip ? (h.hostname && h.hostname !== h.ip ? `${h.hostname} (${h.ip})` : h.ip) : "*";
      ctx.fillText(hostStr.slice(0, 42), 180, y + 17);

      const fms = (v) => (v !== null && v !== undefined ? Number(v).toFixed(1) : "—");
      ctx.fillText(fms(h.cur_rtt_ms ?? h.last_rtt_ms), 540, y + 17);
      ctx.fillText(fms(h.avg_rtt_ms), 605, y + 17);
      ctx.fillText(fms(h.min_rtt_ms ?? h.best_rtt_ms), 670, y + 17);
      ctx.fillText(fms(h.max_rtt_ms ?? h.worst_rtt_ms), 735, y + 17);

      // Inline bar
      const bx = 810;
      const bw = 290;
      ctx.fillStyle = "#1B2336";
      ctx.fillRect(bx, y + 5, bw, 14);
      const px = (v) => bx + Math.max(0, Math.min(1, Number(v) / scaleMax)) * bw;
      const minV = h.min_rtt_ms ?? h.best_rtt_ms;
      const maxV = h.max_rtt_ms ?? h.worst_rtt_ms;
      if (minV != null && maxV != null) {
        ctx.fillStyle = "rgba(56, 189, 248, 0.35)";
        ctx.fillRect(px(minV), y + 8, Math.max(3, px(maxV) - px(minV)), 8);
      }
      if (h.avg_rtt_ms != null) {
        ctx.fillStyle = "#F59E0B";
        ctx.fillRect(px(h.avg_rtt_ms) - 1, y + 5, 2, 14);
      }
      const curV = h.cur_rtt_ms ?? h.last_rtt_ms;
      if (curV != null) {
        ctx.fillStyle = "#22C55E";
        ctx.beginPath();
        ctx.arc(px(curV), y + 12, 4, 0, Math.PI * 2);
        ctx.fill();
      }
      y += rowH;
    }

    // Timeline composite
    y += 12;
    ctx.save();
    ctx.translate(24, y);
    ctx.fillStyle = "#1B2336";
    ctx.fillRect(0, 0, W - 48, timelineH);
    drawRpTimeline(out, tab, { w: W - 48, h: timelineH });
    ctx.restore();
    y += timelineH + 18;

    // Annotations list
    if (annCount > 0) {
      ctx.fillStyle = "#F59E0B";
      ctx.font = "bold 12px 'Fira Sans', sans-serif";
      ctx.fillText("Annotations:", 24, y);
      y += 18;
      ctx.fillStyle = "#CBD5E1";
      ctx.font = "11px 'Fira Code', monospace";
      for (const ann of tab.annotations) {
        ctx.fillText(`• ${ann.tsIso} ${ann.hop ? `[Hop ${ann.hop}] ` : ""}${ann.text}`, 32, y);
        y += 18;
      }
    }

    const link = document.createElement("a");
    link.href = out.toDataURL("image/png");
    link.download = `stillup-routeplot-${tab.target.replace(/[^a-zA-Z0-9._-]/g, "_")}.png`;
    document.body.appendChild(link);
    link.click();
    link.remove();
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
    $("apps-state-filter")?.addEventListener("change", refreshApps);
    $("apps-flagged-only")?.addEventListener("change", refreshApps);
    $("apps-rdns")?.addEventListener("change", refreshApps);
    $("btn-refresh-apps").addEventListener("click", refreshApps);
    $("apps-flagged-card")?.addEventListener("click", () => {
      const cb = $("apps-flagged-only");
      if (cb) {
        cb.checked = !cb.checked;
        refreshApps();
      }
    });
    $("btn-apps-export-csv")?.addEventListener("click", () => {
      const includeLocal = Boolean($("apps-include-local")?.checked);
      const proto = state.appsProto || "ALL";
      const url = `/api/apps/export?format=csv&include_local=${includeLocal ? "true" : "false"}&protocol=${encodeURIComponent(proto)}`;
      const a = document.createElement("a");
      a.href = url;
      a.download = "";
      document.body.appendChild(a);
      a.click();
      a.remove();
    });
    for (const btn of document.querySelectorAll("[data-apps-tab]")) {
      btn.addEventListener("click", () => switchAppsTab(btn.dataset.appsTab));
    }
    for (const btn of document.querySelectorAll("#apps-proto-group [data-proto]")) {
      btn.addEventListener("click", () => {
        state.appsProto = btn.dataset.proto || "ALL";
        for (const b of document.querySelectorAll("#apps-proto-group [data-proto]")) {
          b.classList.toggle("is-active", b === btn);
        }
        refreshApps();
      });
    }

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

    // Saved Targets & Diagnostics shortcuts
    $("btn-diag-save-target")?.addEventListener("click", () => {
      openSavedTargetsDialog(($("diag-target").value || "").trim(), "");
    });
    $("btn-diag-saved-targets")?.addEventListener("click", () => openSavedTargetsDialog());
    $("btn-diag-to-routeplot")?.addEventListener("click", () => {
      const target = ($("diag-target").value || "").trim() || "1.1.1.1";
      launchRoutePlotterTarget(target, false);
    });

    $("btn-rp-save-target")?.addEventListener("click", () => {
      openSavedTargetsDialog(($("rp-target").value || "").trim(), "");
    });
    $("btn-rp-saved-targets")?.addEventListener("click", () => openSavedTargetsDialog());

    $("st-search-input")?.addEventListener("input", () => renderSavedTargetsDialog());
    $("st-category-filter")?.addEventListener("change", () => renderSavedTargetsDialog());
    $("st-form-cancel")?.addEventListener("click", () => resetSavedTargetForm());

    $("st-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      const editId = ($("st-edit-id").value || "").trim();
      const payload = {
        address: ($("st-form-address").value || "").trim(),
        label: ($("st-form-label").value || "").trim(),
        category: $("st-form-category").value || "general",
        notes: ($("st-form-notes").value || "").trim(),
        pinned: $("st-form-pinned").checked,
      };
      if (!payload.address) return;
      try {
        if (editId) {
          await apiJson(`/api/targets/${encodeURIComponent(editId)}`, {
            method: "PUT",
            body: JSON.stringify(payload),
          });
        } else {
          await apiJson("/api/targets", {
            method: "POST",
            body: JSON.stringify(payload),
          });
        }
        resetSavedTargetForm();
        showToast(t("st_saved_toast"));
        await refreshSavedTargets();
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    // Route Plotter Controls
    $("rp-target")?.addEventListener("input", (e) => {
      const tab = getActiveRpTab();
      if (tab && tab.status === "idle") {
        tab.target = e.target.value;
        renderRpTabsBar();
      }
    });

    $("rp-interval")?.addEventListener("change", async (e) => {
      const tab = getActiveRpTab();
      if (!tab) return;
      tab.intervalSec = Number(e.target.value || 2.5);
      if (tab.sessionId && (tab.status === "running" || tab.status === "paused")) {
        await controlRpTab(tab, "interval", { interval_sec: tab.intervalSec });
      }
    });

    $("rp-autostop")?.addEventListener("change", (e) => {
      const tab = getActiveRpTab();
      if (tab) tab.autoStop = e.target.checked;
    });

    $("rp-rdns")?.addEventListener("change", (e) => {
      const tab = getActiveRpTab();
      if (tab) tab.resolveDns = e.target.checked;
    });

    $("rp-overlay-target")?.addEventListener("change", (e) => {
      const tab = getActiveRpTab();
      if (tab) {
        tab.overlayTarget = e.target.checked;
        drawRpTimeline();
      }
    });

    for (const btn of document.querySelectorAll("[data-rp-window]")) {
      btn.addEventListener("click", () => {
        const tab = getActiveRpTab();
        if (!tab) return;
        tab.windowSec = Number(btn.dataset.rpWindow || 0);
        for (const b of document.querySelectorAll("[data-rp-window]")) {
          b.classList.toggle("is-active", b === btn);
        }
        drawRpTimeline();
      });
    }

    $("btn-rp-trace")?.addEventListener("click", () => startRpTrace(getActiveRpTab()));
    $("btn-rp-pause")?.addEventListener("click", async () => {
      const tab = getActiveRpTab();
      if (!tab) return;
      await controlRpTab(tab, "pause");
      tab.status = "paused";
      renderRpTabsBar();
      renderRpActiveTab();
    });
    $("btn-rp-resume")?.addEventListener("click", async () => {
      const tab = getActiveRpTab();
      if (!tab) return;
      await controlRpTab(tab, "resume");
      tab.status = "running";
      renderRpTabsBar();
      renderRpActiveTab();
    });
    $("btn-rp-stop")?.addEventListener("click", () => stopRpTab(getActiveRpTab()));
    $("btn-rp-reset")?.addEventListener("click", async () => {
      const tab = getActiveRpTab();
      if (!tab) return;
      if (tab.sessionId && (tab.status === "running" || tab.status === "paused")) {
        await controlRpTab(tab, "reset");
      }
      tab.cycles = 0;
      tab.hopBuffers = {};
      tab.annotations = [];
      tab.routeChanges = [];
      for (const h of tab.hops || []) {
        h.sent = 0;
        h.loss_pct = 0;
        h.cur_rtt_ms = null;
        h.avg_rtt_ms = null;
        h.min_rtt_ms = null;
        h.max_rtt_ms = null;
        h.jitter_ms = null;
      }
      renderRpTabsBar();
      renderRpActiveTab();
      drawRpTimeline();
    });
    $("btn-rp-retrace")?.addEventListener("click", async () => {
      const tab = getActiveRpTab();
      if (!tab) return;
      if (tab.sessionId && (tab.status === "running" || tab.status === "paused")) {
        await controlRpTab(tab, "rediscover");
        showToast("Re-discovering route...");
      } else {
        startRpTrace(tab);
      }
    });
    $("btn-rp-note")?.addEventListener("click", () => openRpNoteDialog());
    $("btn-rp-export-png")?.addEventListener("click", () => exportRpPng(getActiveRpTab()));
    $("btn-rp-export-csv")?.addEventListener("click", () => exportRpCsv(getActiveRpTab()));

    $("rp-note-cancel")?.addEventListener("click", () => $("rp-note-dialog")?.close());
    $("rp-note-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      const tab = getActiveRpTab();
      if (!tab) return;
      const text = ($("rp-note-text").value || "").trim();
      const tsIso = ($("rp-note-ts").value || "").trim() || new Date().toISOString();
      const hopRaw = $("rp-note-hop").value;
      const hop = hopRaw ? Number(hopRaw) : null;
      if (!text) return;

      if (tab.sessionId) {
        try {
          await apiJson(`/api/diagnostics/routeplot/${encodeURIComponent(tab.sessionId)}/annotate`, {
            method: "POST",
            body: JSON.stringify({ text, hop, timestamp_utc: tsIso }),
          });
        } catch (err) {
          showToast(err.message, "error");
        }
      }

      const exists = tab.annotations.some((a) => a.tsIso === tsIso && a.text === text);
      if (!exists) {
        tab.annotations.push({ ts: new Date(tsIso).getTime(), tsIso, hop, text });
      }
      $("rp-note-dialog").close();
      drawRpTimeline();
    });

    const rpCanvas = $("rp-timeline-canvas");
    const rpTip = $("rp-timeline-tooltip");
    if (rpCanvas) {
      rpCanvas.addEventListener("click", (e) => {
        const meta = rpCanvas._rpMeta;
        if (!meta) {
          openRpNoteDialog();
          return;
        }
        const rect = rpCanvas.getBoundingClientRect();
        const frac = Math.min(1, Math.max(0, (e.clientX - rect.left - meta.pad.left) / meta.cw));
        const ts = Math.round(meta.minTs + frac * (meta.maxTs - meta.minTs));
        openRpNoteDialog(new Date(ts).toISOString());
      });

      rpCanvas.addEventListener("mousemove", (e) => {
        const meta = rpCanvas._rpMeta;
        if (!meta || !rpTip || !meta.samples.length) return;
        const rect = rpCanvas.getBoundingClientRect();
        const frac = Math.min(1, Math.max(0, (e.clientX - rect.left - meta.pad.left) / meta.cw));
        const targetTs = meta.minTs + frac * (meta.maxTs - meta.minTs);
        let closest = meta.samples[0];
        let bestDist = Math.abs(closest.ts - targetTs);
        for (const s of meta.samples) {
          const d = Math.abs(s.ts - targetTs);
          if (d < bestDist) {
            bestDist = d;
            closest = s;
          }
        }
        rpTip.hidden = false;
        rpTip.style.left = `${Math.min(rect.width - 170, Math.max(8, e.clientX - rect.left + 12))}px`;
        rpTip.style.top = `${Math.max(8, e.clientY - rect.top - 28)}px`;
        rpTip.textContent = `${formatTimeShort(closest.tsIso)} • ${closest.rtt !== null ? `${Number(closest.rtt).toFixed(1)} ms` : "LOSS"}`;
      });

      rpCanvas.addEventListener("mouseleave", () => {
        if (rpTip) rpTip.hidden = true;
      });
    }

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
        if (state.activeView === "routeplot") {
          drawRpTimeline();
        }
        if (state.activeView === "apps") drawBandwidthChart("bandwidth-chart", null);
      });
      ro.observe($("latency-chart"));
      ro.observe($("jitter-loss-chart"));
      ro.observe($("overview-bandwidth-chart"));
      ro.observe($("bandwidth-chart"));
      ro.observe($("diag-ping-chart"));
      ro.observe($("diag-bb-chart"));
      if ($("rp-timeline-canvas")) ro.observe($("rp-timeline-canvas"));
    }

    // Command Palette (Ctrl+K)
    function getCommandItems() {
      const isTr = state.lang === "tr";
      return [
        { label: t("nav_overview"), hint: "View", run: () => switchView("overview") },
        { label: t("nav_diagnostics"), hint: "View", run: () => switchView("diagnostics") },
        { label: t("nav_routeplot"), hint: "View", run: () => switchView("routeplot") },
        { label: t("nav_logs"), hint: "View", run: () => switchView("logs") },
        { label: t("nav_apps"), hint: "View", run: () => switchView("apps") },
        { label: t("nav_incidents"), hint: "View", run: () => switchView("incidents") },
        { label: t("nav_reports"), hint: "View", run: () => switchView("reports") },
        { label: t("nav_settings"), hint: "View", run: () => switchView("settings") },
        { label: t("st_open_book"), hint: "Targets", run: () => openSavedTargetsDialog() },
        { label: `${t("nav_routeplot")}: ${t("rp_btn_trace")}`, hint: "RoutePlot", run: () => { switchView("routeplot"); startRpTrace(getActiveRpTab()); } },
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
      state.savedTargets = boot.saved_targets || [];
      state.recentTargets = boot.recent_targets || [];
      state.monitoredTargets = boot.config?.public_targets || [];
      state.logs = boot.logs || [];
      state.throughputHistory = boot.throughput_history || [];
      populateProfileSelector(boot.profiles || [], boot.current_profile || null);
      renderTargetToggles();
      updateSavedTargetsDatalist();
      ensureRpDefaultTab();
      renderRpTabsBar();
      if (boot.dns_reachable !== undefined) state.dnsReachable = boot.dns_reachable;
      if (boot.dns_avg_rtt_ms !== undefined) state.dnsAvgRttMs = boot.dns_avg_rtt_ms;
      if (boot.interface_info) {
        renderInterfaceTelemetry(boot.interface_info);
      } else {
        apiJson("/api/interface").then((info) => renderInterfaceTelemetry(info)).catch(() => {});
      }

      populateSettingsForm(boot.config);
      renderQuickTargets();
      renderRpQuickTargets();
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
