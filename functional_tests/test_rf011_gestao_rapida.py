# UC007 - Consultar indicadores e acessar listagens pela Gestão rápida
# 
# Objetivo: Permitir que o usuário consulte as quantidades de OS por status e, ao selecionar "Ver listagem", seja direcionado
# à página específica do status escolhido.
# 
# Requisitos relacionados:
# - Indicadores e cards: CAs 23734 e 23735.
# - Autorização dos indicadores: CA 34046.
# - Redirecionamento pelo “Ver listagem”: CA 34047.
# - Indicador sem registros: CA 34048.
# - Carregamento e falha nos indicadores: CA 34049.
# - Listagens de Abertas e Em andamento: CAs 25069, 25070 e 34196.
# - Carregamento, ausência de resultados e falha em Abertas e Em andamento: CAs 34202 e 34203.
# - Listagem de Concluídas: CAs 25075, 34190 e 34191.
# - Carregamento, ausência de resultados e falha em Concluídas: CAs 34194 e 34195.
# - Listagem de Atrasadas: CAs 34183, 34184 e 34185.
# - Carregamento, ausência de resultados e falha em Atrasadas: CAs 34188 e 34189.
# 
# Ator:
# - Técnico
# 
# Autoria:
# - Mariana Farias de Brito.
# 
# Pré-condições:
# - A preparação contém exatamente 11 OS não removidas em cada status dos indicadores.
# - Existem registros removidos para conferir sua exclusão das contagens e das listagens.
# - As datas dos registros são conhecidas.
# 
# Dados planejados:
# - Data de referência: 01/11/2026, às 12:00 UTC.
# - Contagens iniciais: Abertas 11; Em andamento 11; Concluídas 11; Atrasadas 11.
#
# Infraestrutura e preparação compartilhadas pelos fluxos abaixo.
import pytest
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from functional_tests.support import assert_no_internal_error


def aguardar_texto(ui, selector, esperado):
    """Lê novamente o elemento quando a listagem troca o DOM após a navegação."""
    wait = WebDriverWait(ui.driver, 12, poll_frequency=0.1,
                         ignored_exceptions=(StaleElementReferenceException,))
    return wait.until(lambda driver: esperado in driver.find_element(By.CSS_SELECTOR, selector).text)

pytestmark = pytest.mark.mariana

STATUS = [
    ("abertas", "Aberta", "AB"),
    ("em-andamento", "Em andamento", "AN"),
    ("concluidas", "Concluída", "CO"),
    ("atrasadas", "Atrasada", "AT"),
]


@pytest.fixture
def gestao(ui, lab):
    lab.reset("mariana_indicadores")
    ui.driver.get(ui.base_url + "/ordens-servico")
    ui.wait_list()
    ui.wait_visible('#stats [data-testid="indicador-abertas"]')
    return ui


def card(ui, slug):
    return ui.wait_visible(f'#stats [data-testid="indicador-{slug}"]')


def contagem(ui, slug):
    return card(ui, slug).find_element(By.TAG_NAME, "strong").text
# 
# 
# # [FP] - FLUXO PRINCIPAL
# # ---------------------------------------------------------------
# 
# # 1. O ator acessa a Gestão de Ordens de Serviço.
# 
# # 2. O sistema apresenta quatro cards acima da listagem:
# # - Abertas: 11;
# # - Em andamento: 11;
# # - Concluídas: 11;
# # - Atrasadas: 11.
# 
# # 3. O ator aplica um filtro na listagem geral.
# 
# # 4. As quantidades dos cards permanecem gerais, sem serem limitadas pelo filtro ou pela página da listagem.
# 
# # 5. O ator seleciona "Ver listagem" no card Abertas.
# 
# # 6. O sistema direciona o ator à página específica de OS Abertas.
# 
# # 7. A página apresenta um título que identifica as OS Abertas e somente registros não removidos com status "Aberta".
# 
# # 8. O ator retorna aos indicadores e seleciona "Ver listagem" no card Em andamento.
# 
# # 9. O sistema direciona o ator à página específica de OS Em andamento.
# 
# # 10. O ator confere o título e verifica que os registros apresentados são não removidos e possuem status "Em andamento".
# 
# # 11. O ator retorna aos indicadores e seleciona "Ver listagem" no card Concluídas.
# 
# # 12. O sistema direciona o ator à página específica de OS Concluídas.
# 
# # 13. O ator confere o título e verifica que os registros apresentados são não removidos e possuem status "Concluída".
# 
# # 14. O ator retorna aos indicadores e seleciona "Ver listagem" no card Atrasadas.
# 
# # 15. O sistema direciona o ator à página específica de OS Atrasadas.
# 
# # 16. O ator confere o título e verifica que os registros apresentados são não removidos e possuem status "Atrasada".
# 
@pytest.mark.cenario("UC007", "FP")
@pytest.mark.parametrize("slug,status,prefixo", STATUS)
def test_cards_e_listagens_por_status(gestao, lab, slug, status, prefixo):
    ui = gestao
    for outro_slug, _, _ in STATUS:
        assert contagem(ui, outro_slug) == "11"
    ui.search("AB01")
    for outro_slug, _, _ in STATUS:
        assert contagem(ui, outro_slug) == "11"
    ui.click(f'#stats [data-testid="indicador-{slug}"] a')
    assert ui.driver.current_url.split("?")[0].endswith("/ordens-servico/" + slug)
    assert aguardar_texto(ui, ".page-heading h1", status)
    ids = ui.all_ids()
    esperados = {f"{prefixo}{numero:02}" for numero in range(1, 12)}
    assert set(ids) == esperados
    assert len(ids) == 11
    assert all(lab.state()["ordens"][id]["status"] == status for id in ids)
    assert all(not lab.state()["ordens"][id]["deletado"] for id in ids)

