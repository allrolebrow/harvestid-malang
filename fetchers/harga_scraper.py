"""
Scraper Harga Pangan — HarvestID Malang Raya
Sumber: SI-HARKEPO Kab. Malang (siharkepo.malangkab.go.id)

Format harga di SI-HARKEPO: "Rp 14.900,00 / Kg"
  - Titik (.) = pemisah ribuan → dihapus
  - Koma (,) = pemisah desimal → hapus koma + desimalnya
  - Ambil angka sebelum " / "
"""

import requests
import logging
import sqlite3
import re
import os
from datetime import datetime, date
from collections import defaultdict
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'harvestid.db')
TIMEOUT = 15

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8",
}

# ── Map nama SI-HARKEPO → key internal ────────────────────────
KOMODITAS_MAP = {
    "beras medium":                  "beras_medium",
    "beras mentari":                 "beras_mentari",
    "beras ir 64":                   "beras_medium",
    "daging sapi":                   "daging_sapi",
    "daging ayam potong":            "daging_ayam_potong",
    "daging ayam kampung":           "daging_ayam_kampung",
    "telur ayam broiler":            "telur_ayam_broiler",
    "telur ayam kampung":            "telur_ayam_kampung",
    "minyak goreng curah":           "minyak_goreng_curah",
    "minyak goreng bimoli":          "minyak_goreng_bimoli",
    "minyak kita":                   "minyak_goreng_bimoli",
    "gula pasir":                    "gula_pasir",
    "garam yodium":                  "garam_yodium",
    "garam yodium batah":            "garam_yodium",
    "garam yodium halus":            "garam_yodium",
    "kacang tanah":                  "kacang_tanah",
    "kacang hijau":                  "kacang_hijau",
    "cabe merah besar":              "cabe_merah_besar",
    "cabai merah besar":             "cabe_merah_besar",
    "cabe rawit":                    "cabe_rawit",
    "bawang merah":                  "bawang_merah",
    "bawang putih":                  "bawang_putih",
    "susu bendera 397":              "susu_bendera",
    "susu bubuk dancow":             "susu_dancow",
    "susu bubuk indomilk":           "susu_indomilk",
    "tepung terigu":                 "tepung_terigu",
    "mie instan":                    "mie_instan",
    "jagung pipilan":                "jagung_pipilan",
    "kedelai":                       "kedelai",
    "kentang":                       "kentang",
    "tomat":                         "tomat",
    "wortel":                        "wortel",
    "kubis":                         "kubis",
    "ikan bandeng":                  "ikan_bandeng",
    "ikan tongkol":                  "ikan_tongkol",
    "ikan tuna":                     "ikan_tuna",
    "ikan asin":                     "ikan_asin",
    "ketela pohon":                  "ketela_pohon",
}


def clean_harga(text: str) -> int:
    """
    Konversi string harga SI-HARKEPO ke integer.
    
    Format input: "Rp 14.900,00 / Kg" atau "Rp 118.000,00 / Kg"
    Format output: 14900 atau 118000
    
    Langkah:
    1. Ambil bagian sebelum " / " (hapus satuan)
    2. Hapus "Rp" dan spasi
    3. Hapus bagian desimal ",xx"
    4. Hapus titik pemisah ribuan
    5. Konversi ke int
    """
    if not text:
        return 0
    try:
        # Ambil sebelum " / "
        if '/' in text:
            text = text.split('/')[0]
        # Hapus "Rp" dan spasi
        text = text.replace('Rp', '').strip()
        # Hapus bagian desimal ",xx" atau ",xxx"
        text = re.sub(r',\d+', '', text)
        # Hapus titik pemisah ribuan
        text = text.replace('.', '').strip()
        val = int(text)
        return val if val > 0 else 0
    except Exception:
        return 0


def map_komoditas(nama: str) -> str | None:
    """Map nama komoditas SI-HARKEPO ke key internal."""
    nama_lower = nama.lower().strip()
    # Exact match dulu
    if nama_lower in KOMODITAS_MAP:
        return KOMODITAS_MAP[nama_lower]
    # Partial match
    for key, val in KOMODITAS_MAP.items():
        if key in nama_lower:
            return val
    return None


# ── Database ──────────────────────────────────────────────────

