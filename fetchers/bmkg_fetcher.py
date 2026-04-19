"""
BMKG Live Weather Fetcher
Mengambil data prakiraan cuaca langsung dari API resmi BMKG
API: https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4={kode_wilayah}
Dokumentasi: https://data.bmkg.go.id/prakiraan-cuaca/

Kode ADM4 Malang Raya:
  - Kepanjen (Kab. Malang ibukota): 35.07.13.1010
  - Kota Malang (Klojen): 35.73.01.1001
  - Kota Batu: 35.79.01.2001
"""

import requests
import logging
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)

# ── Kode ADM4 wilayah Malang Raya ─────────────────────────────
BMKG_LOCATIONS = {
    "kab_malang_kepanjen":  {"adm4": "35.07.13.1010", "nama": "Kepanjen (Kab. Malang)"},
    "kab_malang_singosari": {"adm4": "35.07.28.2007", "nama": "Singosari (Kab. Malang)"},
    "kab_malang_turen":     {"adm4": "35.07.32.2008", "nama": "Turen (Kab. Malang)"},
    "kab_malang_dampit":    {"adm4": "35.07.10.2006", "nama": "Dampit (Kab. Malang)"},
    "kota_malang_klojen":   {"adm4": "35.73.01.1001", "nama": "Klojen (Kota Malang)"},
    "kota_malang_blimbing":  {"adm4": "35.73.02.1002", "nama": "Blimbing (Kota Malang)"},
    "kota_batu":            {"adm4": "35.79.01.2001", "nama": "Kota Batu"},
}

# Peta kode cuaca BMKG → deskripsi + ikon
WEATHER_CODE_MAP = {
    0:  ("Cerah", "☀️"),
    1:  ("Cerah Berawan", "⛅"),
    2:  ("Cerah Berawan", "⛅"),
    3:  ("Berawan", "☁️"),
    4:  ("Berawan Tebal", "☁️"),
    5:  ("Udara Kabur", "🌫️"),
    10: ("Asap", "🌫️"),
    45: ("Kabut", "🌫️"),
    60: ("Hujan Ringan", "🌦️"),
    61: ("Hujan Ringan", "🌦️"),
    63: ("Hujan Sedang", "🌧️"),
    65: ("Hujan Lebat", "🌧️"),
    80: ("Hujan Lokal", "🌦️"),
    95: ("Hujan Petir", "⛈️"),
    97: ("Hujan Petir Lebat", "⛈️"),
}

BMKG_API_BASE = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
TIMEOUT = 10


def get_weather_info(code):
    """Konversi kode cuaca BMKG ke deskripsi dan ikon."""
    return WEATHER_CODE_MAP.get(code, ("Tidak Diketahui", "❓"))


