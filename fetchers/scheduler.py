"""
Scheduler Otomatis — HarvestID Malang Raya
Menjalankan update data secara terjadwal menggunakan APScheduler.

Jadwal:
- Cuaca BMKG    : setiap 3 jam (data BMKG diperbarui ~4x sehari)
- Harga pangan  : setiap hari jam 07:00 WIB (setelah pasar buka)
- Prediksi harga: setiap hari jam 07:30 WIB (setelah data harga update)
"""

import logging
import json
import os
import threading
from datetime import datetime

logger = logging.getLogger(__name__)

# Cache in-memory (di-update oleh scheduler)
_cache = {
    "cuaca": None,
    "harga": None,
    "prediksi": None,
    "last_update_cuaca": None,
    "last_update_harga": None,
    "scheduler_running": False,
}
_cache_lock = threading.Lock()


def get_cache():
    return _cache


def update_cuaca():
    """Update data cuaca dari BMKG API."""
    try:
        from fetchers.bmkg_fetcher import fetch_all_malang
        logger.info("Scheduler: Update cuaca BMKG dimulai...")
        data = fetch_all_malang()
        if data:
            with _cache_lock:
                _cache["cuaca"] = data
                _cache["last_update_cuaca"] = datetime.now().isoformat()
            logger.info("Scheduler: Cuaca BMKG berhasil diupdate")
        else:
            logger.warning("Scheduler: Data cuaca BMKG kosong, pakai cache/fallback")
    except Exception as e:
        logger.error(f"Scheduler update_cuaca error: {e}")


def update_harga():
    """Update data harga dari sumber online."""
    try:
        from fetchers.harga_scraper import update_harga_from_sources
        logger.info("Scheduler: Update harga dimulai...")
        data = update_harga_from_sources()
        if data:
            with _cache_lock:
                _cache["harga"] = data
                _cache["last_update_harga"] = datetime.now().isoformat()
            logger.info(f"Scheduler: {len(data)} komoditas berhasil diupdate")
        else:
            logger.warning("Scheduler: Data harga kosong, pakai fallback")
    except Exception as e:
        logger.error(f"Scheduler update_harga error: {e}")


def update_prediksi():
    """Hitung ulang prediksi harga setelah data diperbarui."""
    try:
        from fetchers.predictor import batch_predict
        from data.harga_data import HARGA_MALANG_KAB, HISTORI_HARGA

        with _cache_lock:
            harga = _cache.get("harga") or HARGA_MALANG_KAB
            cuaca = _cache.get("cuaca")

        logger.info("Scheduler: Update prediksi dimulai...")
        prediksi = batch_predict(harga, HISTORI_HARGA, cuaca)

        with _cache_lock:
            _cache["prediksi"] = prediksi

        logger.info("Scheduler: Prediksi berhasil diupdate")
    except Exception as e:
        logger.error(f"Scheduler update_prediksi error: {e}")


def run_all_updates():
    """Jalankan semua update sekaligus (untuk startup atau manual refresh)."""
    update_cuaca()
    update_harga()
    update_prediksi()


def start_scheduler():
    """Mulai scheduler background."""
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        from apscheduler.triggers.cron import CronTrigger

        scheduler = BackgroundScheduler(timezone="Asia/Jakarta")

        # Cuaca: setiap 3 jam
        scheduler.add_job(
            update_cuaca,
            trigger=CronTrigger(hour="*/3", minute=5),
            id="update_cuaca",
            name="Update Cuaca BMKG",
            replace_existing=True,
        )

        # Harga: setiap hari jam 07:00 WIB
        scheduler.add_job(
            update_harga,
            trigger=CronTrigger(hour=7, minute=0),
            id="update_harga",
            name="Update Harga Pangan",
            replace_existing=True,
        )

        # Prediksi: setiap hari jam 07:30 WIB
        scheduler.add_job(
            update_prediksi,
            trigger=CronTrigger(hour=7, minute=30),
            id="update_prediksi",
            name="Update Prediksi Harga",
            replace_existing=True,
        )

        scheduler.start()
        with _cache_lock:
            _cache["scheduler_running"] = True

        logger.info("✅ Scheduler berhasil dimulai")
        logger.info("   - Cuaca BMKG: setiap 3 jam")
        logger.info("   - Harga: setiap hari 07:00 WIB")
        logger.info("   - Prediksi: setiap hari 07:30 WIB")

        return scheduler

    except ImportError:
        logger.warning("APScheduler tidak terinstall. Scheduler tidak berjalan.")
        logger.warning("Install dengan: pip install apscheduler")
        return None
    except Exception as e:
        logger.error(f"Gagal start scheduler: {e}")
        return None
