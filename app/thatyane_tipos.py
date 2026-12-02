"""Regras de manutenção de tipos de serviço — módulo de Thatyane."""
from copy import deepcopy
import unicodedata
from uuid import uuid4

from .domain import DomainError, record


def _normalize_name(text):
    collapsed = "".join(
        ch for ch in unicodedata.normalize("NFD", str(text).strip())
        if unicodedata.category(ch) != "Mn"
    )
    return collapsed.casefold()


def type_view(row):
    item = deepcopy(row)
    item.setdefault("descricao", "")
    item.setdefault("created_at", "2026-10-20T12:00:00+00:00")
    item["status"] = "Ativo" if item.get("ativo") else "Inativo"
    return item


def save_type(data, payload, id=None):
    old = deepcopy(record(data, "tipos", id)) if id else {}
    row = deepcopy(old)

    for field, label, msg in [
        ("nome", "Nome", "Nome é obrigatório."),
        ("descricao", "Descrição", "Descrição é obrigatória."),
    ]:
        value = payload.get(field)
        if not isinstance(value, str):
            raise DomainError(msg)
        if id:
            value = value.strip()
        if not value:
            raise DomainError(msg)
        row[field] = value

    candidate_norm = _normalize_name(row["nome"])
    for existing in data["tipos"].values():
        if existing.get("deletado") or existing["id"] == id:
            continue
        if existing["nome"] == row["nome"] or (
            candidate_norm and _normalize_name(existing["nome"]) == candidate_norm
        ):
            raise DomainError("Já existe um tipo de serviço com esse nome.")

    if not id:
        row.update(
            id=str(uuid4()),
            ativo=True,
            deletado=False,
            created_at=data["clock"],
        )

    data["tipos"][row["id"]] = row
    return type_view(row)


def type_fields(row):
    return {"Nome": row["nome"], "Descrição": row["descricao"]}


def query_types(data, params):
    rows = [type_view(t) for t in data["tipos"].values() if not t.get("deletado")]
    term = params.get("busca", "").strip().casefold()
    if term:
        rows = [
            r for r in rows
            if term in r["nome"].casefold()
            or term in r["descricao"].casefold()
            or term in r["id"].casefold()
        ]
    sort = params.get("order_by", "nome")
    direction = params.get("order_dir", "asc")
    if sort not in ("nome", "descricao") or direction not in ("asc", "desc"):
        raise DomainError("Ordenação inválida.")
    rows.sort(key=lambda r: (r[sort].casefold(), r["id"]), reverse=(direction == "desc"))
    return rows


def set_type_status(data, id, payload):
    row = record(data, "tipos", id)
    if "ativo" in payload:
        if not isinstance(payload["ativo"], bool):
            raise DomainError("Status inválido.")
        row["ativo"] = payload["ativo"]
    elif "status" in payload:
        if payload["status"] not in ("Ativo", "Inativo"):
            raise DomainError("Status inválido.")
        row["ativo"] = payload["status"] == "Ativo"
    else:
        raise DomainError("Informe o novo status.")
    return type_view(row)


def remove_type(data, id):
    row = record(data, "tipos", id)
    if any(
        s.get("tipo_servico_id") == id and not s.get("deletado")
        for s in data["servicos"].values()
    ):
        raise DomainError(
            "Não é possível remover este tipo de serviço pois existem serviços associados.",
            409,
        )
    row["deletado"] = True
    return {"ok": True}
