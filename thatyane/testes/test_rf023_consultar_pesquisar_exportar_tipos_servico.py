# UC002 — Consultar, Pesquisar, Ordenar, Paginar e Exportar Tipos de Serviço
#
# ## Objetivo
#
# Consultar os tipos de serviço e verificar busca, ordenação, paginação e
# exportação como controles de uma única consulta.
#
# ## Requisitos relacionados
#
# - US 25730 — Listagem de tipos de serviços.
# - US 25913 — Consulta de Tipos de Serviço.
# - US 26980 — Exportar Tipos de Serviço.
# - US 28369 — Pesquisar e Filtrar Tipos de Serviço.
# - Feature 25728.
#
# ## Ator
#
# Usuário autorizado a consultar Tipos de Serviço.
#
# ## Preparação e dados
#
# Existem 25 tipos não excluídos, com nomes e descrições distintos; pelo menos
# 12 correspondem ao termo “Preventiva”. Há UUID conhecido para um dos registros
# e há registros de controle fora da busca.

import re
import pytest
from selenium.webdriver.common.by import By

from functional_tests.support import assert_no_internal_error, csv_rows, pdf_text

pytestmark = pytest.mark.thatyane

KNOWN_UUID = "11111111-2222-4333-8444-555555555555"


def tipos_state(data):
    return {k: dict(v) for k, v in data["tipos"].items()}


def build_consulta_tipos(clock):
    tipos = {}
    # 12 tipos que correspondem a "Preventiva" (variando nome e descrição)
    for i in range(1, 13):
        tid = KNOWN_UUID if i == 1 else f"TP-{i:02d}"
        # Nomes e descrições com ordem propositalmente distinta para testar ordenação
        nome = f"Preventiva {chr(77 - i)} {i:02d}"
        desc = f"Rotina {chr(64 + i)} de inspeção em inversores"
        if i == 12:
            nome = "Inspeção Especializada 12"
            desc = "Cobertura Preventiva em subestações"
        tipos[tid] = dict(
            id=tid,
            nome=nome,
            descricao=desc,
            ativo=(i != 11),
            deletado=False,
            created_at=clock,
        )
    # 13 tipos fora da busca "Preventiva" (total = 25 não excluídos)
    for j in range(1, 14):
        tid = f"TC-{j:02d}"
        tipos[tid] = dict(
            id=tid,
            nome=f"Corretiva {chr(64 + j)} {j:02d}",
            descricao=f"Atendimento emergencial {20 - j:02d}",
            ativo=True,
            deletado=False,
            created_at=clock,
        )
    # Registro excluído logicamente (não deve aparecer em listagem, busca ou exportação)
    tipos["TP-DEL"] = dict(
        id="TP-DEL",
        nome="Preventiva Excluída",
        descricao="Registro excluído logicamente",
        ativo=True,
        deletado=True,
        created_at=clock,
    )
    return tipos


@pytest.fixture
def consulta(ui, lab):
    lab.reset("vazio")
    lab.prepare(lambda d: d["tipos"].__setitem__("T01", d["tipos"]["T01"]) or d.update(tipos=build_consulta_tipos(d["clock"])))
    ui.driver.get(ui.base_url + "/tipos-servico")
    ui.wait_list()
    return ui


# ## [FP] — Fluxo principal
#
# 1. O ator acessa a lista de Tipos de Serviço.
#
# 2. O sistema apresenta Nome, Descrição, Status e Ações, ordenados por Nome
#    crescente, com dez itens por página e o indicador da paginação.
#
# 3. O ator busca “Preventiva” e aplica a consulta.
#
# 4. O sistema retorna à primeira página e apresenta somente os tipos
#    correspondentes ao termo.
#
# 5. O ator ordena o resultado por Descrição e alterna a direção.
#
# 6. O sistema ordena todos os resultados filtrados antes de dividi-los em páginas.
#
# 7. O ator navega para a segunda página e altera a quantidade para 20 itens.
#
# 8. O sistema retorna à primeira página, preservando busca e ordenação.
#
# 9. O ator exporta a consulta em PDF e CSV.
#
# 10. O sistema gera cada arquivo com todos os resultados filtrados e ordenados,
#     inclusive os que não estavam na página visível.

