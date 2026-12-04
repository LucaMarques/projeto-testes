"""Regras de Gestão de Serviços em memória, sem servidor, navegador ou disco."""
from copy import deepcopy

import pytest

from app.domain import DomainError
from app.luca_services import save_service

pytestmark = pytest.mark.luca


@pytest.fixture
def dados():
    return {
        "clock": "2026-11-05T01:00:00+00:00",
        "tipos": {"T01": {"nome": "Preventiva", "ativo": True}},
        "ativos": {"A01": {"id": "A01"}, "A02": {"id": "A02", "deletado": True}},
        "servicos": {},
        "auditoria": [],
    }


@pytest.fixture
def formulario():
    return {"nome": " Inspeção ", "descricao": " Conferir motor ",
            "tipo_servico_id": "T01", "periodicidade": 7, "ativos": ["A01"]}


def test_cadastro_normaliza_texto_e_define_identidade_e_datas(dados, formulario):
    servico = save_service(dados, formulario, "G01")
    registro = dados["servicos"][servico["id"]]
    assert (registro["nome"], registro["descricao"]) == ("Inspeção", "Conferir motor")
    assert registro["usuario_solicitante_id"] == "G01"
    assert registro["created_at"] == dados["clock"]
    assert registro["status"] == "Ativo"
    assert servico["proxima_execucao"] == "2026-11-12"
    assert servico["ativos_detalhes"] == [{"id": "A01"}]


@pytest.mark.parametrize(("alteracao", "mensagem"), [
    ({"nome": "   "}, "Nome é obrigatório"),
    ({"descricao": None}, "Descrição"),
    ({"nome": "x" * 151}, "150 caracteres"),
    ({"tipo_servico_id": "ausente"}, "existir e estar ativo"),
    ({"ativos": ["A01", "A01"]}, "IDs únicos"),
    ({"ativos": ["A02"]}, "inexistente ou removido"),
    ({"periodicidade": -1}, "inteiro"),
    ({"recorrencia": "recorrente", "periodicidade": 0}, "maior que zero"),
    ({"recorrencia": "pontual", "periodicidade": 1}, "periodicidade zero"),
])
def test_cadastro_invalido_nao_grava(dados, formulario, alteracao, mensagem):
    with pytest.raises(DomainError, match=mensagem):
        save_service(dados, formulario | alteracao, "G01")
    assert dados["servicos"] == {}
    assert dados["auditoria"] == []


@pytest.mark.parametrize(("recorrencia", "dias", "proxima"), [
    ("pontual", 0, None),
    ("recorrente", 7, "2026-12-04"),
])
def test_previsao_considera_recorrencia_e_ultima_realizacao(
    dados, formulario, recorrencia, dias, proxima
):
    servico = save_service(dados, formulario | {
        "recorrencia": recorrencia, "periodicidade": dias,
        "data_ultima_realizacao": "2026-11-27",
    }, "G01")
    assert servico["proxima_execucao"] == proxima


def test_nome_duplicado_bloqueado_mas_proprio_nome_permitido(dados, formulario):
    original = save_service(dados, formulario, "G01")
    antes = deepcopy(dados)
    with pytest.raises(DomainError, match="Já existe"):
        save_service(dados, formulario | {"nome": "Inspeção"}, "G02")
    save_service(dados, {"nome": "Inspeção"}, "G02", id=original["id"])
    assert dados == antes


def test_editar_status_registra_apenas_mudanca_efetiva(dados, formulario):
    original = save_service(dados, formulario, "G01")
    for _ in range(2):
        salvo = save_service(dados, {"status": "Inativo"}, "G02", id=original["id"])
    assert salvo["status"] == "Inativo"
    assert salvo["usuario_solicitante_id"] == "G01"
    assert dados["auditoria"] == [{
        "servico_id": original["id"], "usuario_id": "G02", "instante": dados["clock"],
        "campos": {"status": {"anterior": "Ativo", "novo": "Inativo"}},
    }]