# 
# # [A1] - STATUS SEM REGISTROS
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza uma preparação em que um dos status não possui OS não removidas.
# 
# # 2. O sistema apresenta zero no card correspondente e mantém a ação "Ver listagem" disponível.
# 
# # 3. O ator acessa essa listagem.
# 
# # 4. O sistema informa: "Nenhuma Ordem de Serviço encontrada"
# 
@pytest.mark.cenario("UC007", "A1")
@pytest.mark.parametrize("slug,status,prefixo", STATUS)
def test_card_zero_abre_listagem_vazia(gestao, lab, slug, status, prefixo):
    lab.prepare(lambda dados: [ordem.update(deletado=True) for ordem in dados["ordens"].values() if ordem["status"] == status])
    gestao.driver.get(gestao.base_url + "/ordens-servico")
    gestao.wait_list()
    assert contagem(gestao, slug) == "0"
    gestao.click(f'#stats [data-testid="indicador-{slug}"] a')
    gestao.wait_list()
    assert gestao.ids() == []
    assert aguardar_texto(gestao, "#list-content", "Nenhuma Ordem de Serviço encontrada")

# 
# # [A2] - CARREGAMENTO E FALHA NOS INDICADORES
# # ---------------------------------------------------------------
# 
# # 1. Durante a consulta dos indicadores, o sistema apresenta uma indicação de carregamento.
# 
# # 2. Se ocorrer uma falha, o sistema informa que não foi possível carregar os indicadores.
# 
# # 3. O sistema não apresenta zero como se fosse uma contagem confirmada de registros.
# 
@pytest.mark.cenario("UC007", "A2")
def test_falha_indicadores_nao_mostra_contagem(gestao, lab):
    lab.fault("ordens.indicadores")
    gestao.driver.get(gestao.base_url + "/ordens-servico")
    erro = gestao.text("#stats .error")
    assert "Não foi possível carregar os indicadores" in erro
    assert_no_internal_error(erro)
    assert not gestao.driver.find_elements(By.CSS_SELECTOR, "#stats .stat")

# 
# # [A3] - CARREGAMENTO E FALHA NAS LISTAGENS
# # ---------------------------------------------------------------
# 
# # 1. Durante a consulta de uma listagem por status, o sistema apresenta uma indicação de carregamento.
# 
# # 2. Se ocorrer uma falha, o sistema informa que não foi possível carregar os registros.
# 
# # 3. O sistema diferencia a falha da ausência de resultados.
# 
@pytest.mark.cenario("UC007", "A3")
@pytest.mark.parametrize("slug,status,prefixo", STATUS)
def test_falha_listagem_por_status(gestao, lab, slug, status, prefixo):
    lab.fault("ordens.listar")
    gestao.click(f'#stats [data-testid="indicador-{slug}"] a')
    erro = gestao.text("#list-content .error")
    assert_no_internal_error(erro)
    assert "Nenhuma Ordem de Serviço encontrada" not in erro
    assert not gestao.driver.find_elements(By.CSS_SELECTOR, "#list-content tbody tr")

# 
# # [A4] - USUÁRIO SEM AUTORIZAÇÃO
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza uma sessão sem autorização para consultar as OS e tenta acessar os indicadores ou as listagens por status.
# 
# # 2. O sistema bloqueia essas consultas.
# 
# # 3. O mesmo bloqueio deve ocorrer sem autenticação.
# 
@pytest.mark.cenario("UC007", "A4")
@pytest.mark.parametrize("path", ["/api/v1/ordens_servico/indicadores", "/api/v1/ordens_servico/paginacao?status=Aberta"])
def test_indicadores_e_listagem_exigem_autorizacao(gestao, lab, path):
    lab.prepare(lambda dados: dados["users"]["G01"]["permissoes"].remove("OS_LISTAR"))
    assert gestao.request(path)["status"] == 403
    assert gestao.request("/api/session", "DELETE", {})["status"] == 200
    assert gestao.request(path)["status"] == 401

# 
# # [RN1] - CONTAGEM DOS INDICADORES
# # ---------------------------------------------------------------
# 
# # Cada card deve contar as OS não removidas do respectivo status.
# 
# # As contagens devem considerar todos os registros, independentemente da busca, dos filtros e da página da listagem geral.
# 
# 
# # [RN2] - NAVEGAÇÃO PELOS CARDS
# # ---------------------------------------------------------------
# 
# # A ação "Ver listagem" deve abrir a página específica correspondente ao status do card selecionado.
# 
# # O clique no card não aplica um filtro à listagem geral nem altera o status de uma Ordem de Serviço.
# 
# # A página de destino consulta os registros do respectivo status.
# 
# 
# # [RN3] - ESCOPO DO CENÁRIO
# # ---------------------------------------------------------------
# 
# # Este cenário verifica os indicadores e o redirecionamento para as páginas específicas de cada status.
# 
# # Os controles de prazo existentes nas páginas de Abertas e Em andamento pertencem às respectivas listagens.
# 
# # Sua aplicação não faz parte do clique nos cards nem do fluxo descrito neste cenário.
