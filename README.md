# 🌾 HarvestID Malang
### Platform Pemantauan Harga Pangan Kabupaten Malang

Platform web **serius dan valid** untuk memantau harga pangan Kabupaten Malang. Semua harga bersumber dari data **resmi pemerintah yang telah diverifikasi** — bukan simulasi.

---

## ✅ Sumber Data (Semua Resmi & Dapat Diverifikasi)

| # | Lembaga | Data | URL Resmi | Tanggal Data |
|---|---------|------|-----------|--------------|
| 1 | **SI-HARKEPO Kab. Malang** | Harga 16 komoditas, 21 kecamatan | https://siharkepo.malangkab.go.id/ | 30 Mar – 10 Apr 2026 |
| 2 | **PIHPS Bank Indonesia** | Harga pangan strategis nasional | https://www.bi.go.id/hargapangan | 16 Apr 2026 |
| 3 | **Bapanas** | HET (Harga Eceran Tertinggi) | https://panelharga.badanpangan.go.id/ | 2024 |

### Harga Valid yang Tersimpan (dari SI-HARKEPO, verifikasi langsung):

| Komoditas | Harga Kab. Malang |
|-----------|------------------|
| Beras Medium | Rp 13.400/kg |
| Beras Mentari | Rp 14.900/kg |
| Minyak Goreng Curah | Rp 18.000/kg |
| Minyak Goreng Bimoli | Rp 20.000/liter |
| Daging Sapi | Rp 118.000/kg |
| Daging Ayam Potong | ~Rp 38.500/kg (rata-rata 21 kec.) |
| Daging Ayam Kampung | Rp 65.000/ekor |
| Telur Ayam Broiler | Rp 29.000/kg |
| Telur Ayam Kampung | Rp 43.000/kg |
| Gula Pasir | Rp 16.000/kg |
| Garam Yodium | Rp 3.000/bungkus |
| Kacang Tanah | Rp 36.000/kg (turun dari Rp40.000) |
| Cabai Merah Besar | Rp 30.000/kg |

---

## 🚀 Cara Menjalankan

### Prasyarat
- Python 3.8 atau lebih baru
- pip (package manager Python)

### Langkah 1 — Clone / Extract Project
```bash
cd harvestid_malang
```

### Langkah 2 — Install Flask
```bash
pip install flask
```
atau:
```bash
pip install -r requirements.txt
```

### Langkah 3 — Jalankan
```bash
python app.py
```

### Langkah 4 — Buka Browser
```
http://localhost:5000
```

---

## 📁 Struktur File

```
harvestid_malang/
│
├── app.py                    # Entry point Flask (jalankan ini)
├── requirements.txt          # Dependencies
├── README.md                 # Dokumentasi ini
│
├── data/
│   └── harga_data.py         # DATA HARGA RESMI (SI-HARKEPO + PIHPS)
│                               Semua harga valid, dengan sumber & catatan
│
├── routes/
│   ├── __init__.py           # Package init
│   ├── main.py               # Route halaman (/, /kecamatan, /perbandingan)
│   └── api.py                # REST API endpoints (/api/harga, /api/kecamatan, dll)
│
├── templates/
│   └── index.html            # Halaman utama (HTML)
│
└── static/
    ├── css/
    │   └── style.css         # Semua styling (tema biru-putih profesional)
    └── js/
        └── main.js           # Logic dashboard, chart, filter
```

---

## 🔌 API Endpoints

| Endpoint | Metode | Deskripsi |
|----------|--------|-----------|
| `/api/harga` | GET | Semua komoditas Kab. Malang |
| `/api/harga/<id>` | GET | Detail 1 komoditas |
| `/api/kecamatan` | GET | Harga per kecamatan |
| `/api/nasional` | GET | Harga PIHPS BI nasional |
| `/api/het` | GET | Daftar HET Bapanas |
| `/api/ringkasan` | GET | Ringkasan dashboard |

### Contoh Respons `/api/harga/daging_sapi`:
```json
{
  "id": "daging_sapi",
  "nama": "Daging Sapi",
  "satuan": "kg",
  "harga": 118000,
  "harga_lama": 117000,
  "perubahan_persen": 0.85,
  "trend": "naik",
  "sumber": "SI-HARKEPO Kab. Malang",
  "catatan": "Range Rp115.000–Rp120.000. Singosari & Tajinan naik ke Rp120.000",
  "status_het": "n/a",
  "tanggal_data": "30 Maret – 10 April 2026"
}
```

---

## 🎨 Fitur Website

1. **Dashboard Harga** — 16 komoditas dengan filter kategori, indikator vs HET
2. **Grafik Per Kecamatan** — Bar chart harga di 21 kecamatan + garis HET
3. **Tabel Kecamatan** — Data tabular 21 kecamatan × 4 komoditas utama
4. **Perbandingan vs Nasional** — Harga Malang vs PIHPS Bank Indonesia
5. **Sumber Data Transparan** — Penjelasan metodologi dan link verifikasi

---

## 🔄 Cara Update Data Real

Untuk update ke data terbaru, edit file `data/harga_data.py`:

```python
# Pergi ke siharkepo.malangkab.go.id
# Ambil harga terbaru, update nilai ini:
HARGA_MALANG_KAB = {
    "beras_medium": {
        "harga": HARGA_TERBARU,  # Update ini
        "harga_lama": HARGA_SEBELUMNYA,  # Simpan yang lama
        ...
    }
}
```

---

*HarvestID Malang — Data Pangan yang Bisa Dipercaya*
