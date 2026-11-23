"""Business rules adapted from BVapp and the scenarios; no database or external workers."""
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from threading import Event, RLock, Thread
from time import monotonic
from uuid import uuid4

from .seeds import seed


class DomainError(Exception):
    def __init__(self, message, status=400):
        self.message, self.status = message, status
        super().__init__(message)


def parse_date(value, label="Data", optional=True):
    if value in (None, "") and optional:
        return None
    try:
        return date.fromisoformat(str(value)).isoformat()
    except (ValueError, TypeError):
        raise DomainError(f"{label}: informe uma data válida.")


def integer(value, label, minimum=0):
    if isinstance(value, bool):
        raise DomainError(f"{label}: informe um inteiro maior ou igual a {minimum}.")
    try:
        n = Decimal(str(value))
        if not n.is_finite() or n != n.to_integral_value() or n < minimum:
            raise ValueError()
        return int(n)
    except (ValueError, InvalidOperation):
        raise DomainError(f"{label}: informe um inteiro maior ou igual a {minimum}.")


def record(data, table, id):
    row = data[table].get(str(id))
    if not row or row.get("deletado"):
        raise DomainError("Registro não encontrado.", 404)
    return row


def next_date(service):
    if not service["periodicidade"]:
        return None
    base = service.get("data_ultima_realizacao") or service.get("data_inicio")
    if not base:
        return None
    try:
        return (date.fromisoformat(base) + timedelta(days=service["periodicidade"])).isoformat()
    except (ValueError, OverflowError):
        raise DomainError("Periodicidade excede o intervalo de datas suportado.")


def assets_for(data, service):
    return [deepcopy(data["ativos"][id]) for id in service["ativos"]
            if id in data["ativos"] and not data["ativos"][id].get("deletado")]


def service_view(data, service):
    return deepcopy(service) | {
        "tipo_servico": data["tipos"].get(service["tipo_servico_id"], {}).get("nome", "Não informado"),
        "proxima_execucao": next_date(service), "ativos_detalhes": assets_for(data, service),
    }


def order_view(data, order):
    service = data["servicos"].get(order["servico_id"], {})
    return deepcopy(order) | {
        "servico_nome": service.get("nome", "Serviço indisponível"),
        "periodicidade": service.get("periodicidade", 0),
        "prestador": deepcopy(data["prestadores"].get(order["prestador_id"], {})),
        "solicitante": {k: data["users"].get(order["usuario_solicitante_id"], {}).get(k)
                        for k in ("id", "nome", "email")},
    }


def account_view(data, order_id):
    accounts = [a for a in data["contas"].values() if a["ordem_id"] == order_id
                and not a.get("deletado") and a.get("status") != "Cancelada"]
    if not accounts:
        return None
    account = deepcopy(accounts[0])
    payments = [deepcopy(p) for p in data["pagamentos"].values()
                if p["conta_id"] == account["id"] and not p.get("deletado")]
    payments.sort(key=lambda p: (p["vencimento"], p["parcela"]))
    return account | {"pagamentos": payments, "parcelas_total": len(payments),
                      "parcelas_pagas": sum(p["status"] == "Pago" for p in payments)}


def save_service(data, payload, user_id, id=None):
    old = deepcopy(record(data, "servicos", id)) if id else {}
    row = deepcopy(old)
    for field, label in [("nome", "Nome"), ("descricao", "Descrição")]:
        if not id or field in payload:
            value = payload.get(field)
            if not isinstance(value, str) or not value.strip():
                raise DomainError(f"{label} é obrigatório.")
            row[field] = value.strip()
    if len(row["nome"]) > 150:
        raise DomainError("Nome deve ter até 150 caracteres.")
    if any(s["nome"] == row["nome"] and not s["deletado"] and s["id"] != id for s in data["servicos"].values()):
        raise DomainError("Já existe um serviço com esse nome.")
    if not id or "tipo_servico_id" in payload:
        type_id = payload.get("tipo_servico_id")
        type_row = data["tipos"].get(str(type_id))
        if not type_row or type_row.get("deletado") or not type_row.get("ativo"):
            raise DomainError("Tipo de serviço deve existir e estar ativo.")
        row["tipo_servico_id"] = str(type_id)
    if not id or "periodicidade" in payload:
        row["periodicidade"] = integer(payload.get("periodicidade"), "Periodicidade")
    if "recorrencia" in payload:
        if payload["recorrencia"] not in ("pontual", "recorrente"):
            raise DomainError("Recorrência inválida.")
        if payload["recorrencia"] == "recorrente" and row["periodicidade"] == 0:
            raise DomainError("Serviço recorrente exige periodicidade maior que zero.")
        if payload["recorrencia"] == "pontual" and row["periodicidade"] != 0:
            raise DomainError("Serviço pontual exige periodicidade zero.")
    if not id or "ativos" in payload:
        values = payload.get("ativos", [])
        if not isinstance(values, list) or any(not isinstance(v, str) for v in values) or len(set(values)) != len(values):
            raise DomainError("Ativos devem ser IDs únicos em uma lista.")
        if any(v not in data["ativos"] or data["ativos"][v].get("deletado") for v in values):
            raise DomainError("Ativo inexistente ou removido.")
        row["ativos"] = values.copy()
    if not id:
        row.update(id="S-"+uuid4().hex[:8], status="Ativo", deletado=False,
                   usuario_solicitante_id=user_id, created_at=data["clock"],
                   data_inicio=data["clock"][:10], data_ultima_realizacao=None)
    if payload.get("data_inicio") not in (None, ""):
        row["data_inicio"] = parse_date(payload["data_inicio"], "Data de início")
    if "data_ultima_realizacao" in payload:
        row["data_ultima_realizacao"] = parse_date(payload["data_ultima_realizacao"], "Última realização")
    if "status" in payload:
        if payload["status"] not in ("Ativo", "Inativo"):
            raise DomainError("Status inválido.")
        row["status"] = payload["status"]
    next_date(row)
    if id:
        changes = {key: {"anterior": old.get(key), "novo": value} for key, value in row.items() if old.get(key) != value}
        if changes:
            data["auditoria"].append(dict(servico_id=id, usuario_id=user_id, instante=data["clock"], campos=changes))
    data["servicos"][row["id"]] = row
    return service_view(data, row)