def init_db():
    """Inisialisasi database SQLite."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS harga_harian (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT NOT NULL,
            komoditas_id TEXT NOT NULL,
            wilayah TEXT NOT NULL DEFAULT 'kab_malang',
            harga INTEGER NOT NULL,
            harga_lama INTEGER,
            sumber TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(tanggal, komoditas_id, wilayah)
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS update_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sumber TEXT,
            status TEXT,
            pesan TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()
    logger.info("Database initialized")


def save_harga(tanggal, komoditas_id, wilayah, harga, harga_lama, sumber):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            INSERT OR REPLACE INTO harga_harian
            (tanggal, komoditas_id, wilayah, harga, harga_lama, sumber)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (tanggal, komoditas_id, wilayah, harga, harga_lama, sumber))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"save_harga error: {e}")


def get_histori_harga(komoditas_id: str, wilayah: str = "kab_malang", minggu: int = 10) -> list:
    """Ambil histori harga dari DB per minggu."""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            SELECT tanggal, harga FROM harga_harian
            WHERE komoditas_id = ? AND wilayah = ?
            ORDER BY tanggal ASC
        ''', (komoditas_id, wilayah))
        rows = c.fetchall()
        conn.close()
        if not rows:
            return []
        # Kelompokkan per minggu (ambil satu titik per minggu)
        weekly = {}
        for tgl, harga in rows:
            try:
                dt = datetime.fromisoformat(tgl)
                wk = dt.strftime("%G-W%V")  # ISO week
                weekly[wk] = harga  # ambil yang terbaru per minggu
            except Exception:
                continue
        result = list(weekly.values())[-minggu:]
        return result
    except Exception as e:
        logger.error(f"get_histori_harga: {e}")
        return []


def log_update(sumber, status, pesan=""):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO update_log (sumber, status, pesan) VALUES (?, ?, ?)",
            (sumber, status, pesan)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"log_update error: {e}")


def get_last_update_status():
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            SELECT sumber, status, pesan, created_at
            FROM update_log ORDER BY created_at DESC LIMIT 10
        ''')
        rows = c.fetchall()
        conn.close()
        return [{"sumber":r[0],"status":r[1],"pesan":r[2],"waktu":r[3]} for r in rows]
    except Exception as e:
        return [{"sumber":"DB","status":"error","pesan":str(e)}]


# ── Scraper SI-HARKEPO ────────────────────────────────────────

def scrape_siharkepo() -> dict:
    """
    Scrape data harga dari SI-HARKEPO Kabupaten Malang.
    
    Struktur tabel:
    Col 0: Nama Barang
    Col 1: Harga Lama (Rp xx.xxx,00 / Kg)
    Col 2: Harga Baru (Rp xx.xxx,00 / Kg)
    Col 3: Selisih
    Col 4: Kecamatan
    
    Ambil rata-rata harga baru per komoditas dari semua kecamatan.
    """
    url = "https://siharkepo.malangkab.go.id/Home/tableHarga"
    logger.info(f"Scraping SI-HARKEPO: {url}")

    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, 'html.parser')

        table = soup.find('table')
        if not table:
            logger.warning("SI-HARKEPO: Tabel tidak ditemukan")
            log_update("SI-HARKEPO", "gagal", "Tabel tidak ditemukan")
            return {}

        rows = table.find_all('tr')

        # Kumpulkan harga per komoditas dari semua kecamatan
        harga_baru_per_komoditas  = defaultdict(list)
        harga_lama_per_komoditas  = defaultdict(list)

        for row in rows[1:]:  # skip header
            cells = row.find_all('td')
            if len(cells) < 3:
                continue

            nama_raw  = cells[0].get_text(strip=True)
            h_lama    = clean_harga(cells[1].get_text(strip=True))
            h_baru    = clean_harga(cells[2].get_text(strip=True))

            kid = map_komoditas(nama_raw)
            if not kid:
                continue
            if h_baru > 0:
                harga_baru_per_komoditas[kid].append(h_baru)
            if h_lama > 0:
                harga_lama_per_komoditas[kid].append(h_lama)

        # Hitung rata-rata per komoditas
        hasil = {}
        today = date.today().isoformat()

        for kid, harga_list in harga_baru_per_komoditas.items():
            avg_baru = round(sum(harga_list) / len(harga_list))
            lama_list = harga_lama_per_komoditas.get(kid, harga_list)
            avg_lama = round(sum(lama_list) / len(lama_list))

            hasil[kid] = {
                "harga": avg_baru,
                "harga_lama": avg_lama,
                "jumlah_kecamatan": len(harga_list),
            }
            # Simpan ke DB
            save_harga(today, kid, "kab_malang", avg_baru, avg_lama, "SI-HARKEPO")

        logger.info(f"SI-HARKEPO: {len(hasil)} komoditas berhasil di-scrape")
        log_update("SI-HARKEPO", "sukses", f"{len(hasil)} komoditas, {today}")
        return hasil

    except requests.exceptions.ConnectionError:
        logger.warning("SI-HARKEPO tidak bisa dijangkau")
        log_update("SI-HARKEPO", "gagal_koneksi", "Connection error")
        return {}
    except Exception as e:
        logger.error(f"SI-HARKEPO error: {e}")
        log_update("SI-HARKEPO", "error", str(e))
        return {}


def update_harga_from_sources() -> dict:
    """
    Jalankan scraper, simpan ke DB, kembalikan data terbaru.
    Fallback ke data statis jika scraper gagal.
    """
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from data.harga_data import HARGA_MALANG_KAB

    init_db()
    scraped = scrape_siharkepo()

    hasil = {}
    for kid, fallback in HARGA_MALANG_KAB.items():
        if kid in scraped:
            harga_baru = scraped[kid]["harga"]
            harga_lama = scraped[kid]["harga_lama"]
            di_update   = True
        else:
            harga_baru = fallback["harga"]
            harga_lama = fallback["harga_lama"]
            di_update   = False

        hasil[kid] = {
            **fallback,
            "harga":       harga_baru,
            "harga_lama":  harga_lama,
            "di_update":   di_update,
            "tanggal_update": date.today().isoformat(),
        }

    logger.info(
        f"Update selesai: {sum(1 for v in hasil.values() if v['di_update'])}"
        f"/{len(hasil)} dari SI-HARKEPO"
    )
    return hasil
