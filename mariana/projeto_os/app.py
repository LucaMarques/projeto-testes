"""Base mínima para testar o módulo de OS antes da implementação."""
from flask import Flask, jsonify


def create_app(path=None):
    app = Flask(__name__)

    @app.get("/")
    def inicio():
        return "<h1>Ordens de serviço</h1>", 200

    @app.route("/api/ordens", methods=["GET", "POST"])
    @app.route("/api/ordens/<id>", methods=["GET", "PUT", "DELETE"])
    @app.get("/api/ordens/exportar/<formato>")
    def pendente(id=None, formato=None):
        return jsonify(error="Operação ainda não implementada"), 501

    return app