TRANSITIONS = {"Aberta": ["Em andamento", "Cancelada"], "Em andamento": ["Concluída", "Atrasada"],
               "Concluída": [], "Cancelada": [], "Atrasada": []}


def save_order(data, payload, user_id, id=None):
    row = deepcopy(record(data, "ordens", id)) if id else {}
    row.update({k: v for k, v in payload.items() if k in
                ("descricao", "servico_id", "prestador_id", "custo", "data_abertura", "data_prevista", "data_conclusao")})
    if not isinstance(row.get("descricao"), str) or len(row["descricao"].strip()) < 10:
        raise DomainError("Descrição deve conter pelo menos 10 caracteres.")
    row["descricao"] = row["descricao"].strip()
    for table, key, label in [("servicos", "servico_id", "Serviço"), ("prestadores", "prestador_id", "Prestador")]:
        linked = data[table].get(str(row.get(key)))
        if not linked or linked.get("deletado"):
            raise DomainError(f"{label} deve existir e não estar removido.")
    try:
        cost = Decimal(str(row.get("custo")))
        if not cost.is_finite() or cost <= 0:
            raise InvalidOperation()
        row["custo"] = str(cost.quantize(Decimal("0.01")))
    except InvalidOperation:
        raise DomainError("Custo deve ser numérico e maior que zero.")
    for key, label in [("data_abertura", "Abertura"), ("data_prevista", "Previsão"), ("data_conclusao", "Conclusão")]:
        row[key] = parse_date(row.get(key), label, optional=key == "data_conclusao")
    if row["data_prevista"] < row["data_abertura"] or (row["data_conclusao"] and row["data_conclusao"] < row["data_abertura"]):
        raise DomainError("Previsão e conclusão não podem ser anteriores à abertura.")
    if not id:
        today = data["clock"][:10]
        status = "Concluída" if row["data_conclusao"] else "Atrasada" if row["data_prevista"] < today else "Em andamento" if row["data_abertura"] <= today else "Aberta"
        row.update(id="OS-"+uuid4().hex[:8], status=status, created_at=data["clock"], usuario_solicitante_id=user_id, deletado=False)
    data["ordens"][row["id"]] = row
    return order_view(data, row)


def query(data, table, params):
    services = table == "servicos"
    rows = [service_view(data, row) if services else order_view(data, row)
            for row in data[table].values() if not row.get("deletado")]
    term = params.get("busca", "").strip().casefold()
    if term:
        rows = [r for r in rows if term in str(r["nome" if services else "id"]).casefold()]
    keys = ["tipo_servico_id", "status", "periodicidade"] if services else ["servico_id", "prestador_id", "status"]
    if params.get("periodicidade"):
        integer(params["periodicidade"], "Periodicidade")
    for key in keys:
        if params.get(key):
            rows = [r for r in rows if str(r[key]) == params[key]]
    if params.get("ativo_id"):
        rows = [r for r in rows if params["ativo_id"] in (r["ativos"] if services else data["servicos"].get(r["servico_id"], {}).get("ativos", []))]
    dates = ["data_inicio", "data_ultima_realizacao"] if services else ["data_abertura", "data_prevista"]
    for key in dates:
        start = parse_date(params.get(key+"_inicio"))
        end = parse_date(params.get(key+"_fim"))
        if start and end and start > end:
            label = {"data_inicio":"Início", "data_ultima_realizacao":"Última realização",
                     "data_abertura":"Abertura", "data_prevista":"Previsão"}[key]
            raise DomainError(f"{label}: a data inicial não pode ser posterior à data final.")
        if start or end:
            rows = [r for r in rows if r.get(key) and (not start or r[key] >= start) and (not end or r[key] <= end)]
    sort = params.get("order_by", "nome" if services else "id")
    direction = params.get("order_dir", "asc")
    allowed = ["nome", "tipo_servico", "periodicidade", "status", "data_inicio", "data_criacao"] if services else ["id", "data_prevista"]
    if sort not in allowed or direction not in ("asc", "desc"):
        raise DomainError("Ordenação inválida.")
    sort = "data_inicio" if sort == "data_criacao" else sort
    def sort_key(row):
        value = row.get(sort)
        if isinstance(value, str):
            value = value.casefold()
        return (value is None, value if value is not None else "", row["id"])
    rows.sort(key=sort_key, reverse=direction == "desc")
    return rows


