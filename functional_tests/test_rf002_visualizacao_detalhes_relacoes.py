# # UC004 - Visualizar serviço, ativos e OS vinculadas
# 
# Objetivo: Permitir consultar os detalhes do serviço selecionado, calcular sua próxima execução e navegar pelas relações elegíveis.
# 
# Requisitos:
# 
# - RF004 - Visualizar detalhes, ativos e OS do serviço
# 
# Ator:
# 
# - Usuário autenticado com SERVICO_VISUALIZAR e, para partir da lista, SERVICO_LISTAR.
# 
# Preparação: V01 = Revisão motor, descrição Conferir proteção, tipo Preventiva, 7 dias, Ativo, início 01/11/2026, última realização 05/11/2026, criação 20/10/2026 12:00:00 UTC. V02 é outro serviço sem vínculos. V03 está excluído e V99 não existe. A01 está ativo e A02 inativo, ambos vinculados a V01 e não excluídos; A03 está vinculado, mas excluído; A04 pertence somente a V02. O11 e O12 pertencem a V01, não excluídas, com previsão 08/11 e 10/11, respectivamente; O12 está Cancelada. O13 pertence a V01, mas está excluída; O14 pertence somente a V02. Todas as datas são de 2026.
#

# Infraestrutura e preparação compartilhadas pelos fluxos abaixo.
import pytest
from selenium.webdriver.common.by import By
from functional_tests.support import business_state, assert_no_internal_error

pytestmark = pytest.mark.luca


@pytest.fixture
def consulta(ui, lab):
    lab.reset("luca_detalhes")
    ui.open()
    return ui


# ## 🟢 [FP] - FLUXO PRINCIPAL
# 
# 1. O ator localiza V01 na lista e seleciona sua ação de detalhes.
# 
# 2. O sistema encaminha o identificador V01 e abre a visualização do serviço.
# 
# 3. O ator observa os campos:
# 
#    - Identificador, nome, tipo e descrição;
#    - Periodicidade em dias e status;
#    - Data de início e última realização;
#    - Próxima execução calculada;
#    - Data e hora de criação com indicação de UTC;
#    - Ativos associados;
#    - Ordens de serviço vinculadas.
# 
# 4. O ator confere os valores preparados para V01. A próxima execução é 12/11/2026, obtida de 05/11 mais 7 dias. O início 01/11 e o instante de criação em outubro permanecem separados. Dados de V02 não são apresentados no lugar de V01. [A1] [A2]
# 
# 5. O ator abre Ativos associados.
# 
# 6. O sistema mostra A01 e A02; exclui A03 e não traz A04 de outro serviço. A inatividade de A02 não o exclui da relação.
# 
# 7. O ator abre Histórico de Ordens de Serviço.
# 
# 8. O sistema apresenta O12 e O11, nessa ordem pela previsão decrescente. O13 excluída e O14 de outro serviço não aparecem. O12 Cancelada continua elegível para consulta.
# 
# 9. O ator seleciona O11, embora O12 seja a primeira linha.
# 
# 10. O sistema encaminha o ID O11 e abre os detalhes dessa OS mediante SERVICO_VISUALIZAR. Nenhuma OS é criada, editada ou removida. [A3] [A4]
#

