"""
HarvestID Malang Raya — Flask App v3
Auto-update: BMKG API live + Scraper harga + Prediksi otomatis
"""
import os
import sys
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/harvestid.log", encoding="utf-8"),
    ]
)
logger = logging.getLogger(__name__)

from flask import Flask

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["JSON_ENSURE_ASCII"] = False

from routes.main import main_bp
from routes.api import api_bp
app.register_blueprint(main_bp)
app.register_blueprint(api_bp, url_prefix="/api")

def startup():
    logger.info("=== HarvestID Malang Raya v3 Starting ===")
    try:
        from fetchers.harga_scraper import init_db
        init_db()
    except Exception as e:
        logger.warning(f"DB init: {e}")

    import threading
    def initial_update():
        from fetchers.scheduler import run_all_updates
        logger.info("Running initial data update...")
        run_all_updates()
    threading.Thread(target=initial_update, daemon=True).start()

    from fetchers.scheduler import start_scheduler
    start_scheduler()
    logger.info("=== App ready ===")

if __name__ == "__main__":
    startup()
    app.run(debug=False, host="0.0.0.0", port=5000, use_reloader=False)
