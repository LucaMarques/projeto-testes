# '''
# UC004 - Visualizar ativos associados à Ordem de Serviço
# 
# Objetivo: Permitir que o usuário consulte os ativos vinculados ao serviço da OS, agrupados por tipo, com suas quantidades e informações individuais.
# 
# Requisitos relacionados:
# - Abertura, autorização e correspondência dos detalhes: CAs 23509, 23511, 23512 e 23513.
# - Formatação: 34143.
# - Ativos associados: 34146, 34147, 34148, 34149 e 34150.
# - Carregamento e falha na consulta: 34157.
# - Preservação da listagem: 34158.
# 
# Ator:
# - Técnico
# 
# Autoria:
# - Mariana Farias de Brito.
# 
# Pré-condições:
# - Existem prestador P01 e serviços S01 e S02 válidos.
# - O serviço S01 possui três ativos vinculados: dois do tipo Painel e um do tipo Inversor.
# - O serviço S02 não possui ativos vinculados.
# - Existem ativos de outro serviço para verificar que eles não são apresentados indevidamente.
# - Os ativos utilizados no fluxo principal não estão removidos.
# - Existe uma OS não removida, identificada como OS_REFERENCIA, com identificador conhecido e os dados planejados, vinculada ao serviço S01.
# - Os dados são planejados para documentação, sem execução de testes.
# 
# Dados planejados:
# - Data de referência: 01/11/2026, às 12:00 UTC.
# - Descrição: "Limpeza programada dos painéis do bloco A".
# - Serviço: S01.
# - Prestador: P01.
# - Custo: R$ 150,00.
# - Data de abertura: 02/11/2026.
# - Data prevista de conclusão: 05/11/2026.
# - Data de conclusão: não informada.
# - A01: Painel, série PAINEL-001, status conhecido e entrada em operação em 10/10/2026.
# - A02: Painel, série PAINEL-002, status conhecido e entrada em operação não informada.
# - A03: Inversor, série INVERSOR-001, status conhecido e entrada em operação em 15/10/2026.
# '''
# 
# Infraestrutura e preparação compartilhadas pelos fluxos abaixo.

import pytest
from selenium.webdriver.common.by import By

pytestmark = pytest.mark.mariana

@pytest.fixture
def ordem_servico(ui, lab):
    lab.reset("mariana_detalhes")
    ui.driver.get(ui.base_url + "/ordens-servico")
    ui.wait_list()
    return ui


@pytest.mark.cenario("UC004", "FP")
def test_ativos_associados_a_os(ordem_servico):
    ui = ordem_servico
    ui.search("OS_REFERENCIA")
    ui.detail("OS_REFERENCIA")
    assert ui.details()["Identificador"] == "OS_REFERENCIA"
    ui.detail_tab("assets")
    grupos = ui.driver.find_elements(By.CSS_SELECTOR, "#detail-body .asset-group summary")
    titulos = {grupo.text for grupo in grupos}
    assert "Painel · 2" in titulos
    assert "Inversor · 1" in titulos
    ui.expand_assets()
    conteudo = ui.text("#detail-body")
    assert "PAINEL-001" in conteudo
    assert "PAINEL-002" in conteudo
    assert "INVERSOR-001" in conteudo