@pytest.mark.cenario("UC004", "FP")
def test_detalhes_ativos_historico_e_os_escolhida(consulta, lab):
    ui = consulta
    # A preparação textual atribui A04/O14 a V02; A2 usa outra cópia sem relações.
    def prepare(d):
        d["servicos"]["V02"]["ativos"] = ["A04"]
        d["ordens"]["O14"]["servico_id"] = "V02"
        d["users"]["G01"]["permissoes"] = [p for p in d["users"]["G01"]["permissoes"] if not p.startswith("OS_")]
    lab.prepare(prepare)
    before = business_state(lab.state())
    ui.detail("V01")
    assert ui.details() == {"Identificador":"V01", "Nome":"Revisão motor", "Tipo":"Preventiva", "Descrição":"Conferir proteção", "Periodicidade":"7 dias", "Status":"Ativo", "Data de início":"01/11/2026", "Última realização":"05/11/2026", "Próxima execução":"12/11/2026", "Criação (UTC)":"2026-10-20T12:00:00+00:00"}
    ui.detail_tab("assets")
    ui.expand_assets()
    assets = ui.text("#detail-body")
    for value in ["A01","A02","Motor","Bancada","PAINEL-001","PAINEL-002","Inativo","10/10/2026","Não informado"]:
        assert value in assets
    assert "A03" not in assets and "A04" not in assets
    ui.detail_tab("orders")
    assert [e.text for e in ui.driver.find_elements(By.CSS_SELECTOR,"#detail-body tbody tr td:first-child")] == ["O12","O11"]
    assert "Cancelada" in ui.text("#detail-body")
    ui.click('[data-action="linked-order"][data-id="O11"]')
    ui.wait_detail()
    assert ui.details()["Identificador"] == "O11"
    assert ui.details()["Status"] == "Aberta"
    assert business_state(lab.state()) == before


# ## 🟠 [A1] - CALCULAR PRÓXIMA EXECUÇÃO SEM ÚLTIMA REALIZAÇÃO OU SEM RECORRÊNCIA
# 
# 1. Usar serviços independentes, todos não excluídos e criados em 20/10/2026 12:00:00 UTC. P01 começa em 01/11/2026, tem 7 dias e última realização nula: ao abrir seus detalhes, o ator vê última realização Não informado e próxima execução 08/11/2026.
# 
# 2. P02 tem início 01/11, última realização 05/11, 7 dias e status Inativo: o ator vê próxima execução 12/11/2026, mantendo o status. Essa data não significa elegibilidade para geração automática de OS.
# 
# 3. P03 tem início 01/11 e periodicidade zero: a próxima execução fica ausente e é apresentada como Não se aplica. Não se usa criação para substituir início ou última realização, nem se inventa data para serviço pontual. Nenhum worker é executado.
#

@pytest.mark.cenario("UC004", "A1")
@pytest.mark.parametrize("id,last,next_date,status", [("P01","Não informado","08/11/2026","Ativo"),("P02","05/11/2026","12/11/2026","Inativo"),("P03","Não informado","Não se aplica","Ativo")])
def test_calculo_sem_ultima_inativo_e_pontual(consulta, lab, id, last, next_date, status):
    before = business_state(lab.state())
    consulta.detail(id)
    fields = consulta.details()
    assert fields["Última realização"] == last
    assert fields["Próxima execução"] == next_date
    assert fields["Status"] == status
    assert fields["Data de início"] == "01/11/2026"
    assert fields["Criação (UTC)"] == "2026-10-20T12:00:00+00:00"
    assert business_state(lab.state()) == before


# ## 🟠 [A2] - SERVIÇO SEM RELAÇÕES, INEXISTENTE OU EXCLUÍDO
# 
# 1. Ao abrir V02, o ator vê os dados de V02 e relações de ativos e OS vazias, sem reaproveitar A01, A02, O11 ou O12 da consulta anterior.
# 
# 2. Em solicitações independentes de detalhe, ativos e OS para V99 ou V03, o sistema indica serviço não encontrado. Não mostra dados de V01 como resposta, não confunde ausência do serviço com relação vazia e não consulta outro identificador.
#

@pytest.mark.cenario("UC004", "A2")
def test_relacoes_vazias_nao_reutilizam_servico_anterior(consulta):
    ui = consulta
    ui.detail("V01")
    ui.detail_tab("assets")
    ui.expand_assets()
    assert "A01" in ui.text("#detail-body")
    ui.detail_tab("orders")
    assert "O11" in ui.text("#detail-body")
    ui.click('[data-action="close-detail"]')
    ui.detail("V02")
    assert ui.details()["Identificador"] == "V02"
    ui.detail_tab("assets")
    assert ui.text("#detail-body") == "Nenhum ativo associado."
    ui.detail_tab("orders")
    assert ui.text("#detail-body") == "Nenhuma Ordem de Serviço vinculada."