def fetch_single_location(adm4: str, location_name: str) -> dict | None:
    """Fetch data cuaca untuk 1 lokasi dari BMKG API."""
    try:
        url = f"{BMKG_API_BASE}?adm4={adm4}"
        resp = requests.get(url, timeout=TIMEOUT)
        resp.raise_for_status()
        data = resp.json()

        lokasi = data.get("lokasi", {})
        cuaca_raw = data.get("data", [{}])[0].get("cuaca", [])

        # Flatten: setiap entry adalah list per hari → flatten jadi 1 list
        all_forecasts = []
        for day_list in cuaca_raw:
            if isinstance(day_list, list):
                all_forecasts.extend(day_list)
            elif isinstance(day_list, dict):
                all_forecasts.append(day_list)

        if not all_forecasts:
            return None

        # Ambil data sekarang (entry pertama / terbaru)
        now_data = all_forecasts[0]
        weather_code = now_data.get("weather", 0)
        desc, icon = get_weather_info(weather_code)

        # Grup per hari untuk prakiraan harian
        daily_forecasts = _group_daily(all_forecasts)

        return {
            "lokasi": {
                "nama": location_name,
                "adm4": adm4,
                "desa": lokasi.get("desa", ""),
                "kecamatan": lokasi.get("kecamatan", ""),
                "kabupaten": lokasi.get("kabupaten_kota", ""),
                "provinsi": lokasi.get("provinsi", ""),
                "lat": lokasi.get("lat"),
                "lon": lokasi.get("lon"),
            },
            "kondisi_saat_ini": {
                "suhu": now_data.get("t", "—"),
                "kelembaban": now_data.get("hu", "—"),
                "kecepatan_angin": now_data.get("ws", "—"),
                "arah_angin": now_data.get("wd", "—"),
                "kondisi": now_data.get("weather_desc", desc),
                "ikon": icon,
                "jarak_pandang": now_data.get("vs_text", ""),
                "tutupan_awan": now_data.get("tcc", ""),
                "waktu_lokal": now_data.get("local_datetime", ""),
            },
            "prakiraan_harian": daily_forecasts,
            "diambil_pada": datetime.now().strftime("%d %b %Y %H:%M WIB"),
            "analysis_date": now_data.get("analysis_date", ""),
        }

    except requests.exceptions.ConnectionError:
        logger.warning(f"BMKG API tidak dapat dijangkau untuk {adm4}")
        return None
    except Exception as e:
        logger.error(f"Error fetch BMKG {adm4}: {e}")
        return None


