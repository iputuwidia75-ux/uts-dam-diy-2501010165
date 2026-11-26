# Data Ethics Checklist — UTS DAM

Ni Putu Widia Novita Kirani (2501010165)

| Butir | Pernyataan | Status | Bukti |
|---|---|---|---|
| 1. Tujuan & minimisasi data | Hanya data yang perlu untuk analisis destinasi, kunjungan, cuaca, wilayah | ✔ | Kaggle 11 kolom; user.csv & tourism_rating.csv tidak diunduh; API hanya 4 variabel cuaca |
| 2. Lisensi & ketentuan portal | Lisensi/ketentuan setiap sumber diperiksa & dicatat | ✔ | Kaggle: Data files © Original Authors (tanpa lisensi  | Statistik Kepariwisataan DIY 2025: Informasi publik badan publik (UU No. 14/2008 | Open-Meteo Historical Weather API: CC BY 4.0 (Weather data by Open-Meteo.com), n | Wikipedia: CC BY-SA 4.0 |
| 3. Sumber terlarang tidak dipakai | Tanpa Booking/Agoda/Traveloka/tiket.com/Airbnb/Tripadvisor/Google Maps/medsos | ✔ | domain terlarang di provenance: tidak ada |
| 4. Kepatuhan robots.txt | Halaman scraping diizinkan & Crawl-delay dipatuhi | ✔ | can_fetch=True, crawl_delay=None; bukti: data/raw/wikipedia_robots.txt, docs/bukti_robots_wikipedia.json |
| 5. Request bertanggung jawab | timeout, User-Agent ber-email, jeda, retry/backoff | ✔ | timeout=30s, jeda=2s, UA='UTS-DAM-INSTIKI/1.0 (tugas akademik; kontak: iputuwidia75@gmail.com)', panggilan API=5 |
| 6. Keamanan kredensial | Tidak ada API key/token di notebook; kredensial via .env (di-.gitignore) | ✔ | pola key di kode notebook: tidak ada; .env ada: False |
| 7. Privasi (PII / quasi-identifier) | Tidak ada data pribadi; data agregat tempat | ✔ | pola PII: {'kaggle': {'email': 0, 'telepon': 0, 'NIK (16 digit)': 0}, 'pdf_dtw': {'email': 0, 'telepon': 0, 'NIK (16 digit)': 0}}; sel bernilai 1-2 kunjungan: 7 |
| 8. Integritas & provenance | File mentah tidak diubah; MD5, URL, tanggal akses, lisensi tercatat; ekstraksi divalidasi | ✔ | 9 file mentah di provenance.csv; selisih ekstraksi PDF vs total resmi: {'bantul': 0, 'gunungkidul': 0, 'kulonprogo': 0, 'sleman': 0, 'yogyakarta': 3692} |
| 9. Keterbatasan, bias & atribusi | Keterbatasan diungkap; sumber diberi atribusi | ✔ | Kaggle snapshot 2021; 53 destinasi PDF tanpa data; 29/126 destinasi Kaggle tercocokkan; cuaca 1 titik/kabupaten |

Atribusi: dataset Kaggle *Indonesia Tourism Destination* (aprabowo); Dinas Pariwisata DIY; Weather data by Open-Meteo.com (CC BY 4.0); Wikipedia (CC BY-SA 4.0).
