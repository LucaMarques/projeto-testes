import os
from pathlib import Path

from app import create_app

if __name__ == "__main__":
    root = Path(__file__).resolve().parent / "dados"
    os.environ.setdefault("BVAPP_SERVICOS_JSON", str(root / "servicos.json"))
    os.environ.setdefault("BVAPP_ORDENS_JSON", str(root / "ordens.json"))
    os.environ.setdefault("BVAPP_TIPOS_JSON", str(root / "tipos_servico.json"))
    app = create_app()
    app.extensions["lab_store"].start_scheduler()
    # One process owns the in-memory store and the scheduler.
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True, use_reloader=False)
