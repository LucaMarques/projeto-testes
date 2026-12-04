"""Regras de manutenção de serviços — módulo de Luca."""
from copy import deepcopy
from uuid import uuid4

from .domain import DomainError, integer, next_date, parse_date, record, service_view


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


def remove_service(data, id):
    row = record(data, "servicos", id)
    if any(order["servico_id"] == id for order in data["ordens"].values()):
        raise DomainError("Existe Ordem de Serviço vinculada; a exclusão está bloqueada.", 409)
    row["deletado"] = True
    return {"ok": True}
