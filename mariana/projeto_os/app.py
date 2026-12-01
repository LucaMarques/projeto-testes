"""Miniaplicação independente de OS de Mariana, com arquivo JSON."""
import csv
import io
import json
import os
import tempfile
from datetime import date
from decimal import Decimal, InvalidOperation
from io import BytesIO
from pathlib import Path
from threading import RLock

from flask import Flask, Response, jsonify, render_template, request

SERVICOS = {"S01": "Limpeza de painéis", "S02": "Inspeção de inversores"}
PRESTADORES = {"P01": "Equipe A", "P02": "Equipe B"}
HOJE_DEMONSTRACAO = date(2026, 11, 1)
ATIVOS = {"S01": [
    {"id": "A01", "tipo": "Painel", "numero_serie": "PAINEL-001"},
    {"id": "A02", "tipo": "Painel", "numero_serie": "PAINEL-002"},
    {"id": "A03", "tipo": "Inversor", "numero_serie": "INVERSOR-001"}], "S02": []}
TRANSICOES = {"Aberta": ["Em andamento", "Cancelada"],
              "Em andamento": ["Concluída", "Atrasada"], "Concluída": [],
              "Atrasada": [], "Cancelada": []}


def create_app(path=None):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    arquivo = Path(path) if path else Path(__file__).resolve().parent / "dados" / "ordens.json"
    lock = RLock()

    def carregar():
        if not arquivo.exists():
            return {}
        rows = json.loads(arquivo.read_text(encoding="utf-8"))
        if not isinstance(rows, dict):
            raise ValueError("Arquivo JSON inválido.")
        return rows

    def salvar(rows):
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=arquivo.parent,
                                             prefix=".ordens-", suffix=".tmp", delete=False) as stream:
                temporary = stream.name
                json.dump(rows, stream, ensure_ascii=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, arquivo)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)

    def erro(message, status=400):
        return jsonify(error=message), status

    def validar(payload, old=None):
        row = {**(old or {}), **payload}
        if not isinstance(row.get("descricao"), str) or len(row["descricao"].strip()) < 10:
            raise ValueError("Descrição deve ter ao menos 10 caracteres.")
        row["descricao"] = row["descricao"].strip()
        if row.get("servico_id") not in SERVICOS or row.get("prestador_id") not in PRESTADORES:
            raise ValueError("Serviço e prestador devem existir.")
        try:
            cost = Decimal(str(row["custo"]))
            abertura = date.fromisoformat(row["data_abertura"])
            prevista = date.fromisoformat(row["data_prevista"])
        except (KeyError, ValueError, InvalidOperation, TypeError) as exc:
            raise ValueError("Custo e datas devem ser válidos.") from exc
        if not cost.is_finite() or cost <= 0:
            raise ValueError("Custo deve ser positivo.")
        if prevista < abertura:
            raise ValueError("Previsão não pode anteceder a abertura.")
        row["custo"] = str(cost.quantize(Decimal("0.01")))
        if not old:
            row["status"] = "Atrasada" if prevista < HOJE_DEMONSTRACAO else "Em andamento" if abertura <= HOJE_DEMONSTRACAO else "Aberta"
        return row

    def consultar(rows):
        items = [row for row in rows.values() if not row["deletado"]]
        term = request.args.get("busca", "").strip().casefold()
        if term:
            items = [row for row in items if term in row["id"].casefold()]
        for field in ("status", "servico_id", "prestador_id"):
            value = request.args.get(field)
            if value:
                items = [row for row in items if row[field] == value]
        for field in ("data_abertura", "data_prevista"):
            start = request.args.get(field + "_inicio")
            end = request.args.get(field + "_fim")
            if start and end and start > end:
                raise ValueError("Período inválido.")
            if start:
                items = [row for row in items if row[field] >= start]
            if end:
                items = [row for row in items if row[field] <= end]
        order = request.args.get("order_by", "id")
        direction = request.args.get("order_dir", "asc")
        if order not in ("id", "data_prevista") or direction not in ("asc", "desc"):
            raise ValueError("Ordenação inválida.")
        items.sort(key=lambda row: row[order], reverse=direction == "desc")
        if request.endpoint != "exportar" and request.args.get("page"):
            try:
                page = int(request.args["page"])
                size = int(request.args.get("page_size", 10))
                if page < 1 or size < 1 or size > 200:
                    raise ValueError()
            except ValueError as exc:
                raise ValueError("Paginação inválida.") from exc
            items = items[(page - 1) * size:page * size]
        return items

    def gerar_pdf(items, filename):
        from reportlab.pdfgen import canvas
        output = BytesIO()
        document = canvas.Canvas(output)
        document.setFont("Helvetica", 12)
        document.drawString(40, 800, "Ordens de Servico")
        for index, row in enumerate(items):
            document.drawString(40, 775 - index * 20,
                                f"{row['id']} - {row['descricao'][:60]} - {row['status']}")
        document.save()
        return Response(output.getvalue(), mimetype="application/pdf",
                        headers={"Content-Disposition": f"attachment; filename={filename}"})

    @app.get("/")
    def inicio():
        return render_template("os.html", servicos=SERVICOS, prestadores=PRESTADORES)

    @app.route("/api/ordens", methods=["GET", "POST"])
    def ordens():
        with lock:
            rows = carregar()
            if request.method == "GET":
                try:
                    return jsonify(consultar(rows))
                except ValueError as exc:
                    return erro(str(exc))
            payload = request.get_json(silent=True)
            if not isinstance(payload, dict):
                return erro("Envie um objeto JSON.")
            try:
                row = validar(payload)
            except ValueError as exc:
                return erro(str(exc))
            sequence = max((int(key[3:]) for key in rows if key.startswith("OS-") and key[3:].isdigit()), default=0) + 1
            row.update(id=f"OS-{sequence:04}", deletado=False)
            rows[row["id"]] = row
            salvar(rows)
            return jsonify(row), 201

    @app.route("/api/ordens/<id>", methods=["GET", "PUT", "DELETE"])
    def ordem(id):
        with lock:
            rows = carregar()
            old = rows.get(id)
            if not old or old["deletado"]:
                return erro("Ordem de Serviço não encontrada.", 404)
            if request.method == "GET":
                return jsonify(old)
            if request.method == "DELETE":
                rows[id]["deletado"] = True
                salvar(rows)
                return jsonify(ok=True)
            payload = request.get_json(silent=True)
            if not isinstance(payload, dict):
                return erro("Envie um objeto JSON.")
            try:
                rows[id] = validar(payload, old)
            except ValueError as exc:
                return erro(str(exc))
            salvar(rows)
            return jsonify(rows[id])

    @app.get("/api/ordens/indicadores")
    def indicadores():
        with lock:
            rows = [row for row in carregar().values() if not row["deletado"]]
        return jsonify({status: sum(row["status"] == status for row in rows)
                        for status in ("Aberta", "Em andamento", "Concluída", "Atrasada")})

    @app.get("/api/ordens/<id>/conta")
    @app.get("/api/ordens/<id>/ativos")
    def relacoes(id):
        with lock:
            row = carregar().get(id)
        if not row or row["deletado"]:
            return erro("Ordem de Serviço não encontrada.", 404)
        if request.path.endswith("/conta"):
            return jsonify(None)
        return jsonify(ATIVOS[row["servico_id"]])

    @app.patch("/api/ordens/<id>/status")
    def status(id):
        with lock:
            rows = carregar()
            row = rows.get(id)
            if not row or row["deletado"]:
                return erro("Ordem de Serviço não encontrada.", 404)
            payload = request.get_json(silent=True) or {}
            target = payload.get("status")
            if target not in TRANSICOES.get(row["status"], []):
                return erro("Transição de status não permitida.", 409)
            row["status"] = target
            salvar(rows)
            return jsonify(row)

    @app.get("/api/ordens/<id>/export")
    def exportar_individual(id):
        with lock:
            row = carregar().get(id)
        if not row or row["deletado"]:
            return erro("Ordem de Serviço não encontrada.", 404)
        return gerar_pdf([row], f"ordem_servico_{id}.pdf")

    @app.get("/api/ordens/exportar/<formato>")
    def exportar(formato):
        if formato not in ("csv", "pdf"):
            return erro("Formato não suportado.")
        with lock:
            try:
                items = consultar(carregar())
            except ValueError as exc:
                return erro(str(exc))
        if not items:
            return erro("Não há dados disponíveis para exportação.", 422)
        if formato == "pdf":
            return gerar_pdf(items, "ordens_servico.pdf")
        output = io.StringIO()
        fields = {"ID": "id", "Descrição": "descricao", "Serviço": "servico_id", "Prestador": "prestador_id",
                  "Custo": "custo", "Abertura": "data_abertura", "Prevista": "data_prevista", "Status": "status"}
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        for row in items:
            writer.writerow({label: row[key] for label, key in fields.items()})
        return Response(output.getvalue(), mimetype="text/csv; charset=utf-8",
                        headers={"Content-Disposition": "attachment; filename=ordens_servico.csv"})

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5001, debug=False)
