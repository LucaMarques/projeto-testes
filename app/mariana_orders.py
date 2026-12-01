"""Regras de ordens de serviço utilizadas pela aplicação integrada."""
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from uuid import uuid4

from .domain import DomainError, order_view, parse_date, record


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