def _group_daily(forecasts: list) -> list:
    """Kelompokkan forecast per-3jam menjadi ringkasan harian."""
    days = defaultdict(list)

    for f in forecasts:
        local_dt = f.get("local_datetime", "")
        if not local_dt:
            continue
        try:
            dt = datetime.fromisoformat(local_dt)
            day_key = dt.strftime("%Y-%m-%d")
            days[day_key].append(f)
        except Exception:
            continue

    result = []
    for day_str, entries in sorted(days.items())[:7]:  # maks 7 hari
        try:
            dt = datetime.fromisoformat(day_str)
            # Ambil suhu min/max
            temps = [e.get("t", 25) for e in entries if e.get("t")]
            hums  = [e.get("hu", 75) for e in entries if e.get("hu")]
            winds = [e.get("ws", 10) for e in entries if e.get("ws")]

            # Cari kondisi siang (sekitar jam 12-15)
            siang_entry = next(
                (e for e in entries if "12" in e.get("local_datetime","") or "13" in e.get("local_datetime","")),
                entries[len(entries)//2] if entries else {}
            )
            weather_code = siang_entry.get("weather", 1)
            desc, icon = get_weather_info(weather_code)

            # Hitung probabilitas hujan (kode >= 60)
            hujan_count = sum(1 for e in entries if e.get("weather", 0) >= 60)
            hujan_prob = round((hujan_count / len(entries)) * 100) if entries else 0

            HARI_ID = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
            BULAN_ID = ["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"]

            result.append({
                "tanggal": f"{dt.day} {BULAN_ID[dt.month-1]}",
                "hari": HARI_ID[dt.weekday()],
                "kondisi": siang_entry.get("weather_desc", desc),
                "ikon": icon,
                "suhu_max": max(temps) if temps else 30,
                "suhu_min": min(temps) if temps else 22,
                "kelembaban": round(sum(hums)/len(hums)) if hums else 75,
                "kecepatan_angin": round(sum(winds)/len(winds), 1) if winds else 10,
                "hujan_prob": hujan_prob,
            })
        except Exception as e:
            logger.debug(f"Skip day {day_str}: {e}")
            continue

    return result


def fetch_all_malang() -> dict:
    """
    Fetch cuaca semua lokasi di Malang Raya.
    Returns dict lengkap untuk dipakai oleh API endpoint /api/cuaca
    """
    results = {}
    for loc_id, loc_info in BMKG_LOCATIONS.items():
        data = fetch_single_location(loc_info["adm4"], loc_info["nama"])
        if data:
            results[loc_id] = data
        else:
            logger.warning(f"Gagal fetch {loc_id}, skip.")

    if not results:
        logger.error("Semua fetch BMKG gagal!")
        return {}

    # Gunakan Kepanjen sebagai data utama, fallback ke lokasi lain
    main_key = next(
        (k for k in ["kab_malang_kepanjen","kota_malang_klojen"] if k in results),
        next(iter(results))
    )
    main = results[main_key]

    # Susun prakiraan per wilayah
    per_wilayah = {}
    for loc_id, data in results.items():
        now = data.get("kondisi_saat_ini", {})
        prakiraan = data.get("prakiraan_harian", [])
        suhu_range = ""
        if prakiraan:
            p = prakiraan[0]
            suhu_range = f"{p['suhu_min']}–{p['suhu_max']}°C"
        per_wilayah[data["lokasi"]["nama"]] = {
            "kondisi": now.get("kondisi", "—"),
            "suhu": suhu_range or f"{now.get('suhu','—')}°C",
            "ikon": now.get("ikon", "🌤️"),
        }

    now = main.get("kondisi_saat_ini", {})
    daily = main.get("prakiraan_harian", [])

    # Tambahkan suhu_max/min dari prakiraan hari ini untuk kondisi_saat_ini
    if daily:
        now["suhu_max"] = daily[0].get("suhu_max", now.get("suhu", 30))
        now["suhu_min"] = daily[0].get("suhu_min", 20)
        now["curah_hujan_harian"] = "—"

    return {
        "stasiun": "Stasiun Meteorologi Abdulrachman Saleh Malang",
        "sumber": "BMKG — Badan Meteorologi Klimatologi dan Geofisika",
        "url": "https://www.bmkg.go.id/",
        "tanggal_data": datetime.now().strftime("%d %B %Y"),
        "kondisi_saat_ini": now,
        "prakiraan_harian": daily,
        "prakiraan_per_wilayah": per_wilayah,
        "peringatan": _cek_peringatan(daily),
        "dampak_pangan": _analisis_dampak_pangan(daily),
        "diambil_pada": datetime.now().strftime("%d %b %Y %H:%M WIB"),
        "_raw_locations": {k: v["lokasi"] for k, v in results.items()},
    }


def _cek_peringatan(daily: list) -> str:
    """Generate peringatan otomatis berdasarkan prakiraan."""
    if not daily:
        return ""
    for d in daily[:3]:
        if d.get("hujan_prob", 0) >= 80:
            return (f"Waspadai potensi hujan lebat pada {d['hari']} {d['tanggal']}. "
                    f"Kondisi ini dapat menghambat distribusi dan panen pangan.")
    return ""


def _analisis_dampak_pangan(daily: list) -> str:
    """Generate analisis dampak cuaca terhadap harga pangan."""
    if not daily:
        return "Data cuaca tidak tersedia."

    avg_hujan = sum(d.get("hujan_prob",0) for d in daily[:5]) / min(len(daily),5)
    avg_suhu  = sum(d.get("suhu_max",30)  for d in daily[:5]) / min(len(daily),5)

    if avg_hujan >= 70:
        return ("Curah hujan tinggi minggu ini berpotensi menghambat panen hortikultura "
                "(cabai, sayuran) dan distribusi dari sentra ke pasar. Waspadai kenaikan "
                "harga cabai, tomat, dan ayam potong jangka pendek.")
    elif avg_suhu >= 33:
        return ("Cuaca panas ekstrem dapat meningkatkan stres pada unggas dan sapi. "
                "Produktivitas telur dan daging ayam berpotensi menurun, "
                "waspadai kenaikan harga telur dan ayam dalam 1–2 minggu ke depan.")
    elif avg_hujan <= 20:
        return ("Cuaca cerah mendukung panen dan distribusi yang lancar. "
                "Kondisi ini diperkirakan menjaga stabilitas harga pangan minggu ini.")
    else:
        return ("Cuaca relatif normal. Tidak ada gangguan cuaca signifikan yang "
                "diperkirakan berdampak pada harga pangan minggu ini.")