#
# 
# # [FP] - FLUXO PRINCIPAL
# # ---------------------------------------------------------------
# 
# # 1. O ator localiza OS_REFERENCIA na listagem e seleciona a visualização.
# 
# # 2. O sistema abre o painel lateral na aba "Detalhes".
# 
# # 3. O ator verifica o identificador da OS e o serviço S01, confirmando que abriu o registro correto.
# 
# # 4. O ator seleciona a aba "Ativos associados". [A1][A2][A3]
# 
# # 5. O sistema apresenta os ativos vinculados ao serviço S01, agrupados por tipo:
# # - Painel: quantidade 2;
# # - Inversor: quantidade 1.
# 
# # 6. O ator expande o grupo Painel.
# 
# # 7. O sistema apresenta A01 e A02, com seus números de série e os respectivos status.
# 
# # 8. Para A01, o sistema apresenta a entrada em operação como 10/10/2026.
# 
# # 9. Para A02, o sistema não apresenta uma data de entrada em operação que não esteja registrada. [RN2]
# 
# # 10. O ator recolhe o grupo Painel.
# 
# # 11. O sistema oculta os itens desse grupo, mantendo disponíveis sua identificação e quantidade.
# 
# # 12. O ator expande o grupo Inversor.
# 
# # 13. O sistema apresenta A03, com número de série INVERSOR-001, status correspondente ao cadastro e entrada em operação em 15/10/2026.
# 
# # 14. O ator verifica que os ativos de outros serviços não aparecem nos grupos apresentados. [RN1]
# 
# # 15. O ator fecha o painel.
# 
# # 16. O sistema preserva a página, a busca, os filtros e a ordenação da listagem.
# 
@pytest.mark.cenario("UC004", "FP")
def test_visualizar_ativos_associados(ordem_servico, lab):
    ui = ordem_servico
    os_id = "OS_REFERENCIA"

    antes = lab.state()

    ui.search(os_id)
    ids_antes = ui.ids()
    url_antes = ui.driver.current_url

    ui.detail(os_id)

    detalhes = ui.details()

    assert detalhes["Identificador"] == os_id
    assert detalhes["Serviço"] == "Limpeza de painéis"

    ui.detail_tab("assets")

    grupos = ui.driver.find_elements(By.CSS_SELECTOR, "#detail-body .asset-group")

    assert len(grupos) == 2

    grupos_por_tipo = {
        grupo.find_element(By.TAG_NAME, "summary").text: grupo
        for grupo in grupos
    }

    assert set(grupos_por_tipo) == { "Painel · 2", "Inversor · 1" }

    painel = grupos_por_tipo["Painel · 2"]
    painel.find_element(By.TAG_NAME, "summary").click()

    itens = painel.find_elements(By.TAG_NAME, "dl")

    assert len(itens) == 2

    assert "A01" in itens[0].text
    assert "PAINEL-001" in itens[0].text
    assert "Ativo" in itens[0].text
    assert "10/10/2026" in itens[0].text

    assert "A02" in itens[1].text
    assert "PAINEL-002" in itens[1].text
    assert "Inativo" in itens[1].text
    assert "Não informado" in itens[1].text

    painel.find_element(By.TAG_NAME, "summary").click()

    assert not itens[0].is_displayed()
    assert not itens[1].is_displayed()

    inversor = grupos_por_tipo["Inversor · 1"]
    inversor.find_element(By.TAG_NAME, "summary").click()

    assert "A03" in inversor.text
    assert "INVERSOR-001" in inversor.text
    assert "Ativo" in inversor.text
    assert "15/10/2026" in inversor.text

    ui.expand_assets()

    texto = ui.text("#detail-body")

    assert "A04" not in texto
    assert "OUTRO-001" not in texto

    ui.click('[data-action="close-detail"]')
    ui.gone("#details[open]")

    assert ui.ids() == ids_antes
    assert ui.driver.current_url == url_antes

    depois = lab.state()

    for tabela in ["ordens", "servicos", "ativos"]:
        assert depois[tabela] == antes[tabela]
# 
# # [A1] - SERVIÇO SEM ATIVOS ASSOCIADOS
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza uma OS de preparação vinculada ao serviço S02, que não possui ativos associados.
# 
# # 2. O ator abre a visualização e acessa "Ativos associados".
# 
# # 3. O sistema informa: "Nenhum ativo associado."
# 
@pytest.mark.cenario("UC004", "A1")
def test_servico_sem_ativos_associados(ordem_servico):
    ui = ordem_servico

    ui.search("OS_RECORRENTE")
    ui.detail("OS_RECORRENTE")

    ui.detail_tab("assets")

    assert ui.text("#detail-body .empty") == ("Nenhum ativo associado.")

# 
# # [A2] - USUÁRIO SEM PERMISSÃO PARA CONSULTAR ATIVOS
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza uma sessão autorizada a visualizar a OS, mas sem acesso aos ativos associados.
# 
# # 2. O ator abre os detalhes da OS e tenta acessar os ativos.
# 
# # 3. O sistema bloqueia a consulta dos ativos associados.
# 
# # 4. Em outra variação, o ator tem acesso aos ativos, mas não está autorizado a visualizar a OS.
# 
# # 5. O sistema também bloqueia a consulta dos ativos dessa OS.
# 
# # 6. A consulta exige autorização para visualizar tanto a OS quanto os ativos associados. [RN3]
# 
@pytest.mark.cenario("UC004", "A2")
def test_ativos_sem_permissao(ordem_servico, lab):
    ui = ordem_servico

    ui.search("OS_REFERENCIA")
    ui.detail("OS_REFERENCIA")

    def preparar(dados):
        dados["users"]["G01"]["permissoes"].remove("ATIVO_VISUALIZAR")

    lab.prepare(preparar)
    ui.detail_tab("assets")

    assert ui.text("#detail-body .error") == ("Sem permissão para esta operação.")

    assert not ui.driver.find_elements(By.CSS_SELECTOR, "#detail-body .asset-group")

