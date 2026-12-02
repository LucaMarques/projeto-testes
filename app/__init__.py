import atexit
import os
import secrets
import time
from copy import deepcopy
from datetime import datetime, timezone
from functools import wraps
from io import BytesIO

from flask import Flask, jsonify, render_template, request, send_file, session
from werkzeug.exceptions import HTTPException

from .domain import (DomainError, Store, account_view, assets_for, integer,
                     order_view, query, record, service_view)
from .exports import csv_bytes, date_text, money, order_fields, pdf_bytes, service_fields
from .seeds import PERMISSIONS, PRESETS
from .luca_services import save_service
from .luca_storage import ServiceFile
from .mariana_orders import TRANSITIONS, save_order
from mariana.projeto_os.storage import OrderFile
from .thatyane_storage import ServiceTypeFile
from .thatyane_tipos import query_types, remove_type, save_type, set_type_status, type_fields, type_view


def create_app():
    app = Flask(__name__)
    app.config.update(SECRET_KEY=os.environ.get("LAB_SECRET_KEY") or secrets.token_hex(32),
                      MAX_CONTENT_LENGTH=2*1024*1024, SESSION_COOKIE_SAMESITE="Strict")
    store = Store()
    storage_path = os.environ.get("BVAPP_SERVICOS_JSON")
    service_file = ServiceFile(storage_path) if storage_path else None
    if service_file:
        saved_services = service_file.load()
        if saved_services is not None:
            store.data["servicos"] = saved_services
    order_path = os.environ.get("BVAPP_ORDENS_JSON")
    order_file = OrderFile(order_path) if order_path else None
    if order_file and order_file.path.exists():
        store.data["ordens"] = order_file.load()
    types_storage_path = os.environ.get("BVAPP_TIPOS_JSON")
    type_file = ServiceTypeFile(types_storage_path) if types_storage_path else None
    if type_file:
        saved_types = type_file.load()
        if saved_types is not None:
            store.data["tipos"] = saved_types
    app.extensions["lab_store"] = store
    atexit.register(store.stop.set)

    def user():
        u = store.data["users"].get(session.get("user_id"))
        if not u or not u.get("ativo"):
            raise DomainError("Autenticação necessária.", 401)
        return u

    def allowed(permission):
        return permission in user()["permissoes"]

    def require(permission):
        if not allowed(permission):
            raise DomainError("Sem permissão para esta operação.", 403)

    def body():
        value = request.get_json(silent=True)
        if not isinstance(value, dict):
            raise DomainError("Envie um objeto JSON válido.")
        return value

    def fault(operation):
        time.sleep(store.data["config"]["delay_ms"]/1000)
        faults = store.data["faults"]
        key = operation if faults.get(operation) else "*" if faults.get("*") else None
        if key:
            faults[key] -= 1
            if not faults[key]:
                faults.pop(key)
            raise DomainError("Não foi possível concluir a operação. Nenhuma alteração foi confirmada.", 503)

    def endpoint(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            with store.lock:
                return fn(*args, **kwargs)
        return wrapped

    def persist_change(action, table, storage):
        if not storage:
            return action()
        before = deepcopy(store.data)
        try:
            result = action()
            storage.save(store.data[table])
            return result
        except Exception:
            store.data = before
            raise

    def persist_type_change(action):
        if not type_file:
            return action()
        before = deepcopy(store.data)
        try:
            result = action()
            type_file.save(store.data["tipos"])
            return result
        except Exception:
            store.data = before
            raise

    @app.before_request
    def local_lab_only():
        if request.remote_addr not in ("127.0.0.1", "::1"):
            raise DomainError("Este ambiente é exclusivamente local.", 403)
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            # UI and future Selenium fetch calls are same-origin JSON requests.
            if not request.is_json or request.headers.get("Sec-Fetch-Site") == "cross-site":
                raise DomainError("Use uma solicitação JSON da aplicação local.", 403)

    @app.after_request
    def no_cache(response):
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(DomainError)
    def domain_error(error):
        return jsonify(error=error.message), error.status

    @app.errorhandler(Exception)
    def unexpected(error):
        if isinstance(error, HTTPException):
            return jsonify(error=error.description), error.code
        app.logger.exception("Erro no ambiente didático")
        return jsonify(error="Não foi possível concluir a operação."), 500

    @app.get("/")
    @app.get("/login")
    @app.get("/servicos")
    @app.get("/tipos-servico")
    @app.get("/ordens-servico")
    @app.get("/ordens-servico/<status>")
    @app.get("/area-cooperado/feed-alertas")
    @app.get("/laboratorio")
    def shell(status=None):
        return render_template("index.html")

    @app.get("/health")
    def health():
        return {"status": "ok", "storage": "memory"}

    @app.route("/api/session", methods=["GET", "POST", "DELETE"])
    @endpoint
    def sessions():
        if request.method == "DELETE":
            session.clear()
            return {"ok": True}
        if request.method == "POST":
            candidate = store.data["users"].get(body().get("user_id"))
            if not candidate or not candidate.get("ativo"):
                raise DomainError("Usuário de demonstração indisponível.")
            session["user_id"] = candidate["id"]
        current = store.data["users"].get(session.get("user_id"))
        return {"user": current, "users": [{k: u[k] for k in ("id", "nome", "perfis", "ativo")} for u in store.data["users"].values()]}

    @app.get("/api/options")
    @endpoint
    def options():
        user()
        d = store.data
        return {"tipos": list(d["tipos"].values()), "ativos": [{k:a[k] for k in ("id","nome","deletado")} for a in d["ativos"].values()],
                "servicos": [{"id": s["id"], "nome": s["nome"]} for s in d["servicos"].values() if not s["deletado"]],
                "prestadores": list(d["prestadores"].values()), "transitions": TRANSITIONS}

    @app.route("/api/v1/servicos/", methods=["GET", "POST"], strict_slashes=False)
    @app.get("/api/v1/servicos/paginacao")
    @endpoint
    def services():
        if request.method == "POST":
            require("SERVICO_ADICIONAR")
            fault("servicos.criar")
            return persist_change(lambda: save_service(store.data, body(), user()["id"]), "servicos", service_file), 201
        require("SERVICO_LISTAR")
        fault("servicos.listar")
        return listing("servicos")

    def listing(table):
        rows = query(store.data, table, request.args)
        if not request.path.endswith("paginacao"):
            return jsonify(rows)
        page = integer(request.args.get("page", 1), "Página", 1)
        size = integer(request.args.get("page_size", 10), "Itens por página", 1)
        if size > 200:
            raise DomainError("Use até 200 itens por página.")
        return {"items": rows[(page-1)*size:page*size], "total": len(rows), "page": page, "page_size": size}

    @app.route("/api/v1/servicos/<id>", methods=["GET", "PUT", "DELETE"])
    @app.route("/api/v1/servicos/<id>/status", methods=["PATCH"])
    @endpoint
    def service_item(id):
        permission = {"GET":"VISUALIZAR", "PUT":"EDITAR", "PATCH":"EDITAR", "DELETE":"EXCLUIR"}[request.method]
        require("SERVICO_"+permission)
        fault("servicos."+{"GET":"detalhe","PUT":"editar","PATCH":"status","DELETE":"excluir"}[request.method])
        row = record(store.data, "servicos", id)
        if request.method == "GET":
            return service_view(store.data, row)
        if request.method in ("PUT", "PATCH"):
            payload = body()
            if request.method == "PATCH":
                payload = {"status": payload.get("status")}
            return persist_change(lambda: save_service(store.data, payload, user()["id"], id), "servicos", service_file)
        if any(o["servico_id"] == id for o in store.data["ordens"].values()):
            raise DomainError("Existe Ordem de Serviço vinculada; a exclusão está bloqueada.", 409)
        def remove():
            row["deletado"] = True
            return {"ok": True}
        return persist_change(remove, "servicos", service_file)

    @app.get("/api/v1/servicos/<id>/ativos")
    @app.get("/api/v1/servicos/<id>/ordens-servico")
    @endpoint
    def service_relations(id):
        require("SERVICO_VISUALIZAR")
        asset = request.path.endswith("ativos")
        fault("servicos.ativos" if asset else "servicos.ordens")
        row = record(store.data, "servicos", id)
        if asset:
            return jsonify(assets_for(store.data, row))
        rows = [order_view(store.data, o) for o in store.data["ordens"].values() if o["servico_id"] == id and not o["deletado"]]
        return jsonify(sorted(rows, key=lambda o: o["data_prevista"], reverse=True))

    @app.route("/api/v1/tipos_servico/", methods=["GET", "POST"], strict_slashes=False)
    @app.get("/api/v1/tipos_servico/paginacao")
    @endpoint
    def service_types():
        if request.method == "POST":
            require("SERVICO_ADICIONAR")
            fault("tipos.criar")
            return persist_type_change(lambda: save_type(store.data, body())), 201
        require("SERVICO_LISTAR")
        fault("tipos.listar")
        rows = query_types(store.data, request.args)
        if not request.path.endswith("paginacao"):
            return jsonify(rows)
        page = integer(request.args.get("page", 1), "Página", 1)
        size = integer(request.args.get("page_size", 10), "Itens por página", 1)
        if size > 200:
            raise DomainError("Use até 200 itens por página.")
        return {"items": rows[(page-1)*size:page*size], "total": len(rows), "page": page, "page_size": size}

    @app.route("/api/v1/tipos_servico/<id>", methods=["GET", "PUT", "DELETE"])
    @app.route("/api/v1/tipos_servico/<id>/status", methods=["PATCH"])
    @endpoint
    def service_type_item(id):
        permission = {"GET": "VISUALIZAR", "PUT": "EDITAR", "PATCH": "EDITAR", "DELETE": "EXCLUIR"}[request.method]
        require("SERVICO_" + permission)
        fault("tipos." + {"GET": "detalhe", "PUT": "editar", "PATCH": "status", "DELETE": "excluir"}[request.method])
        row = record(store.data, "tipos", id)
        if request.method == "GET":
            return type_view(row)
        if request.method == "PUT":
            return persist_type_change(lambda: save_type(store.data, body(), id))
        if request.method == "PATCH":
            return persist_type_change(lambda: set_type_status(store.data, id, body()))
        return persist_type_change(lambda: remove_type(store.data, id))

    @app.route("/api/v1/ordens_servico/", methods=["GET", "POST"], strict_slashes=False)
    @app.get("/api/v1/ordens_servico/paginacao")
    @endpoint
    def orders():
        if request.method == "POST":
            require("OS_ADICIONAR")
            fault("ordens.criar")
            return persist_change(lambda: save_order(store.data, body(), user()["id"]), "ordens", order_file), 201
        require("OS_LISTAR")
        fault("ordens.listar")
        return listing("ordens")

    @app.get("/api/v1/ordens_servico/indicadores")
    @endpoint
    def indicators():
        require("OS_LISTAR")
        fault("ordens.indicadores")
        return {status: sum(o["status"] == status and not o["deletado"] for o in store.data["ordens"].values())
                for status in ("Aberta", "Em andamento", "Concluída", "Atrasada")}

    @app.route("/api/v1/ordens_servico/<id>", methods=["GET", "PUT", "DELETE"])
    @app.route("/api/v1/ordens_servico/<id>/status", methods=["PATCH"])
    @endpoint
    def order_item(id):
        action = {"GET":"VISUALIZAR", "PUT":"EDITAR", "PATCH":"EDITAR", "DELETE":"EXCLUIR"}[request.method]
        require("OS_"+action)
        fault("ordens."+{"GET":"detalhe","PUT":"editar","PATCH":"status","DELETE":"excluir"}[request.method])
        row = record(store.data, "ordens", id)
        if request.method == "GET":
            return order_view(store.data, row)
        if request.method == "PUT":
            return persist_change(lambda: save_order(store.data, body(), user()["id"], id), "ordens", order_file)
        if request.method == "PATCH":
            target = body().get("status")
            if target not in TRANSITIONS.get(row["status"], []):
                raise DomainError("Transição de status não permitida.", 409)
            def change_status():
                row["status"] = target
                return order_view(store.data, row)
            return persist_change(change_status, "ordens", order_file)
        if account_view(store.data, id):
            raise DomainError("Conta vinculada impede a remoção da Ordem de Serviço.", 409)
        def remove_order():
            row["deletado"] = True
            return {"ok": True}
        return persist_change(remove_order, "ordens", order_file)

    @app.get("/api/v1/servicos/ordem-servico/<id>")
    @app.get("/api/v1/servicos/ordem-servico/<id>/ativos")
    @endpoint
    def order_from_service(id):
        require("SERVICO_VISUALIZAR")
        asset = request.path.endswith("/ativos")
        fault("ordens.ativos" if asset else "ordens.detalhe")
        row = record(store.data, "ordens", id)
        if asset:
            return jsonify(assets_for(store.data, record(store.data, "servicos", row["servico_id"])))
        return order_view(store.data, row)

    @app.get("/api/v1/ordens_servico/<id>/ativos")
    @app.get("/api/v1/ordens_servico/<id>/conta")
    @endpoint
    def order_relations(id):
        require("OS_VISUALIZAR")
        asset = request.path.endswith("ativos")
        require("ATIVO_VISUALIZAR" if asset else "CONTA_VISUALIZAR")
        fault("ordens.ativos" if asset else "ordens.conta")
        row = record(store.data, "ordens", id)
        if asset:
            return jsonify(assets_for(store.data, record(store.data, "servicos", row["servico_id"])))
        return jsonify(account_view(store.data, id))

    def download(content, name, format):
        return send_file(BytesIO(content), mimetype="application/pdf" if format == "pdf" else "text/csv; charset=utf-8",
                         as_attachment=True, download_name=name)

    @app.get("/api/v1/<module>/exportar/<format>")
    @endpoint
    def export_list(module, format):
        if module not in ("servicos", "ordens_servico", "tipos_servico"):
            raise DomainError("Módulo não encontrado.", 404)
        service = module == "servicos"
        types = module == "tipos_servico"
        require("SERVICO_LISTAR" if (service or types) else "OS_LISTAR")
        if format not in ("csv", "pdf"):
            raise DomainError("Formato não suportado.")
        fault("servicos.exportar" if service else "tipos.exportar" if types else "ordens.exportar")
        rows = query_types(store.data, request.args) if types else query(store.data, "servicos" if service else "ordens", request.args)
        if not rows:
            raise DomainError("Não há dados disponíveis para exportação", 422)
        fields = [type_fields(r) if types else service_fields(r) if service else order_fields(r, extended=format == "csv") for r in rows]
        title = "Tipos de Serviço" if types else "Serviços" if service else "Ordens de Serviço"
        prefix = "tipos_servico_" if types else "exportacao_servicos_" if service else "ordens_servico_"
        content = csv_bytes(fields) if format == "csv" else pdf_bytes(title, [(f"Registro {i+1}", f) for i,f in enumerate(fields)])
        stamp = datetime.fromisoformat(store.data["clock"]).strftime("%Y%m%d_%H%M%S")
        return download(content, prefix+stamp+"."+format, format)

    @app.get("/api/v1/<module>/<id>/export")
    @endpoint
    def export_individual(module, id):
        d = store.data
        if module == "servicos":
            require("SERVICO_VISUALIZAR")
            fault("servicos.exportar_individual")
            row = service_view(d, record(d, "servicos", id))
            sections = [("Serviço "+id, service_fields(row, True))]
            sections += [("Ordem de Serviço "+o["id"], {"ID":o["id"], "Status":o["status"], "Abertura":date_text(o["data_abertura"])})
                         for o in d["ordens"].values() if o["servico_id"] == id and not o["deletado"]]
            name = f"servico_{id}.pdf"
        elif module == "ordens_servico":
            require("OS_VISUALIZAR")
            fault("ordens.exportar_individual")
            row = order_view(d, record(d, "ordens", id))
            sections = [("Ordem de Serviço "+id, order_fields(row, True))]
            if allowed("ATIVO_VISUALIZAR"):
                assets = assets_for(d, d["servicos"][row["servico_id"]])
                sections += [("Ativo "+a["id"], {"Tipo":a["tipo"], "Número de série":a["numero_serie"], "Status":a["status"], "Entrada em operação":date_text(a.get("data_entrada_operacao"))}) for a in assets]
                if not assets:
                    sections.append(("Ativos", {"Informação":"Nenhum ativo associado"}))
            if allowed("CONTA_VISUALIZAR"):
                account = account_view(d, id)
                sections.append(("Conta associada", {"Nome":account["nome"], "Descrição":account.get("descricao") or "Não informado",
                    "Valor total":money(account["valor_total"]), "Status":account["status"], "Tipo":account["tipo"],
                    "Lançamento":date_text(account["data_lancamento"])} if account else {"Informação":"Nenhuma conta associada"}))
            stamp = datetime.fromisoformat(d["clock"]).strftime("%Y%m%d_%H%M%S")
            name = f"ordem_servico_{id}_{stamp}.pdf"
        elif module == "tipos_servico":
            require("SERVICO_VISUALIZAR")
            fault("tipos.exportar_individual")
            row = type_view(record(d, "tipos", id))
            sections = [("Tipo de Serviço", {"Nome": row["nome"], "Descrição": row["descricao"]})]
            linked = [s for s in d["servicos"].values() if s.get("tipo_servico_id") == id and not s.get("deletado")]
            if linked:
                sections += [
                    ("Serviço " + s["id"], {
                        "Nome": s["nome"],
                        "Periodicidade": "Não recorrente" if not s["periodicidade"] else f"{s['periodicidade']} dias",
                    })
                    for s in linked
                ]
            else:
                sections.append(("Serviços associados", {"Informação": "Nenhum serviço associado"}))
            name = f"tipo_servico_{id}.pdf"
        else:
            raise DomainError("Módulo não encontrado.", 404)
        return download(pdf_bytes("BVapp · Exportação individual", sections), name, "pdf")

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

    # Preparation API intentionally independent of the demo user's permissions.
    # It is available only on loopback, in this educational application.
    @app.get("/api/lab")
    @endpoint
    def lab_info():
        return {"presets": PRESETS, "permissions": PERMISSIONS, "state": store.data,
                "next_run_in_seconds": max(0, round(store.deadline-time.monotonic(), 1))}

    @app.post("/api/lab/reset")
    @endpoint
    def reset():
        preset = body().get("preset", "demonstracao")
        if preset not in PRESETS:
            raise DomainError("Massa desconhecida.")
        store.reset(preset)
        return {"ok": True, "preset": preset}

    @app.post("/api/lab/config")
    @endpoint
    def config():
        payload = body()
        candidate = deepcopy(store.data["config"])
        for key, minimum, maximum in [("interval_seconds",1,3600),("window_days",0,365),("dedupe_days",1,365),("delay_ms",0,5000)]:
            if key in payload:
                value = integer(payload[key], key, minimum)
                if value > maximum:
                    raise DomainError(f"{key}: máximo {maximum}.")
                candidate[key] = value
        for key in ("scheduler_enabled", "include_overdue", "block_open_orders"):
            if key in payload:
                if not isinstance(payload[key], bool):
                    raise DomainError(f"{key} deve ser booleano.")
                candidate[key] = payload[key]
        clock = store.data["clock"]
        if "clock" in payload:
            try:
                parsed = datetime.fromisoformat(payload["clock"])
                clock = parsed.replace(tzinfo=timezone.utc).isoformat() if not parsed.tzinfo else parsed.astimezone(timezone.utc).isoformat()
            except (ValueError, TypeError):
                raise DomainError("Relógio inválido.")
        store.data.update(config=candidate, clock=clock)
        store.deadline = time.monotonic()+candidate["interval_seconds"]
        return {"ok": True}

    @app.post("/api/lab/fault")
    @endpoint
    def inject_fault():
        payload = body()
        operation = payload.get("operation")
        if not isinstance(operation, str) or not operation:
            raise DomainError("Informe a operação.")
        store.data["faults"][operation] = integer(payload.get("count", 1), "Quantidade", 1)
        return {"ok": True}

    @app.post("/api/lab/run")
    @endpoint
    def manual_run():
        return store.run_scheduler()

    @app.put("/api/lab/users/<id>")
    @endpoint
    def set_user(id):
        row = store.data["users"].get(id)
        if not row:
            raise DomainError("Usuário não encontrado.", 404)
        payload = body()
        permissions = payload.get("permissoes", row["permissoes"])
        profiles = payload.get("perfis", row["perfis"])
        if not isinstance(permissions, list) or any(p not in PERMISSIONS for p in permissions) or not isinstance(profiles, list):
            raise DomainError("Permissões ou perfis inválidos.")
        row.update(permissoes=permissions, perfis=profiles)
        return {"ok": True}

    @app.put("/api/lab/state")
    @endpoint
    def replace_state():
        # Fixture editing is for preparing alternatives, never for performing a tested action.
        candidate = body()
        validate_snapshot(candidate)
        store.data = deepcopy(candidate)
        store.deadline = time.monotonic()+store.data["config"]["interval_seconds"]
        return {"ok": True}

    return app


def validate_snapshot(data):
    """Reject malformed fixture replacements atomically, allowing intentional deleted links."""
    from .domain import parse_date, next_date
    try:
        for table in ("users", "ativos", "tipos", "prestadores", "servicos", "ordens", "contas", "pagamentos", "alertas"):
            if not isinstance(data[table], dict):
                raise ValueError(table)
            for id, row in data[table].items():
                if not isinstance(row, dict) or row["id"] != id:
                    raise ValueError(table+"/id")
        for table in ("auditoria", "historico", "execucoes"):
            if not isinstance(data[table], list):
                raise ValueError(table)
        stamp = datetime.fromisoformat(data["clock"])
        if stamp.utcoffset() is None:
            raise ValueError("clock exige fuso UTC")
        data["clock"] = stamp.astimezone(timezone.utc).isoformat()
        for key, minimum, maximum in [("interval_seconds",1,3600),("window_days",0,365),("dedupe_days",1,365),("delay_ms",0,5000)]:
            data["config"][key] = integer(data["config"][key], key, minimum)
            if data["config"][key] > maximum:
                raise ValueError(key)
        for key in ("scheduler_enabled", "include_overdue", "block_open_orders"):
            if not isinstance(data["config"][key], bool):
                raise ValueError(key)
        for u in data["users"].values():
            if not isinstance(u["perfis"], list) or not isinstance(u["permissoes"], list) or any(p not in PERMISSIONS for p in u["permissoes"]):
                raise ValueError("usuário")
            for key in ("nome", "email", "ativo"):
                u[key]
        for t in data["tipos"].values():
            for key in ("nome", "ativo", "deletado"):
                t[key]
        for s in data["servicos"].values():
            for key in ("nome", "descricao", "status", "deletado", "created_at", "usuario_solicitante_id"):
                s[key]
            if s["tipo_servico_id"] not in data["tipos"] or any(a not in data["ativos"] for a in s["ativos"]):
                raise ValueError("vínculos de serviço")
            s["periodicidade"] = integer(s["periodicidade"], "Periodicidade")
            parse_date(s["data_inicio"], optional=False)
            parse_date(s.get("data_ultima_realizacao"))
            next_date(s)
        for o in data["ordens"].values():
            for key in ("descricao", "status", "deletado", "usuario_solicitante_id", "custo"):
                o[key]
            if o["servico_id"] not in data["servicos"] or o["prestador_id"] not in data["prestadores"]:
                raise ValueError("vínculos de OS")
            for key in ("data_abertura", "data_prevista"):
                parse_date(o[key], optional=False)
            parse_date(o.get("data_conclusao"))
        if not isinstance(data["faults"], dict):
            raise ValueError("faults")
    except (KeyError, TypeError, ValueError) as error:
        raise DomainError(f"Massa inválida: confira estrutura, datas e vínculos ({error}).")