@pytest.mark.cenario("UC004", "A2")
@pytest.mark.parametrize("id", ["V99","V03"])
@pytest.mark.parametrize("suffix", ["", "/ativos", "/ordens-servico"])
def test_solicitacao_de_servico_indisponivel(consulta, lab, id, suffix):
    before = business_state(lab.state())
    response = consulta.request("/api/v1/servicos/"+id+suffix)
    assert response["status"] == 404
    assert "não encontrado" in response["json"]["error"].lower()
    assert "V01" not in response["body"]
    assert business_state(lab.state()) == before


# ## 🟠 [A3] - OS SELECIONADA NÃO ENCONTRADA
# 
# 1. Em uma cópia da massa, O11 foi excluída ou deixou de existir entre a listagem das OS e sua abertura.
# 
# 2. O ator a seleciona.
# 
# 3. O sistema informa OS não encontrada e não abre O12 nem outro registro em seu lugar. A alternativa termina sem detalhes válidos da OS solicitada.
#

@pytest.mark.cenario("UC004", "A3")
@pytest.mark.parametrize("removed", [False,True], ids=["inexistente","excluida"])
def test_os_desaparece_entre_listagem_e_abertura(consulta, lab, removed):
    ui = consulta
    ui.detail("V01")
    ui.detail_tab("orders")
    def prepare(d):
        if removed:
            d["ordens"]["O11"]["deletado"] = True
        else:
            del d["ordens"]["O11"]
    lab.prepare(prepare)
    before = business_state(lab.state())
    ui.click('[data-action="linked-order"][data-id="O11"]')
    assert "não encontrado" in ui.text("#detail-body .error").lower()
    assert not ui.driver.find_elements(By.CSS_SELECTOR,"#detail-body dl")
    assert "O12" not in ui.text("#detail-body")
    assert business_state(lab.state()) == before


# ## 🟠 [A4] - FALHA NO DETALHE, NAS RELAÇÕES OU NA ABERTURA DA OS
# 
# 1. O ambiente provoca falhas independentes na consulta do detalhe de V01, de seus ativos, de suas OS e na abertura de O11. Em cada tentativa, o sistema informa erro da consulta afetada, sem detalhes internos, sem converter falha em relação vazia e sem usar dados de outro serviço ou OS. Nenhuma tentativa altera os registros.
#

@pytest.mark.cenario("UC004", "A4")
@pytest.mark.parametrize("operation", ["servicos.detalhe","servicos.ativos","servicos.ordens","ordens.detalhe"])
def test_falhas_independentes_das_consultas(consulta, lab, operation):
    ui = consulta
    before = business_state(lab.state())
    if operation != "servicos.detalhe":
        ui.detail("V01")
    if operation == "ordens.detalhe":
        ui.detail_tab("orders")
    lab.fault(operation)
    if operation == "servicos.detalhe":
        ui.detail("V01")
    elif operation == "ordens.detalhe":
        ui.click('[data-action="linked-order"][data-id="O11"]')
    else:
        ui.detail_tab("assets" if operation == "servicos.ativos" else "orders")
    assert_no_internal_error(ui.text("#detail-body .error"))
    assert not ui.driver.find_elements(By.CSS_SELECTOR,"#detail-body .empty, #detail-body dl, #detail-body table")
    assert business_state(lab.state()) == before


# ## 🟣 [RN1] - IDENTIDADE E RELAÇÕES
# 
# A ação da lista usa o ID escolhido; cada consulta deve apresentar somente seus dados e vínculos. Ativos e OS excluídos são omitidos da apresentação. OS são ordenadas por data prevista decrescente. A consulta de relações não altera o impedimento de remoção previsto no UC001.
#

# ## 🟣 [RN2] - CÁLCULO E APRESENTAÇÃO DE DATAS
# 
# Para periodicidade positiva, próxima execução = última realização preenchida ou, se ausente, data de início, somada à periodicidade em dias corridos. Zero implica Não se aplica. Inatividade preserva dados e cálculo, sem autorizar geração automática. Datas opcionais ausentes aparecem como Não informado. Negativas de acesso ficam somente no UC007.
#
