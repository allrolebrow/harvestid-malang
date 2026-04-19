"""
Prediksi Harga Pangan — HarvestID Malang Raya
Menggunakan analisis tren historis + faktor musiman (cuaca BMKG, hari besar)
untuk menghasilkan prediksi harga 4 minggu ke depan.

METODE:
- Linear regression sederhana dari data historis 6 minggu
- Koreksi musiman: Lebaran, panen raya, curah hujan BMKG
- Output: prediksi harga + arah trend + confidence level
"""

import math
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# ── Faktor musiman per komoditas ──────────────────────────────
# Format: { "bulan": multiplier_naik }
# > 1.0 = cenderung naik, < 1.0 = cenderung turun
SEASONAL_FACTORS = {
    "daging_ayam_potong": {
        4: 1.04,   # April (Lebaran/Ramadan)
        5: 1.06,   # Mei (paska Lebaran masih tinggi)
        12: 1.03,  # Desember (Natal/Tahun Baru)
        1: 0.97,   # Januari (turun paska liburan)
    },
    "telur_ayam_broiler": {
        4: 1.05,
        5: 1.03,
        12: 1.02,
        6: 0.97,
        7: 0.96,
    },
    "beras_medium": {
        3: 0.98,   # Maret-April: panen raya
        4: 0.97,
        9: 1.02,   # Sept-Okt: musim tanam, stok turun
        10: 1.03,
    },
    "cabe_merah_besar": {
        3: 0.90,   # Maret-April: panen raya cabai
        4: 0.85,
        7: 1.08,   # Juli-Agustus: kemarau, produksi turun
        8: 1.10,
    },
    "kacang_tanah": {
        4: 0.93,   # Panen raya April-Mei
        5: 0.90,
        10: 1.05,  # Pasca panen habis
    },
    "daging_sapi": {
        4: 1.06,   # Lebaran
        12: 1.04,  # Tahun Baru
        1: 0.98,
    },
    "minyak_goreng_curah": {
        # Relatif stabil
    },
    "gula_pasir": {
        6: 0.97,   # Musim giling dimulai
        7: 0.96,
        11: 1.02,  # Akhir musim giling
    },
}


def linear_trend(data: list) -> float:
    """
    Hitung slope tren linear dari data historis.
    Returns slope (harga per unit waktu).
    """
    n = len(data)
    if n < 2:
        return 0.0

    # Simple linear regression: y = a + b*x
    x_sum = sum(range(n))
    y_sum = sum(data)
    xy_sum = sum(i * data[i] for i in range(n))
    x2_sum = sum(i * i for i in range(n))

    denom = n * x2_sum - x_sum ** 2
    if denom == 0:
        return 0.0

    slope = (n * xy_sum - x_sum * y_sum) / denom
    return slope


def get_seasonal_multiplier(komoditas_id: str, bulan: int) -> float:
    """Ambil faktor musiman untuk komoditas dan bulan tertentu."""
    factors = SEASONAL_FACTORS.get(komoditas_id, {})
    return factors.get(bulan, 1.0)


def get_weather_adjustment(kondisi_cuaca: str, komoditas_id: str) -> float:
    """
    Hitung penyesuaian harga berdasarkan kondisi cuaca.
    Komoditas sensitif cuaca: cabai, sayuran, ayam.
    """
    if not kondisi_cuaca:
        return 1.0

    cond_lower = kondisi_cuaca.lower()
    is_hujan_lebat = any(x in cond_lower for x in ["lebat", "badai", "petir", "ekstrem"])
    is_hujan = "hujan" in cond_lower
    is_cerah = "cerah" in cond_lower and "hujan" not in cond_lower

    komoditas_sensitif = {
        "cabe_merah_besar": 1.08 if is_hujan_lebat else (1.03 if is_hujan else (0.97 if is_cerah else 1.0)),
        "daging_ayam_potong": 1.03 if is_hujan_lebat else (1.01 if is_hujan else 1.0),
        "telur_ayam_broiler": 1.02 if is_hujan_lebat else 1.0,
        "beras_medium": 1.01 if is_hujan_lebat else (0.99 if is_cerah else 1.0),
    }
    return komoditas_sensitif.get(komoditas_id, 1.0)


