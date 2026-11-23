# # UC002 - Consultar e ordenar serviços
# 
# Objetivo: Permitir consultar os serviços e ordenar todo o conjunto elegível antes da paginação.
# 
# Requisitos:
# 
# - RF002 - Consultar serviços
# - RF003 - Ordenar serviços
# 
# Ator:
# 
# - Usuário autenticado com SERVICO_LISTAR.
# 
# Preparação: Quatro serviços existentes não excluídos, sem busca ou filtros. Configurar duas linhas por página apenas para esta massa. R01 = Delta, tipo Corretiva, 30 dias, Ativo, início 01/11/2026; R02 = Alfa, Preventiva, 0 dias, Inativo, início 04/11/2026; R03 = Charlie, Preventiva, 7 dias, Ativo, início 02/11/2026; R04 = Bravo, Corretiva, 14 dias, Inativo, início 03/11/2026. R01 tem A01 vinculado, R02 não tem ativos; preparar vínculos conhecidos para os demais. R05 é excluído. Cada alternativa usa a mesma base independente.
#

# Infraestrutura e preparação compartilhadas pelos fluxos abaixo.
import pytest
from selenium.webdriver.common.by import By
from functional_tests.support import business_state, assert_no_internal_error

pytestmark = pytest.mark.luca


@pytest.fixture
def consulta(ui, lab):
    lab.reset("luca_ordenacao")
    ui.open()
    ui.page_size(2)
    return ui


# ## 🟢 [FP] - FLUXO PRINCIPAL
# 
# 1. O ator seleciona Serviços no menu e acessa `/servicos`.
# 
# 2. O sistema disponibiliza a consulta para o usuário autorizado e apresenta os serviços não excluídos.
# 
# 3. O ator observa nome, tipo, periodicidade em dias e ativos vinculados, além das colunas de ordenação Nome, Tipo de serviço, Periodicidade, Status e Data de início. Vínculo vazio não é preenchido com dados fictícios.
# 
# 4. Sem ordenação anterior selecionada, o ator observa Nome crescente e sua indicação visual. Na primeira página encontra R02 e R04; na segunda, R03 e R01. R05 não aparece.
# 
# 5. O ator consulta novamente depois de uma atualização previamente preparada de R03 para 21 dias.
# 
# 6. O sistema exibe 21, o valor da resposta mais recente, em vez dos 7 anteriores. A alteração da massa é preparação; o caso não executa edição. Para as alternativas de ordenação, restaurar R03 a 7 dias. [A1] [A2] [A3] [A4]
#

@pytest.mark.cenario("UC002", "FP")
def test_consulta_colunas_paginacao_e_resposta_atual(consulta, lab):
    ui = consulta
    assert ui.ids() == ["R02", "R04"]
    assert ui.driver.find_element(By.CSS_SELECTOR, 'th[aria-sort="ascending"] button').get_attribute("data-key") == "nome"
    cells = [c.text for c in ui.row("R02").find_elements(By.TAG_NAME, "td")]
    assert cells[:6] == ["Alfa\nR02", "Preventiva", "0 dias", "—", "Inativo", "04/11/2026"]
    ui.next_page()
    assert ui.ids() == ["R03", "R01"]
    assert "Motor" in ui.row("R01").text and "30 dias" in ui.row("R01").text
    assert "7 dias" in ui.row("R03").text
    lab.prepare(lambda d: d["servicos"]["R03"].update(periodicidade=21))
    ui.list_action(lambda: ui.click('[data-action="reload"]'))
    assert "21 dias" in ui.row("R03").text
    assert "7 dias" not in ui.row("R03").text


# ## 🟠 [A1] - ALTERNAR COLUNA E SENTIDO EM TODO O CONJUNTO
# 
# 1. O ator seleciona cada coluna permitida, escolhe crescente e depois decrescente, e percorre todas as páginas.
# 
# 2. O sistema identifica a coluna e o sentido escolhidos e ordena o conjunto antes de selecionar a página. Clicar novamente no título da coluna alterna o sentido.
# 
# 3. Por Nome, crescente produz R02, R04, R03, R01; decrescente produz R01, R03, R04, R02. Por Periodicidade, crescente produz R02, R03, R04, R01; decrescente produz R01, R04, R03, R02. Por Data de início, crescente produz R01, R03, R04, R02; decrescente produz R02, R04, R03, R01. Em cada sequência, os dois primeiros ficam na página 1 e os dois últimos na página 2.
# 
# 4. Por Tipo de serviço, crescente agrupa primeiro Corretiva {R01,R04} e depois Preventiva {R02,R03}; decrescente inverte os grupos. Por Status, os dois Ativos ficam juntos e os dois Inativos ficam juntos; inverter o sentido inverte a posição dos grupos. A revisão não define a precedência inicial dos rótulos de status nem desempates dentro de tipos/status iguais, portanto não se exige uma ordem entre os membros de cada grupo.
# 
# 5. As datas de criação preparadas são 04/10 para R01, 01/10 para R02, 02/10 para R03 e 03/10 para R04. Ordenar por criação daria uma sequência diferente da esperada para início. Nenhum ID desaparece ou se repete ao percorrer páginas de um conjunto estável.
#

