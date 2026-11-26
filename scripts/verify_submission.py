"""Pemeriksa kelengkapan pengumpulan UTS DAM.
Jalankan dari root repo:  python scripts/verify_submission.py
"""
import csv, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "uts_dam_diy.ipynb"
DILARANG = ["booking.com", "agoda", "traveloka", "tiket.com", "airbnb", "tripadvisor",
            "google.com/maps", "maps.google", "facebook.com", "instagram.com", "twitter.com", "tiktok.com"]
hasil = []

def cek(nama, ok, detail=""):
    hasil.append(ok)
    print(f"[{'OK ' if ok else 'GAGAL'}] {nama}" + (f" — {detail}" if detail else ""))

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

# 1. Berkas wajib
wajib = ["uts_dam_diy.ipynb", "README.md", "provenance.csv", "data_ethics_checklist.md",
         "data/raw/tourism_with_id.csv", "data/processed/metadata.json",
         "data/processed/kunjungan_cuaca_wilayah_bulanan_2025.csv",
         "data/processed/destinasi_kaggle_kunjungan_2025.csv"]
for w in wajib:
    cek(f"ada {w}", (ROOT / w).exists())

# 2. Notebook: semua sel kode sudah dijalankan & tanpa error
if NB.exists():
    nb = json.loads(NB.read_text(encoding="utf-8"))
    kode = [c for c in nb["cells"] if c["cell_type"] == "code"]
    belum = [i for i, c in enumerate(kode) if c.get("execution_count") is None]
    error = [i for i, c in enumerate(kode) if any(o.get("output_type") == "error" for o in c.get("outputs", []))]
    cek("semua sel kode sudah dijalankan", not belum, f"{len(belum)} sel belum dijalankan" if belum else f"{len(kode)} sel")
    cek("tidak ada sel error", not error, f"sel error: {error}" if error else "")
    src = "\n".join("".join(c["source"]) for c in kode)
    cek("tidak ada API key/token tertulis",
        not re.search(r"(api[_-]?key|token|secret|KAGGLE_KEY)\s*=\s*['\"][A-Za-z0-9]{12,}", src, re.I))
    cek("User-Agent berisi email", bool(re.search(r"User-Agent.*@|EMAIL\s*=\s*\"[^\"]+@", src)))
    urls = re.findall(r"https?://[^\s'\"\)]+", src)
    cek("tidak memakai domain terlarang", not any(d in u.lower() for u in urls for d in DILARANG),
        f"{len(set(urls))} URL diperiksa")

# 3. Kredensial tidak ikut ter-commit
cek(".env tidak disertakan", not (ROOT / ".env").exists() or ".env" in (ROOT / ".gitignore").read_text())

# 4. Provenance: kolom lengkap & MD5 cocok dengan file di data/raw
prov = ROOT / "provenance.csv"
if prov.exists():
    rows = list(csv.DictReader(prov.open(encoding="utf-8")))
    kolom = {"url", "tanggal_akses", "lisensi", "md5", "file_raw"}
    cek("provenance berkolom url/tanggal_akses/lisensi/md5", kolom <= set(rows[0]) if rows else False)
    for r in rows:
        p = ROOT / r["file_raw"]
        cek(f"MD5 cocok: {r['file_raw']}", p.exists() and md5(p) == r["md5"])
    cek("lisensi Kaggle sudah diisi", not any("ISI_DARI_TAB" in r["lisensi"] for r in rows))

# 5. Dataset >= 100 baris & hasil merge tanpa duplikasi kunci
k = ROOT / "data/raw/tourism_with_id.csv"
if k.exists():
    n = sum(1 for _ in csv.reader(k.open(encoding="utf-8-sig"))) - 1
    cek("dataset Kaggle >= 100 baris", n >= 100, f"{n} baris")
for f, kunci in [("data/processed/kunjungan_cuaca_wilayah_bulanan_2025.csv", ("kab_key", "bulan_ke")),
                 ("data/processed/destinasi_kaggle_kunjungan_2025.csv", ("Place_Id",))]:
    p = ROOT / f
    if p.exists():
        rows = list(csv.DictReader(p.open(encoding="utf-8")))
        keys = [tuple(r[c] for c in kunci) for r in rows]
        cek(f"kunci unik di {Path(f).name}", len(keys) == len(set(keys)), f"{len(rows)} baris")

print(f"\n{sum(hasil)}/{len(hasil)} pemeriksaan lolos")
sys.exit(0 if all(hasil) else 1)