@pytest.mark.cenario("UC002", "FP")
def test_consultar_buscar_ordenar_paginar_e_exportar_tipos(consulta, lab):
    before = tipos_state(lab.state())
    headers = [th.text.strip().replace(" ↑", "").replace(" ↓", "").replace(" ↕", "")
               for th in consulta.driver.find_elements(By.CSS_SELECTOR, "#list-content thead th")]
    assert headers == ["Nome", "Descrição", "Status", "Ações"]
    assert "25 registros" in consulta.text('[data-testid="total-registros"]')
    assert "Página 1 de 3" in consulta.text(".pagination")
    assert len(consulta.ids()) == 10

    todos_ordenados_nome = sorted(
        [t for t in before.values() if not t["deletado"]],
        key=lambda t: (t["nome"].casefold(), t["id"]),
    )
    assert consulta.ids() == [t["id"] for t in todos_ordenados_nome[:10]]

    # Navega para página 2 antes da busca para garantir retorno à página 1
    consulta.next_page()
    assert "Página 2 de 3" in consulta.text(".pagination")

    consulta.search("Preventiva")
    assert "Página 1 de 2" in consulta.text(".pagination")
    assert "12 registros" in consulta.text('[data-testid="total-registros"]')
    filtrados = [
        t for t in before.values()
        if not t["deletado"] and ("preventiva" in t["nome"].casefold() or "preventiva" in t["descricao"].casefold())
    ]
    assert len(filtrados) == 12

    # Ordena por Descrição crescente e decrescente sobre os 12 filtrados
    consulta.sort("descricao", "asc")
    desc_asc = sorted(filtrados, key=lambda t: (t["descricao"].casefold(), t["id"]))
    assert consulta.ids() == [t["id"] for t in desc_asc[:10]]

    consulta.sort("descricao", "desc")
    desc_desc = sorted(filtrados, key=lambda t: (t["descricao"].casefold(), t["id"]), reverse=True)
    assert consulta.ids() == [t["id"] for t in desc_desc[:10]]

    # Na página 2, exporta CSV e PDF (deve exportar todos os 12, não apenas os 2 da página 2)
    consulta.next_page()
    assert "Página 2 de 2" in consulta.text(".pagination")
    assert consulta.ids() == [t["id"] for t in desc_desc[10:]]

    csv_path = consulta.download("csv")
    assert ";" in csv_path.read_text(encoding="utf-8-sig").splitlines()[0]
    rows = csv_rows(csv_path)
    assert rows == [{"Nome": t["nome"], "Descrição": t["descricao"]} for t in desc_desc]

    pdf_path = consulta.download("pdf")
    pdf_content = pdf_text(pdf_path)
    blocks = re.split(r"Registro\s+\d+", pdf_content)[1:]
    assert len(blocks) == 12
    for block, t in zip(blocks, desc_desc):
        flat = " ".join(block.split())
        assert f"Nome: {t['nome']}" in flat
        assert f"Descrição: {t['descricao']}" in flat
    assert "Preventiva Excluída" not in pdf_content
    assert "Corretiva A 01" not in pdf_content

    # Altera para 20 por página estando na página 2 -> volta para página 1 preservando busca e ordenação
    consulta.page_size(20)
    assert "Página 1 de 1" in consulta.text(".pagination")
    assert consulta.ids() == [t["id"] for t in desc_desc]
    assert tipos_state(lab.state()) == before


# ## [A1] — Busca por campos e sem correspondência
#
# Ponto de origem: FP.3.
#
# 1. O ator busca trecho de Nome, trecho de Descrição ou UUID conhecido.
#
# 2. O sistema considera correspondência parcial sem diferenciar caixa; embora o
#    texto da tela cite Nome e Descrição, a API também pesquisa o ID.
#
# 3. Para termo inexistente, o sistema apresenta “Nenhum tipo de serviço
#    encontrado.” sem confundir a condição com falha de carregamento.

@pytest.mark.cenario("UC002", "A1")
@pytest.mark.parametrize("termo,esperado_id", [
    ("especializada", "TP-12"),
    ("subestações", "TP-12"),
    (KNOWN_UUID[:13], KNOWN_UUID),
])
def test_busca_parcial_por_nome_descricao_ou_uuid(consulta, termo, esperado_id):
    consulta.search(termo)
    assert esperado_id in consulta.ids()
    assert "TP-DEL" not in consulta.ids()


@pytest.mark.cenario("UC002", "A1")
def test_busca_sem_correspondencia_exibe_mensagem_vazia_sem_erro(consulta):
    consulta.search("TermoInexistenteXYZ")
    assert consulta.ids() == []
    assert "Nenhum tipo de serviço encontrado." in consulta.text("#list-content .empty")
    assert not consulta.driver.find_elements(By.CSS_SELECTOR, "#list-content .error")


# ## [A2] — Limpar ou normalizar a busca
#
# Ponto de origem: FP.3.
#
# 1. O ator informa termo com espaços externos, somente espaços ou limpa o campo.
#
# 2. O sistema desconsidera espaços externos; termo vazio remove a restrição e
#    reapresenta os registros disponíveis na primeira página.