@pytest.mark.cenario("UC002", "A1")
@pytest.mark.parametrize("column,expected", [
    ("nome", ["R02", "R04", "R03", "R01"]),
    ("periodicidade", ["R02", "R03", "R04", "R01"]),
    ("data_inicio", ["R01", "R03", "R04", "R02"]),
])
def test_ordenacao_antes_da_paginacao_nos_dois_sentidos(consulta, column, expected):
    ui = consulta
    ui.sort(column, "asc")
    assert ui.ids() == expected[:2]
    assert ui.all_ids() == expected
    ui.sort(column, "desc")
    assert ui.ids() == expected[::-1][:2]
    assert ui.all_ids() == expected[::-1]


@pytest.mark.cenario("UC002", "A1")
@pytest.mark.parametrize("column", ["tipo_servico", "status"])
def test_agrupamento_sem_impor_desempate(consulta, column):
    ui = consulta
    ui.sort(column, "asc")
    ascending = ui.all_ids()
    groups = [{"R01", "R04"}, {"R02", "R03"}] if column == "tipo_servico" else [{"R01", "R03"}, {"R02", "R04"}]
    assert {frozenset(ascending[:2]), frozenset(ascending[2:])} == {frozenset(g) for g in groups}
    if column == "tipo_servico":
        assert set(ascending[:2]) == groups[0]
    ui.sort(column, "desc")
    descending = ui.all_ids()
    assert set(descending[:2]) == set(ascending[2:])
    assert set(descending[2:]) == set(ascending[:2])
    assert len(set(descending)) == 4


# ## 🟠 [A2] - CONSULTAR SEM REGISTROS
# 
# 1. Em uma base preparada contendo somente R05 excluído, o ator solicita a consulta.
# 
# 2. O sistema indica lista vazia, sem inventar linhas. A resposta é uma consulta bem-sucedida sem serviços elegíveis.
#

@pytest.mark.cenario("UC002", "A2")
def test_consulta_vazia_nao_inventa_linhas(consulta, lab):
    lab.prepare(lambda d: d.update(servicos={"R05": d["servicos"]["R05"]}))
    consulta.open()
    assert consulta.ids() == []
    assert "Nenhum serviço" in consulta.text("#list-content .empty")


# ## 🟠 [A3] - FALHA DE CONSULTA
# 
# 1. Com linhas de uma consulta anterior visíveis, o ator consulta novamente e o ambiente provoca falha.
# 
# 2. O sistema apresenta erro, sem expor detalhes internos e sem converter a falha em lista vazia. Os dados anteriores não são apresentados como resposta atual confirmada.
#

@pytest.mark.cenario("UC002", "A3")
def test_falha_na_consulta_nao_reutiliza_resultado(consulta, lab):
    before = business_state(lab.state())
    lab.fault("servicos.listar")
    consulta.list_action(lambda: consulta.click('[data-action="reload"]'), error=True)
    assert_no_internal_error(consulta.text("#list-content .error"))
    assert not consulta.driver.find_elements(By.CSS_SELECTOR, "#list-content tbody tr, #list-content .empty")
    assert business_state(lab.state()) == before


# ## 🟠 [A4] - USAR A CONSULTA SEM PAGINAÇÃO OU SOLICITAR ORDENAÇÃO INVÁLIDA
# 
# 1. Em uma consulta técnica independente à rota de listagem sem paginação, o sistema retorna os serviços não excluídos e os valores atuais, sem alterar os registros. A listagem paginada é a usada para conferir os sentidos e páginas de [A1].
# 
# 2. Em requisições preparadas à consulta paginada, o ator informa coluna de ordenação não permitida ou sentido diferente de crescente/decrescente.
# 
# 3. O sistema rejeita o parâmetro inválido, sem apresentar dados como se o parâmetro tivesse sido aplicado. A rota e o nome técnico do campo de data estão mapeados em `docs/rotas.md`.
#

@pytest.mark.cenario("UC002", "A4")
def test_consulta_tecnica_sem_paginacao(consulta, lab):
    before = business_state(lab.state())
    response = consulta.request("/api/v1/servicos/")
    assert response["status"] == 200
    assert {r["id"]: r["periodicidade"] for r in response["json"]} == {"R01":30,"R02":0,"R03":7,"R04":14}
    assert business_state(lab.state()) == before


@pytest.mark.cenario("UC002", "A4")
@pytest.mark.parametrize("query", ["order_by=coluna_invalida", "order_dir=diagonal"])
def test_rejeitar_parametro_de_ordenacao(consulta, lab, query):
    before = business_state(lab.state())
    response = consulta.request("/api/v1/servicos/paginacao?"+query)
    assert response["status"] == 400
    assert "items" not in response["json"]
    assert_no_internal_error(response["body"])
    assert business_state(lab.state()) == before


# ## 🟣 [RN1] - DADOS DA CONSULTA E ORDENAÇÃO
# 
# Listar somente serviços não excluídos, usando a resposta mais recente. Ordenação inicial por nome crescente. As cinco colunas permitidas devem funcionar nos dois sentidos sobre o conjunto completo antes da paginação. Data de início não representa instante de criação. Busca e filtragem ficam no UC003; conferência dos detalhes fica no UC004; negativas de acesso ficam no UC007.
#
