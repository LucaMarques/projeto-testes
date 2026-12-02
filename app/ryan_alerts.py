from copy import deepcopy

from flask import jsonify

from .domain import DomainError


def register_alert_routes(app, store, endpoint, require, fault, user):
    @app.get("/api/v1/alertas")
    @endpoint
    def alerts():
        require("ALERTA_VISUALIZAR")
        fault("alertas.listar")
        id = user()["id"]
        rows = [deepcopy(a) | {"lido": id in a["leituras"], "lido_em": a["leituras"].get(id)}
                for a in store.data["alertas"].values() if id in a["destinatarios"]]
        return jsonify(sorted(rows, key=lambda a: a["created_at"], reverse=True))

    @app.patch("/api/v1/alertas/<id>/leitura")
    @endpoint
    def read_alert(id):
        require("ALERTA_VISUALIZAR")
        fault("alertas.leitura")
        row = store.data["alertas"].get(id)
        if not row or user()["id"] not in row["destinatarios"]:
            raise DomainError("Alerta não encontrado.", 404)
        row["leituras"].setdefault(user()["id"], store.data["clock"])
        return {"ok": True}
