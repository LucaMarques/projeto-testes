import os
from pathlib import Path

from app import create_app

if __name__ == "__main__":
    os.environ.setdefault("BVAPP_SERVICOS_JSON", str(Path(__file__).resolve().parent / "dados" / "servicos.json"))
    os.environ.setdefault("BVAPP_ORDENS_JSON", str(Path(__file__).resolve().parent / "dados" / "ordens.json"))
    app = create_app()
    app.extensions["lab_store"].start_scheduler()
    # One process owns the in-memory store and the scheduler.
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True, use_reloader=False)
