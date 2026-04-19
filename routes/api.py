"""
API Routes v3 — HarvestID Malang Raya
Data dari: live BMKG + scraper + prediksi otomatis
Fallback ke data statis jika sumber offline.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from flask import Blueprint, jsonify
from datetime import datetime

api_bp = Blueprint('api', __name__)

def _get_live_harga():
    """Ambil harga dari cache live, fallback ke data statis."""
    try:
        from fetchers.scheduler import get_cache
        cache = get_cache()
        if cache.get("harga"):
            return cache["harga"]
    except Exception:
        pass
    from data.harga_data import HARGA_MALANG_KAB
    return HARGA_MALANG_KAB

def _get_live_cuaca():
    """Ambil cuaca dari cache live, fallback ke data statis."""
    try:
        from fetchers.scheduler import get_cache
        cache = get_cache()
        if cache.get("cuaca"):
            return cache["cuaca"]
    except Exception:
        pass
    from data.harga_data import CUACA_BMKG
    return CUACA_BMKG

def _get_live_prediksi():
    """Ambil prediksi dari cache, fallback ke hitung ulang."""
    try:
        from fetchers.scheduler import get_cache
        cache = get_cache()
        if cache.get("prediksi"):
            return cache["prediksi"]
    except Exception:
        pass
    return {}

def pct_change(baru, lama):
    if lama == 0: return 0.0
    return round((baru - lama) / lama * 100, 2)

def status_vs_het(kid, harga):
    from data.harga_data import HET_BAPANAS
    het = HET_BAPANAS.get(kid)
    if het is None: return "n/a", None
    pct = round((harga - het) / het * 100, 1)
    if harga > het * 1.05: return "di_atas_het", pct
    if harga > het: return "mendekati_het", pct
    return "normal", pct

@api_bp.route('/harga')
def api_harga_semua():
    from data.harga_data import HARGA_MALANG_KAB, HISTORI_HARGA
    harga_live = _get_live_harga()
    prediksi_all = _get_live_prediksi()

    result = []
    for kid, fallback in HARGA_MALANG_KAB.items():
        live = harga_live.get(kid, fallback)
        harga_val = live.get("harga", fallback["harga"]) if isinstance(live, dict) else fallback["harga"]
        harga_lama = fallback["harga_lama"]
        perubahan = pct_change(harga_val, harga_lama)
        st, pct_het = status_vs_het(kid, harga_val)

        pred = prediksi_all.get(kid, {})
        pred_trend = pred.get("trend", "stabil")
        pred_list = pred.get("prediksi", [])

        result.append({
            "id": kid,
            "nama": fallback['nama'],
            "satuan": fallback['satuan'],
            "harga": harga_val,
            "harga_lama": harga_lama,
            "perubahan_persen": perubahan,
            "trend": "naik" if perubahan > 0 else ("turun" if perubahan < 0 else "stabil"),
            "prediksi_trend": pred_trend,
            "prediksi_harga_minggu_depan": pred_list[0] if pred_list else None,
            "sumber": fallback['sumber'],
            "catatan": fallback['catatan'],
            "status_het": st,
            "selisih_het_persen": pct_het,
            "di_update_live": isinstance(live, dict) and live.get("di_update", False),
        })
    return jsonify({
        "data": result,
        "meta": {
            "wilayah": "Kabupaten Malang",
            "tanggal_data": datetime.now().strftime("%d %b %Y"),
            "sumber_utama": "SI-HARKEPO Kab. Malang (live) + data statis",
            "jumlah_komoditas": len(result),
            "diambil_pada": datetime.now().strftime("%d %b %Y %H:%M WIB"),
        }
    })

@api_bp.route('/histori/<kid>')
def api_histori(kid):
    from data.harga_data import HARGA_MALANG_KAB, HISTORI_HARGA, LABEL_HISTORI, LABEL_PREDIKSI, FAKTOR_PREDIKSI
    prediksi_all = _get_live_prediksi()
    kdata = HARGA_MALANG_KAB.get(kid, {})
    hist = HISTORI_HARGA.get(kid, {})

    # Coba ambil histori dari DB
    try:
        from fetchers.harga_scraper import get_histori_harga
        db_hist = get_histori_harga(kid, "kab_malang", 7)
        if len(db_hist) >= 3:
            hist_list = db_hist
        else:
            hist_list = hist.get('histori', [])
    except Exception:
        hist_list = hist.get('histori', [])

    pred = prediksi_all.get(kid, {})
    pred_list = pred.get("prediksi", hist.get('prediksi', []))
    pred_labels = pred.get("label_prediksi", LABEL_PREDIKSI)
    pred_trend = pred.get("trend", "stabil")
    faktor = pred.get("faktor", FAKTOR_PREDIKSI.get(kid, ""))

    return jsonify({
        "id": kid,
        "nama": kdata.get('nama', kid),
        "histori": hist_list,
        "label_histori": LABEL_HISTORI[-len(hist_list):] if hist_list else LABEL_HISTORI,
        "prediksi": pred_list,
        "label_prediksi": pred_labels,
        "prediksi_trend": pred_trend,
        "faktor": faktor,
        "harga_saat_ini": kdata.get('harga'),
        "confidence": pred.get("confidence", "sedang"),
    })

@api_bp.route('/cuaca')
def api_cuaca():
    cuaca = _get_live_cuaca()
    try:
        from fetchers.scheduler import get_cache
        last = get_cache().get("last_update_cuaca", "")
        cuaca["last_fetch"] = last
        cuaca["is_live"] = True
    except Exception:
        cuaca["is_live"] = False
    return jsonify(cuaca)

@api_bp.route('/wilayah')
def api_wilayah():
    from data.harga_data import (HARGA_MALANG_KAB, HARGA_KOTA_MALANG, HARGA_KOTA_BATU,
        HARGA_PER_KECAMATAN_KAB, HARGA_PER_KECAMATAN_KOTA, HARGA_PER_KECAMATAN_BATU)
    harga_live = _get_live_harga()

    def build(nama, data_dict, kec_dict, sumber):
        total = len(data_dict)
        naik  = sum(1 for v in data_dict.values() if v['harga'] > v['harga_lama'])
        turun = sum(1 for v in data_dict.values() if v['harga'] < v['harga_lama'])
        base = HARGA_MALANG_KAB
        harga_list = []
        for kid, kdata in data_dict.items():
            bk = base.get(kid, {})
            harga_val = kdata['harga']
            # jika kab_malang, pakai live data
            if nama == "Kabupaten Malang" and kid in harga_live:
                live = harga_live[kid]
                if isinstance(live, dict):
                    harga_val = live.get("harga", kdata['harga'])
            harga_list.append({
                "id": kid,
                "nama": bk.get('nama', kid),
                "satuan": bk.get('satuan', ''),
                "harga": harga_val,
                "harga_lama": kdata['harga_lama'],
                "perubahan_persen": pct_change(harga_val, kdata['harga_lama']),
            })
        return {"nama": nama, "sumber": sumber, "total_komoditas": total,
            "naik": naik, "turun": turun, "stabil": total-naik-turun,
            "jumlah_kecamatan": len(kec_dict), "harga": harga_list}

    return jsonify({
        "kab_malang": build("Kabupaten Malang", HARGA_MALANG_KAB,
            HARGA_PER_KECAMATAN_KAB, "SI-HARKEPO (siharkepo.malangkab.go.id)"),
        "kota_malang": build("Kota Malang", HARGA_KOTA_MALANG,
            HARGA_PER_KECAMATAN_KOTA, "Dinas Kota Malang (sembako.malangkota.go.id)"),
        "kota_batu": build("Kota Batu", HARGA_KOTA_BATU,
            HARGA_PER_KECAMATAN_BATU, "Dinas Kota Batu"),
        "meta": {"tanggal": datetime.now().strftime("%d %b %Y")}
    })

@api_bp.route('/kecamatan')
def api_kecamatan():
    from data.harga_data import (HARGA_PER_KECAMATAN_KAB, HARGA_PER_KECAMATAN_KOTA,
        HARGA_PER_KECAMATAN_BATU)
    result = []
    for kec, h in HARGA_PER_KECAMATAN_KAB.items():
        result.append({"kecamatan": kec, "wilayah": "Kabupaten Malang", "harga": h})
    for kec, h in HARGA_PER_KECAMATAN_KOTA.items():
        result.append({"kecamatan": kec, "wilayah": "Kota Malang", "harga": h})
    for kec, h in HARGA_PER_KECAMATAN_BATU.items():
        result.append({"kecamatan": kec, "wilayah": "Kota Batu", "harga": h})
    return jsonify({
        "data": result,
        "komoditas_tersedia": ["daging_ayam","beras_medium","daging_sapi","telur_broiler"],
        "meta": {"total_kecamatan": len(result),
            "kab_malang": len(HARGA_PER_KECAMATAN_KAB),
            "kota_malang": len(HARGA_PER_KECAMATAN_KOTA),
            "kota_batu": len(HARGA_PER_KECAMATAN_BATU)}
    })

@api_bp.route('/nasional')
def api_nasional():
    from data.harga_data import HARGA_NASIONAL_PIHPS
    return jsonify({"data": [{"id":k,**v} for k,v in HARGA_NASIONAL_PIHPS.items()]})

@api_bp.route('/het')
def api_het():
    from data.harga_data import HET_BAPANAS
    return jsonify({"data": [{"komoditas":k,"het":v} for k,v in HET_BAPANAS.items()]})

@api_bp.route('/ringkasan')
def api_ringkasan():
    from data.harga_data import HARGA_MALANG_KAB, HET_BAPANAS
    from data.harga_data import HARGA_PER_KECAMATAN_KAB, HARGA_PER_KECAMATAN_KOTA, HARGA_PER_KECAMATAN_BATU
    harga_live = _get_live_harga()
    cuaca = _get_live_cuaca()

    data = HARGA_MALANG_KAB
    total = len(data)
    naik  = sum(1 for k in data.values() if k['harga'] > k['harga_lama'])
    turun = sum(1 for k in data.values() if k['harga'] < k['harga_lama'])
    stabil = total - naik - turun

    pb_key = max(data.keys(), key=lambda k: abs(pct_change(data[k]['harga'], data[k]['harga_lama'])))
    pct = pct_change(data[pb_key]['harga'], data[pb_key]['harga_lama'])

    cuaca_now = cuaca.get('kondisi_saat_ini', {}) if cuaca else {}

    return jsonify({
        "total_komoditas": total, "naik": naik, "turun": turun, "stabil": stabil,
        "paling_berubah": {"id": pb_key, "nama": data[pb_key]['nama'],
            "persen": pct, "trend": "naik" if pct > 0 else "turun"},
        "tanggal_data": datetime.now().strftime("%d %b %Y"),
        "sumber": "SI-HARKEPO Kab. Malang + PIHPS Bank Indonesia",
        "cuaca_ringkasan": {
            "kondisi": cuaca_now.get('kondisi',''),
            "suhu": cuaca_now.get('suhu'),
            "ikon": cuaca_now.get('ikon',''),
            "is_live": cuaca.get('is_live', False) if cuaca else False,
        },
        "cakupan_wilayah": {
            "kab_malang_kecamatan": len(HARGA_PER_KECAMATAN_KAB),
            "kota_malang_kecamatan": len(HARGA_PER_KECAMATAN_KOTA),
            "kota_batu_kecamatan": len(HARGA_PER_KECAMATAN_BATU),
        }
    })

@api_bp.route('/status')
def api_status():
    """Status update data dan scheduler."""
    try:
        from fetchers.scheduler import get_cache
        from fetchers.harga_scraper import get_last_update_status
        cache = get_cache()
        logs = get_last_update_status()
    except Exception as e:
        return jsonify({"error": str(e)})

    return jsonify({
        "scheduler_running": cache.get("scheduler_running", False),
        "last_update_cuaca": cache.get("last_update_cuaca"),
        "last_update_harga": cache.get("last_update_harga"),
        "cuaca_live": cache.get("cuaca") is not None,
        "harga_live": cache.get("harga") is not None,
        "prediksi_ready": cache.get("prediksi") is not None,
        "update_log": logs[:5],
        "waktu_server": datetime.now().strftime("%d %b %Y %H:%M:%S WIB"),
    })

@api_bp.route('/refresh')
def api_refresh():
    """Trigger manual refresh semua data (untuk testing/admin)."""
    import threading
    def do_refresh():
        from fetchers.scheduler import run_all_updates
        run_all_updates()
    threading.Thread(target=do_refresh, daemon=True).start()
    return jsonify({"status": "ok", "pesan": "Refresh dimulai di background", "waktu": datetime.now().isoformat()})