@pytest.mark.cenario("UC004", "A2")
def test_ativos_sem_permissao_visualizar_os(ordem_servico, lab):
    ui = ordem_servico

    ui.search("OS_REFERENCIA")
    ui.detail("OS_REFERENCIA")

    def preparar(dados):
        dados["users"]["G01"]["permissoes"].remove("OS_VISUALIZAR")

    lab.prepare(preparar)
    ui.detail_tab("assets")

    assert ui.text("#detail-body .error") == ("Sem permissão para esta operação.")

    assert not ui.driver.find_elements(By.CSS_SELECTOR, "#detail-body .asset-group")

# 
# # [A3] - CARREGAMENTO E FALHA NA CONSULTA
# # ---------------------------------------------------------------
# 
# # 1. O ator acessa "Ativos associados".
# 
# # 2. Enquanto os dados estiverem sendo consultados, o sistema apresenta uma indicação de carregamento.
# 
# # 3. Caso a consulta falhe, o sistema informa que não foi possível carregar os dados.
# 
# # 4. O sistema não apresenta "Nenhum ativo associado." como resposta a uma falha de carregamento.
#
@pytest.mark.cenario("UC004", "A3")
def test_falha_consulta_ativos(ordem_servico, lab):
    ui = ordem_servico

    ui.search("OS_REFERENCIA")
    ui.detail("OS_REFERENCIA")

    def preparar(dados):
        dados["config"]["delay_ms"] = 2000

    lab.prepare(preparar)
    antes = lab.state()
    lab.fault("ordens.ativos")
    ui.click('#details [data-tab="assets"]')

    assert ui.text("#detail-body .loading") == ("Carregando dados…")

    ui.wait_detail()

    assert "Não foi possível concluir a operação" in (ui.text("#detail-body .error"))
    assert not ui.driver.find_elements(By.CSS_SELECTOR, "#detail-body .empty")
    assert not ui.driver.find_elements(By.CSS_SELECTOR, "#detail-body .asset-group")

    depois = lab.state()

    for tabela in ["ordens", "servicos", "ativos"]:
        assert depois[tabela] == antes[tabela]

# 
# # [RN1] - ORIGEM E AGRUPAMENTO DOS ATIVOS
# # ---------------------------------------------------------------
# 
# # Os ativos apresentados devem estar vinculados ao serviço da Ordem de Serviço selecionada.
# 
# # Os ativos devem ser agrupados por tipo, com a quantidade correspondente aos itens de cada grupo.
# 
# # Os grupos devem permitir expansão e recolhimento.
# 
# # Os dois painéis e o inversor são dados de preparação, sem estabelecer limites de quantidade ou de tipos.
# 
# 
# # [RN2] - INFORMAÇÕES INDIVIDUAIS DOS ATIVOS
# # ---------------------------------------------------------------
# 
# # Para cada ativo, devem ser apresentados o número de série, o status e a data de entrada em operação, quando informada.
# 
# # As datas devem seguir o formato DD/MM/AAAA.
# 
# # Quando a data não estiver informada, não deve ser inventado um valor nem presumido um marcador obrigatório que não esteja definido no critério.
# 
# 
# # [RN3] - AUTORIZAÇÃO
# # ---------------------------------------------------------------
# 
# # O acesso aos ativos associados exige autenticação e autorização para visualizar a OS e os ativos.
# 
# 
# # [RN4] - ESCOPO DAS OPERAÇÕES
# # ---------------------------------------------------------------
# 
# # Os ativos são dados de preparação deste cenário.
# 
# # O fluxo descreve somente a consulta dos ativos associados ao serviço de uma OS previamente preparada, sem alterar a OS, os ativos ou seus vínculos.
#