def predict_prices(
    komoditas_id: str,
    histori: list,
    weeks_ahead: int = 4,
    kondisi_cuaca: str = "",
    hujan_prob: float = 0,
) -> dict:
    """
    Prediksi harga N minggu ke depan.

    Args:
        komoditas_id: ID komoditas
        histori: list harga historis (urut terlama → terbaru)
        weeks_ahead: berapa minggu ke depan diprediksi
        kondisi_cuaca: kondisi cuaca saat ini dari BMKG
        hujan_prob: probabilitas hujan (0-100)

    Returns:
        {
          "prediksi": [harga_mgg1, harga_mgg2, ...],
          "label": ["17 Apr*", ...],
          "trend": "naik" | "turun" | "stabil",
          "confidence": "tinggi" | "sedang" | "rendah",
          "faktor": "penjelasan...",
        }
    """
    if not histori:
        return {"prediksi": [], "trend": "stabil", "confidence": "rendah", "faktor": ""}

    current_price = histori[-1]
    slope = linear_trend(histori)
    now = datetime.now()

    predictions = []
    labels = []
    BULAN_ID = ["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"]

    for i in range(1, weeks_ahead + 1):
        future_dt = now + timedelta(weeks=i)
        bulan = future_dt.month

        # Base: harga terakhir + tren * waktu
        base_pred = current_price + slope * i

        # Koreksi musiman
        seasonal = get_seasonal_multiplier(komoditas_id, bulan)

        # Koreksi cuaca (hanya untuk minggu pertama/kedua)
        weather_adj = get_weather_adjustment(kondisi_cuaca, komoditas_id) if i <= 2 else 1.0

        # Hujan berlebihan (>75%) naik tipis untuk komoditas tertentu
        if hujan_prob > 75 and komoditas_id in ["cabe_merah_besar","daging_ayam_potong"]:
            weather_adj *= 1.02

        predicted = round(base_pred * seasonal * weather_adj / 100) * 100

        # Batasi fluktuasi tidak masuk akal (max ±15% dari harga saat ini)
        max_val = current_price * 1.15
        min_val = current_price * 0.85
        predicted = max(min_val, min(max_val, predicted))
        predicted = round(predicted)

        predictions.append(predicted)
        tgl_label = f"{future_dt.day} {BULAN_ID[future_dt.month-1]}*"
        labels.append(tgl_label)

    # Tentukan trend dari prediksi vs harga sekarang
    if predictions:
        pct_change = (predictions[0] - current_price) / current_price * 100
        if pct_change > 0.5:
            trend = "naik"
        elif pct_change < -0.5:
            trend = "turun"
        else:
            trend = "stabil"
    else:
        trend = "stabil"

    # Confidence berdasarkan konsistensi histori
    if len(histori) >= 5:
        variances = [abs(histori[i] - histori[i-1]) / histori[i-1] * 100
                     for i in range(1, len(histori))]
        avg_variance = sum(variances) / len(variances)
        confidence = "tinggi" if avg_variance < 3 else ("sedang" if avg_variance < 8 else "rendah")
    else:
        confidence = "rendah"

    faktor = _build_faktor_text(komoditas_id, trend, now.month, kondisi_cuaca, hujan_prob)

    return {
        "prediksi": predictions,
        "label_prediksi": labels,
        "trend": trend,
        "confidence": confidence,
        "faktor": faktor,
        "slope_mingguan": round(slope, 0),
    }


def _build_faktor_text(kid: str, trend: str, bulan: int, cuaca: str, hujan_prob: float) -> str:
    """Bangun teks penjelasan faktor prediksi."""
    BULAN_NAMA = ["","Januari","Februari","Maret","April","Mei","Juni",
                  "Juli","Agustus","September","Oktober","November","Desember"]

    seasonal_factors = SEASONAL_FACTORS.get(kid, {})
    seasonal_mult = seasonal_factors.get(bulan, 1.0)

    parts = []

    # Faktor musiman
    if seasonal_mult > 1.01:
        parts.append(f"Permintaan biasanya meningkat di bulan {BULAN_NAMA[bulan]}")
    elif seasonal_mult < 0.99:
        parts.append(f"Panen/pasokan meningkat di bulan {BULAN_NAMA[bulan]}")

    # Faktor cuaca
    if "lebat" in cuaca.lower() or hujan_prob > 70:
        if kid in ["cabe_merah_besar","daging_ayam_potong","telur_ayam_broiler"]:
            parts.append("Curah hujan tinggi berpotensi menghambat produksi & distribusi")

    # Faktor spesifik komoditas
    specific = {
        "beras_medium": "Dipengaruhi siklus tanam-panen padi nasional",
        "daging_sapi": "Pasokan sapi lokal terbatas, bergantung kebijakan impor",
        "minyak_goreng_curah": "Harga terkait harga CPO internasional dan kebijakan DMO",
        "gula_pasir": "Dipengaruhi musim giling tebu (biasanya Mei–Oktober)",
        "kacang_tanah": "Sentra produksi di Tuban, Lamongan, Ngawi — tergantung panen lokal",
    }
    if kid in specific:
        parts.append(specific[kid])

    if not parts:
        parts.append("Tidak ada faktor signifikan yang diperkirakan mengubah harga")

    return ". ".join(parts) + "."


def batch_predict(harga_dict: dict, histori_dict: dict, cuaca_data: dict = None) -> dict:
    """
    Prediksi batch untuk semua komoditas.
    """
    kondisi_cuaca = ""
    hujan_prob = 0

    if cuaca_data:
        now_cond = cuaca_data.get("kondisi_saat_ini", {})
        kondisi_cuaca = now_cond.get("kondisi", "")
        prakiraan = cuaca_data.get("prakiraan_harian", [])
        if prakiraan:
            hujan_prob = prakiraan[0].get("hujan_prob", 0)

    results = {}
    for kid, kdata in harga_dict.items():
        hist = histori_dict.get(kid, {})
        hist_list = hist.get("histori", [kdata.get("harga", 0)])

        pred = predict_prices(
            komoditas_id=kid,
            histori=hist_list,
            weeks_ahead=4,
            kondisi_cuaca=kondisi_cuaca,
            hujan_prob=hujan_prob,
        )
        results[kid] = pred

    return results