@pytest.mark.cenario("UC002", "A2")
def test_espacos_externos_e_limpeza_da_busca_restauram_lista(consulta):
    consulta.search("  subestações  ")
    assert consulta.ids() == ["TP-12"]

    consulta.search("   ")
    assert "25 registros" in consulta.text('[data-testid="total-registros"]')
    assert "Página 1 de 3" in consulta.text(".pagination")

    consulta.search("Preventiva")
    assert "12 registros" in consulta.text('[data-testid="total-registros"]')
    consulta.fill("#busca", "")
    consulta.list_action(lambda: consulta.click('#search-form button[type=submit]'))
    assert "25 registros" in consulta.text('[data-testid="total-registros"]')
    assert "Página 1 de 3" in consulta.text(".pagination")


# ## [A3] — Limites da paginação
#
# Ponto de origem: FP.7.
#
# 1. O ator consulta menos registros que o tamanho de página ou navega até os
#    limites inicial e final.
#
# 2. O sistema mostra somente registros existentes e desabilita anterior ou
#    próximo no limite adequado.
#
# 3. Os tamanhos disponíveis são 10, 20, 30 e 40; alterá-los retorna à primeira
#    página, mantendo a consulta.

@pytest.mark.cenario("UC002", "A3")
def test_limites_de_paginacao_e_opcoes_de_tamanho(consulta):
    opcoes = [o.get_attribute("value") for o in consulta.driver.find_elements(By.CSS_SELECTOR, "#page-size option")]
    assert opcoes == ["10", "20", "30", "40"]

    prev_btn = consulta.driver.find_element(By.CSS_SELECTOR, '.pagination button[data-action="page"]:first-of-type')
    next_btn = consulta.driver.find_element(By.CSS_SELECTOR, '.pagination button[data-action="page"]:last-of-type')
    assert not prev_btn.is_enabled()
    assert next_btn.is_enabled()

    consulta.next_page()
    consulta.next_page()
    assert "Página 3 de 3" in consulta.text(".pagination")
    assert len(consulta.ids()) == 5
    prev_btn = consulta.driver.find_element(By.CSS_SELECTOR, '.pagination button[data-action="page"]:first-of-type')
    next_btn = consulta.driver.find_element(By.CSS_SELECTOR, '.pagination button[data-action="page"]:last-of-type')
    assert prev_btn.is_enabled()
    assert not next_btn.is_enabled()

    consulta.page_size(30)
    assert "Página 1 de 1" in consulta.text(".pagination")
    assert len(consulta.ids()) == 25
    prev_btn = consulta.driver.find_element(By.CSS_SELECTOR, '.pagination button[data-action="page"]:first-of-type')
    next_btn = consulta.driver.find_element(By.CSS_SELECTOR, '.pagination button[data-action="page"]:last-of-type')
    assert not prev_btn.is_enabled()
    assert not next_btn.is_enabled()


# ## [A4] — Falha de consulta, ordenação ou exportação
#
# Ponto de origem: FP.5 ou FP.9.
#
# 1. A consulta falha, recebe diretamente ordenação inválida, ou a geração do
#    arquivo falha.
#
# 2. O sistema apresenta erro, não lista vazia nem sucesso; formato diferente de
#    PDF ou CSV não gera arquivo.

@pytest.mark.cenario("UC002", "A4")
def test_falha_consulta_ordenacao_invalida_e_erro_exportacao(consulta, lab):
    before = tipos_state(lab.state())

    lab.fault("tipos.listar")
    consulta.search("Preventiva", error=True)
    error_text = consulta.text("#list-content .error")
    assert_no_internal_error(error_text)
    assert not consulta.driver.find_elements(By.CSS_SELECTOR, "#list-content .empty")

    invalid_sort = consulta.request("/api/v1/tipos_servico/paginacao?order_by=invalido")
    assert invalid_sort["status"] == 400
    assert "Ordenação" in invalid_sort["json"]["error"]

    # Recarrega a lista válida e provoca falha na exportação
    consulta.driver.get(consulta.base_url + "/tipos-servico")
    consulta.wait_list()
    lab.fault("tipos.exportar")
    consulta.download("pdf", error=True)
    assert_no_internal_error(consulta.text('#notice[data-error="true"]'))

    invalid_format = consulta.request("/api/v1/tipos_servico/exportar/xlsx")
    assert invalid_format["status"] == 400
    assert "Formato" in invalid_format["json"]["error"]
    assert list(consulta.downloads.iterdir()) == []
    assert tipos_state(lab.state()) == before
