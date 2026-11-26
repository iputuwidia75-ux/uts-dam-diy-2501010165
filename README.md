# UTS Data Acquisition & Management — Destinasi & Kunjungan Wisata DIY 2025

**Ni Putu Widia Novita Kirani — 2501010165 — Informatika INSTIKI, Kelas F**
Dosen: Dr. I Gede Totok Suryawan, S.Kom., M.T.

Topik sektor **pariwisata**: atribut destinasi wisata Yogyakarta (Kaggle), jumlah kunjungan resmi 2025 per destinasi & per bulan (Dinas Pariwisata DIY), cuaca harian 2025 (Open-Meteo), dan luas/penduduk kabupaten/kota (Wikipedia).

## Sumber data
| Cara | Sumber | File mentah | Lisensi |
|---|---|---|---|
| (a) Berkas — **Kaggle** | [Indonesia Tourism Destination](https://www.kaggle.com/datasets/aprabowo/indonesia-tourism-destination) — `tourism_with_id.csv`, 437 baris (126 Yogyakarta) | `data/raw/tourism_with_id.csv` | "Data files © Original Authors" (bukan lisensi terbuka; akademik non-komersial + atribusi) |
| (a) Berkas pendukung | Statistik Kepariwisataan DIY 2025 — Dinas Pariwisata DIY (PDF, BAB III) | `data/raw/BUKU_STATISTIK_PARIWISATA_2025.pdf` | Informasi publik (UU 14/2008 KIP) |
| (b) API | [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) — 5 titik × 365 hari | `data/raw/openmeteo_<wilayah>_2025.json` | CC BY 4.0 |
| (c) Scraping | [Wikipedia: Daerah Istimewa Yogyakarta](https://id.wikipedia.org/wiki/Daerah_Istimewa_Yogyakarta) — tabel kabupaten/kota | `data/raw/wikipedia_diy.html`, `data/raw/wikipedia_robots.txt` | CC BY-SA 4.0 |

Semua file di `data/raw/` disimpan **tanpa diubah**; URL, tanggal akses, lisensi, dan **MD5** tiap file ada di [`provenance.csv`](provenance.csv).

## Diagram alur

```mermaid
flowchart LR
    subgraph SUMBER
      A1["(a) Kaggle<br/>tourism_with_id.csv"]
      A2["(a) PDF Dinas<br/>Pariwisata DIY 2025"]
      B["(b) Open-Meteo API"]
      C["(c) Wikipedia<br/>+ robots.txt"]
    end
    subgraph RAW["data/raw (tanpa diubah, MD5)"]
      R1[CSV 437 baris]
      R2[PDF 113 hal.]
      R3[5 file JSON]
      R4[HTML + robots.txt]
    end
    subgraph INTERIM["data/interim"]
      I1["read_csv<br/>sep/encoding/dtype"]
      I2["pdftotext + regex<br/>389 destinasi"]
      I3["1.825 baris harian<br/>→ 60 bulanan"]
      I4["5 kab/kota<br/>luas & penduduk"]
    end
    A1 --> R1 --> I1
    A2 --> R2 --> I2
    B --> R3 --> I3
    C --> R4 --> I4
    I2 -->|"wilayah+bulan · one_to_one"| M1{{M1/M2}}
    I3 --> M1
    I4 -->|"wilayah · many_to_one"| M1
    I1 -->|"nama · one_to_one"| M3{{M3/M4}}
    I2 --> M3
    I4 -->|"wilayah · many_to_one"| M3
    M1 --> O1[(kunjungan_cuaca_wilayah_bulanan_2025.csv)]
    M3 --> O2[(destinasi_kaggle_kunjungan_2025.csv)]
    O1 & O2 --> META[metadata.json · provenance.csv · data_ethics_checklist.md]
```

## Visualisasi

| | |
|---|---|
| **Diagram alur** ![](docs/diagram_alur.png) | **Profil dataset Kaggle** ![](docs/grafik_1_profil_kaggle.png) |
| **Kunjungan PDF & validasi** ![](docs/grafik_2_kunjungan_pdf.png) | **Cuaca hasil API** ![](docs/grafik_3_cuaca_api.png) |
| **Wilayah hasil scraping** ![](docs/grafik_4_wilayah_scraping.png) | **Hasil gabungan** ![](docs/grafik_5_hasil_gabungan.png) |
| **Bukti merge tanpa duplikasi** ![](docs/grafik_6_bukti_merge.png) | |

## Isi notebook `uts_dam_diy.ipynb`
| Soal | Isi |
|---|---|
| 1 | Unduh berkas Kaggle (Kaggle API via `.env` atau manual), inspeksi byte awal, `read_csv` dengan `sep`, `encoding`, `usecols`, `dtype`, `na_values`; identifikasi (jenis, baris × kolom, tipe, satuan, cakupan, ukuran); **estimasi storage 1 tahun** (ukuran × 12 + 30%) + asumsi; ekstraksi PDF pendukung dan validasi terhadap total resmi |
| 2 | Lisensi & ketentuan portal, deteksi PII otomatis, klasifikasi quasi-identifier, minimisasi data (`user.csv` Kaggle tidak diunduh) |
| 3 | Open-Meteo: penanganan status code (200/429/5xx/4xx), retry + backoff, jeda; normalisasi JSON → 1.825 baris harian → agregasi bulanan |
| 4 | `robots.txt` disimpan, `can_fetch` + `Crawl-delay` diperiksa (bukti di `docs/bukti_robots_wikipedia.json`); tabel diambil dengan BeautifulSoup + `pd.read_html`; luas divalidasi silang dengan PDF |
| 5 | 4 merge dengan kunci bermakna & `validate`; bukti jumlah baris tetap + kunci unik; hasil + `metadata.json`; **Data Ethics Checklist 9 butir** dengan bukti otomatis |

### Penggabungan (Soal 5)
| Merge | Kunci | `validate` | Hasil |
|---|---|---|---|
| Kunjungan PDF (kab × bulan) ⨝ cuaca API | `kab_key` + `bulan_ke` | `one_to_one` | 60 baris |
| ⨝ wilayah scraping | `kab_key` | `many_to_one` | `data/processed/kunjungan_cuaca_wilayah_bulanan_2025.csv` |
| Destinasi Kaggle Yogyakarta ⨝ destinasi PDF | `nama_key` (nama ternormalisasi, eksak + fuzzy 1-1) | `one_to_one` | 126 baris |
| ⨝ wilayah scraping | `kab_key` | `many_to_one` | `data/processed/destinasi_kaggle_kunjungan_2025.csv` |

## Etika akuisisi
- Setiap request: `timeout=30`, User-Agent berisi email kontak, jeda ≥ 2 detik (dan `Crawl-delay` robots.txt bila ada), retry dengan backoff untuk 429/5xx.
- Tidak memakai Booking.com, Agoda, Traveloka, tiket.com, Airbnb, Tripadvisor, Google Maps, atau media sosial.
- Tidak ada API key di notebook; kredensial Kaggle (opsional) di `.env` (lihat `.env.example`, `.env` di-`.gitignore`).
- Checklist lengkap: [`data_ethics_checklist.md`](data_ethics_checklist.md).

## Temuan kualitas data
- Total ekstraksi PDF per kabupaten **sama persis** dengan total resmi, kecuali Kota Yogyakarta (+3.692): subtotal "Wisata Buatan" di PDF tidak memasukkan *Plasma Nutfah*.
- Tanda `-` di PDF diperlakukan sebagai kosong (NaN), bukan 0.

## Cara menjalankan
1. Buka `uts_dam_diy.ipynb` di Google Colab (atau `pip install -r requirements.txt` secara lokal).
2. Opsional: salin `.env.example` → `.env`, isi kredensial Kaggle. Tanpa itu, upload `tourism_with_id.csv` saat diminta.
3. Upload `BUKU_STATISTIK_PARIWISATA_2025.pdf` saat diminta.
4. *Runtime → Run all*.
5. Periksa kelengkapan: `python scripts/verify_submission.py`.

## Struktur
```
├── uts_dam_diy.ipynb
├── README.md | requirements.txt | .env.example | .gitignore
├── provenance.csv | data_ethics_checklist.md
├── scripts/verify_submission.py
├── data/raw/        data asli
├── data/interim/    hasil ekstraksi & normalisasi
├── data/processed/  hasil gabungan + metadata.json
└── docs/            diagram alur, 6 grafik, bukti robots.txt, validasi PDF
```

Atribusi: dataset Kaggle *Indonesia Tourism Destination* (aprabowo); Dinas Pariwisata DIY; Weather data by Open-Meteo.com (CC BY 4.0); Wikipedia (CC BY-SA 4.0).