class Store:
    def __init__(self):
        self.lock = RLock()
        self.stop = Event()
        self.data = seed("demonstracao")
        self.deadline = monotonic() + self.data["config"]["interval_seconds"]
        self.thread = None

    def reset(self, preset):
        self.data = seed(preset)
        self.deadline = monotonic() + self.data["config"]["interval_seconds"]

    def run_scheduler(self, origin="manual"):
        d = self.data
        execution = dict(id=uuid4().hex[:8], origem=origin, inicio=d["clock"],
                         observado_utc=datetime.now(timezone.utc).isoformat(), fim=None, calculos=[], criados=0, status="iniciada")
        snapshot = deepcopy(d)
        try:
            if d["faults"].get("rotina"):
                d["faults"].pop("rotina")
                snapshot["faults"].pop("rotina", None)
                raise DomainError("Falha simulada na rotina.")
            today = date.fromisoformat(d["clock"][:10])
            now = datetime.fromisoformat(d["clock"])
            recipients = [u["id"] for u in d["users"].values() if u.get("ativo") and "Gestor Técnico" in u["perfis"]]
            for service in d["servicos"].values():
                if service["deletado"] or service["status"] != "Ativo" or not service["periodicidade"]:
                    continue
                completed = sorted([o["data_conclusao"] for o in d["ordens"].values() if o["servico_id"] == service["id"]
                                    and not o["deletado"] and o["status"] == "Concluída" and o.get("data_conclusao")])
                basis = completed[-1] if completed else service.get("data_ultima_realizacao") or service["data_inicio"]
                due = (date.fromisoformat(basis) + timedelta(days=service["periodicidade"]))
                distance = (due - today).days
                calculation = dict(servico_id=service["id"], base=basis, previsao=due.isoformat(), dias=distance, resultado="fora da janela")
                execution["calculos"].append(calculation)
                if distance > d["config"]["window_days"] or (distance < 0 and not d["config"]["include_overdue"]):
                    continue
                if d["config"]["block_open_orders"] and any(o["servico_id"] == service["id"] and not o["deletado"] and o["status"] not in ("Concluída", "Cancelada") for o in d["ordens"].values()):
                    calculation["resultado"] = "OS não finalizada"
                    continue
                if any(a["servico_id"] == service["id"] and timedelta(0) <= now-datetime.fromisoformat(a["created_at"]) <= timedelta(days=d["config"]["dedupe_days"]) for a in d["alertas"].values()):
                    calculation["resultado"] = "duplicidade evitada"
                    continue
                if not recipients:
                    calculation["resultado"] = "sem gestores; envio não realizado"
                    continue
                if d["faults"].get("envio"):
                    snapshot["faults"].pop("envio", None)
                    raise DomainError("Falha simulada no envio; execução revertida.")
                id = "AL-"+uuid4().hex[:8]
                d["alertas"][id] = dict(id=id, servico_id=service["id"], titulo=service["nome"],
                    ativos=assets_for(d, service), periodicidade=service["periodicidade"], previsao=due.isoformat(),
                    created_at=d["clock"], status="ativo", severidade="critico" if distance <= 0 else "alerta",
                    destino_tipo="servico", destino_id=service["id"], destinatarios=recipients.copy(), leituras={})
                d["historico"].append(dict(alerta_id=id, servico_id=service["id"], instante=d["clock"],
                                         evento="envio", destinatarios=recipients.copy()))
                execution["criados"] += 1
                calculation["resultado"] = "enviado"
            execution["status"] = "concluída"
        except Exception as error:
            self.data = snapshot
            execution.update(status="falha", criados=0, erro=str(error) if isinstance(error, DomainError) else "Falha na rotina; dados revertidos.")
        execution["fim"] = self.data["clock"]
        execution["termino_observado_utc"] = datetime.now(timezone.utc).isoformat()
        self.data["execucoes"].append(execution)
        return execution

    def start_scheduler(self):
        if self.thread:
            return
        def loop():
            while not self.stop.wait(0.2):
                with self.lock:
                    if self.data["config"]["scheduler_enabled"] and monotonic() >= self.deadline:
                        self.run_scheduler("automática")
                        self.deadline = monotonic() + self.data["config"]["interval_seconds"]
        self.thread = Thread(target=loop, daemon=True, name="lab-alertas")
        self.thread.start()
