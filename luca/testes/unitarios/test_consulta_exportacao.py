"""UC002 a UC006: consulta, detalhe e conteúdo exportado sem HTTP ou navegador."""
import csv
from copy import deepcopy
from io import BytesIO, StringIO

import pytest
from pypdf import PdfReader

from app.domain import DomainError, query, service_view
from app.exports import csv_bytes, pdf_bytes, service_fields
from app.seeds import seed

pytestmark = pytest.mark.luca


@pytest.fixture
def dados():
    return seed("luca_exportacao")


@pytest.mark.parametrize(("params", "esperados"), [
    ({"busca": "  LfA  "}, ["E02"]),
    ({"busca": "Removido"}, []),
    ({"status": "Inativo"}, ["E05"]),
    ({"periodicidade": "14"}, ["E06"]),
    ({"tipo_servico_id": "ausente"}, []),
    ({"periodicidade": "7", "status": "Ativo", "ativo_id": "A01"}, ["E04", "E01"]),
    ({"data_inicio_inicio": "2026-11-03", "data_inicio_fim": "2026-11-04",
      "periodicidade": "7", "status": "Ativo"}, ["E04", "E03"]),
    ({"data_ultima_realizacao_inicio": "2026-11-05", "data_ultima_realizacao_fim": "2026-11-05",
      "status": "Ativo", "periodicidade": "7"}, ["E02"]),
    ({"status": "Ativo", "periodicidade": "7", "order_by": "nome", "order_dir": "desc"},
     ["E01", "E03", "E04", "E02"]),
])
def test_consulta_retorna_apenas_ids_esperados_na_ordem(dados, params, esperados):
    assert [r["id"] for r in query(dados, "servicos", params)] == esperados


@pytest.mark.parametrize("params", [
    {"data_inicio_inicio": "2026-11-02", "data_inicio_fim": "2026-11-01"},
    {"data_ultima_realizacao_inicio": "2026-02-30"},
    {"order_by": "senha"}, {"order_dir": "lateral"}, {"periodicidade": "abc"},
])
def test_consulta_recusa_parametros_invalidos(dados, params):
    with pytest.raises(DomainError):
        query(dados, "servicos", params)


def test_detalhe_nao_expoe_ativos_removidos_nem_referencias_mutaveis(dados):
    row = dados["servicos"]["E02"]
    row["ativos"] = ["A01", "A02", "ausente"]
    dados["ativos"]["A01"]["deletado"] = True
    antes = deepcopy(dados)
    detalhe = service_view(dados, row)
    assert [a["id"] for a in detalhe["ativos_detalhes"]] == ["A02"]
    assert detalhe["proxima_execucao"] == "2026-11-12"
    detalhe["ativos"].clear()
    detalhe["ativos_detalhes"][0]["nome"] = "Alterado"
    assert dados == antes


def test_campos_de_exportacao_respeitam_pontual_e_ausencia_de_dados(dados):
    row = service_view(dados, dados["servicos"]["E03"] | {"periodicidade": 0})
    individual = service_fields(row, individual=True)
    assert individual["Periodicidade"] == "Não recorrente"
    assert individual["Última realização"] == "Não informado"
    assert individual["Próxima execução"] == "Não se aplica"
    assert individual["Data de início"] == "03/11/2026"
    assert individual["Ativos"] == "Nenhum ativo associado"
    assert service_fields(row)["Periodicidade"] == "0 dias"


def test_csv_preserva_delimitador_aspas_acentos_e_ordem():
    linhas = [{"Nome": 'Inspeção; "A"'}, {"Nome": "Revisão"}]
    arquivo = csv_bytes(linhas)
    assert arquivo.startswith(b"\xef\xbb\xbf")
    leitor = csv.DictReader(StringIO(arquivo.decode("utf-8-sig")), delimiter=";")
    assert list(leitor) == linhas


def test_pdf_preserva_texto_literal_e_todos_os_registros_entre_paginas():
    secoes = [(f"Registro {i}", {"Nome": f"Motor <{i}> & revisão"}) for i in range(60)]
    leitor = PdfReader(BytesIO(pdf_bytes("Serviços", secoes)))
    assert len(leitor.pages) > 1
    texto = " ".join(p.extract_text() for p in leitor.pages)
    for i in range(60):
        assert f"Motor <{i}> & revisão" in texto


@pytest.mark.parametrize(("campo", "ids_crescentes"), [
    ("nome", ["E02", "E01"]), ("data_inicio", ["E01", "E02"]),
    ("periodicidade", ["E02", "E01"]), ("status", ["E02", "E01"]),
    ("tipo_servico", ["E02", "E01"]),
])
@pytest.mark.parametrize("direcao", ["asc", "desc"])
def test_ordenacao_considera_valor_da_coluna(dados, campo, ids_crescentes, direcao):
    dados["servicos"] = {id: dados["servicos"][id] for id in ("E01", "E02")}
    dados["tipos"]["T-Z"] = {"nome": "Zeladoria"}
    dados["servicos"]["E01"].update(periodicidade=10, status="Inativo", tipo_servico_id="T-Z")
    dados["servicos"]["E02"]["periodicidade"] = 2
    esperado = ids_crescentes if direcao == "asc" else list(reversed(ids_crescentes))
    linhas = query(dados, "servicos", {"order_by": campo, "order_dir": direcao})
    assert [r["id"] for r in linhas] == esperado
