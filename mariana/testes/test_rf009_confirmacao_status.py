# UC005 - Confirmar ou cancelar a alteração de status da OS
# 
# Objetivo: Permitir que o usuário altere o status de uma Ordem de Serviço mediante confirmação, respeitando as permissões
# e as transições especificadas.
# 
# Requisitos relacionados:
# - Alteração de status: 23753, 23754, 23755 e 23756.
# - Atualização das informações apresentadas: 33810.
# - Transições permitidas: 25417.
# - Confirmação e cancelamento: 33811 e 33812.
# - Disponibilização da alteração na listagem: 33783.
# - Conclusão independentemente de nota fiscal: CA 23759.
# 
# Ator:
# - Técnico
# 
# Autoria:
# - Mariana Farias de Brito.
# 
# Pré-condições:
# - Existem serviço S01 e prestador P01 válidos.
# - Existe uma OS não removida, identificada como OS_REFERENCIA, com identificador conhecido, status "Aberta" e os dados planejados.
# - As variações utilizam registros independentes, preparados no status de origem necessário.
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
# - Alteração manual do fluxo principal: Aberta para Em andamento.
#
# Infraestrutura e preparação compartilhadas pelos fluxos abaixo.
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select
from functional_tests.support import assert_no_internal_error

pytestmark = pytest.mark.mariana
API = "/api/v1/ordens_servico/"


@pytest.fixture
def status_os(ui, lab):
    lab.reset("mariana_detalhes")
    ui.driver.get(ui.base_url + "/ordens-servico")
    ui.wait_list()
    return ui


def seletor(ui, id):
    return ui.row(id).find_element(By.CSS_SELECTOR, ".status-control")


def escolher_status(ui, id, destino):
    Select(seletor(ui, id)).select_by_visible_text(destino)
    ui.wait_visible("#confirmation[open]")
    assert id in ui.text("#confirm-text")
    assert destino in ui.text("#confirm-text")

# 
# 
# # [FP] - FLUXO PRINCIPAL
# # ---------------------------------------------------------------
# 
# # 1. O ator acessa a listagem e localiza OS_REFERENCIA pelo identificador conhecido.
# 
# # 2. O ator consulta os detalhes e confere os dados planejados e o status atual "Aberta".
# 
# # 3. Na listagem, o ator seleciona "Em andamento" no controle de status de OS_REFERENCIA.
# 
# # 4. O sistema apresenta um modal identificando o status de destino, com as ações "Confirmar" e "Cancelar".
# 
# # 5. O ator seleciona "Cancelar". [A1]
# 
# # 6. O sistema fecha o modal, mantém o status "Aberta" e reapresenta esse valor no seletor.
# 
# # 7. O ator seleciona novamente "Em andamento".
# 
# # 8. O sistema apresenta o modal de confirmação.
# 
# # 9. O ator confere o destino e seleciona "Confirmar".
# 
# # 10. O sistema valida a transição e grava o status "Em andamento".
# 
# # 11. Após confirmar a gravação, o sistema apresenta: "Status da ordem de serviço atualizado com sucesso!"
# 
# # 12. O sistema atualiza o status na listagem, na visualização detalhada quando aberta e nos indicadores afetados,
# # sem exigir recarregamento manual.
# 
# # 13. O ator consulta OS_REFERENCIA e verifica o status "Em andamento".
# 
@pytest.mark.cenario("UC005", "FP")
def test_confirmar_status_atualiza_lista_detalhes_e_indicadores(status_os, lab):
    ui = status_os
    id = "OS_REFERENCIA"
    ui.search(id)
    ui.detail(id)
    assert ui.details()["Status"] == "Aberta"
    assert ui.details()["Identificador"] == id
    ui.click('[data-action="close-detail"]')
    ui.gone("#details[open]")
    antes = lab.state()["ordens"][id]
    escolher_status(ui, id, "Em andamento")
    assert lab.state()["ordens"][id] == antes
    assert seletor(ui, id).get_attribute("value") == "Aberta"
    ui.click('[data-action="cancel-confirm"]')
    ui.gone("#confirmation[open]")
    assert lab.state()["ordens"][id] == antes
    escolher_status(ui, id, "Em andamento")
    ui.confirm()
    assert ui.text('#notice[data-error="false"]') == "Status da ordem de serviço atualizado com sucesso!"
    assert lab.state()["ordens"][id] == antes | {"status": "Em andamento"}
    assert seletor(ui, id).get_attribute("value") == "Em andamento"
    ui.wait.until(lambda _: ui.text('#stats [data-testid="indicador-abertas"] strong') == "3")
    assert ui.text('#stats [data-testid="indicador-em-andamento"] strong') == "2"
    ui.detail(id)
    assert ui.details()["Status"] == "Em andamento"

# 
# # [A1] - FECHAR O MODAL SEM CONFIRMAR
# # ---------------------------------------------------------------
# 
# # 1. O ator seleciona um status diferente do atual.
# 
# # 2. O sistema apresenta o modal de confirmação.
# 
# # 3. O ator fecha o modal antes de confirmar.
# 
# # 4. O sistema mantém o status anteriormente gravado e reapresenta esse valor no seletor.
# 
@pytest.mark.cenario("UC005", "A1")
def test_cancelar_modal_preserva_status(status_os, lab):
    ui = status_os
    id = "OS_REFERENCIA"
    ui.search(id)
    antes = lab.state()["ordens"].copy()
    escolher_status(ui, id, "Cancelada")
    ui.driver.switch_to.active_element.send_keys(Keys.ESCAPE)
    ui.gone("#confirmation[open]")
    assert lab.state()["ordens"] == antes
    assert seletor(ui, id).get_attribute("value") == "Aberta"

# 
# # [A2] - USUÁRIO SEM AUTORIZAÇÃO
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza uma sessão sem autorização para editar a OS e tenta alterar seu status.
# 
# # 2. O sistema bloqueia a alteração e preserva o status gravado.
# 
# # 3. O mesmo bloqueio deve ocorrer em uma solicitação sem autenticação.
# 
@pytest.mark.cenario("UC005", "A2")
def test_alteracao_de_status_exige_permissao_e_sessao(status_os, lab):
    antes = lab.state()["ordens"].copy()
    lab.prepare(lambda dados: dados["users"]["G01"]["permissoes"].remove("OS_EDITAR"))
    resposta = status_os.request(API + "OS_REFERENCIA/status", "PATCH", {"status": "Em andamento"})
    assert resposta["status"] == 403
    assert_no_internal_error(resposta["body"])
    assert lab.state()["ordens"] == antes
    assert status_os.request("/api/session", "DELETE", {})["status"] == 200
    resposta = status_os.request(API + "OS_REFERENCIA/status", "PATCH", {"status": "Em andamento"})
    assert resposta["status"] == 401
    assert lab.state()["ordens"] == antes

# 
# # [A3] - CONFERIR AS DEMAIS TRANSIÇÕES DOCUMENTADAS
# # ---------------------------------------------------------------
# 
# # 1. Para cada variação, o ator utiliza uma OS independente, preparada no status de origem indicado.
# 
# # 2. O ator solicita e confirma as seguintes transições:
# # - Em andamento para Concluída;
# # - Em andamento para Atrasada;
# # - Aberta para Cancelada.
# 
# # 3. O sistema valida cada transição conforme a matriz documentada, grava a alteração e atualiza as informações apresentadas.
# 
# # 4. Os efeitos dessas alterações sobre as datas da OS dependem do esclarecimento registrado em P1.
# 
@pytest.mark.cenario("UC005", "A3")
@pytest.mark.parametrize("origem,destino", [
    ("Em andamento", "Concluída"),
    ("Em andamento", "Atrasada"),
    ("Aberta", "Cancelada"),
])
def test_transicoes_documentadas(status_os, lab, origem, destino):
    id = "OS_REFERENCIA"
    lab.prepare(lambda dados: dados["ordens"][id].update(status=origem))
    status_os.driver.get(status_os.base_url + "/ordens-servico")
    status_os.wait_list()
    status_os.search(id)
    antes = lab.state()["ordens"][id]
    escolher_status(status_os, id, destino)
    status_os.confirm()
    assert lab.state()["ordens"][id] == antes | {"status": destino}
    assert seletor(status_os, id).get_attribute("value") == destino
    assert status_os.text('#notice[data-error="false"]') == "Status da ordem de serviço atualizado com sucesso!"

# 
# # [A4] - TENTAR SAIR DE UM STATUS FINAL
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza uma OS com status "Concluída" e tenta alterá-lo para outro status.
# 
# # 2. O sistema bloqueia a transição e mantém "Concluída".
# 
# # 3. O ator repete a tentativa em uma OS com status "Cancelada".
# 
# # 4. O sistema bloqueia a transição e mantém "Cancelada".
# 
@pytest.mark.cenario("UC005", "A4")
@pytest.mark.parametrize("origem,destino", [
    ("Concluída", "Em andamento"),
    ("Cancelada", "Aberta"),
])
def test_status_final_nao_permite_transicao(status_os, lab, origem, destino):
    id = "OS_REFERENCIA"
    lab.prepare(lambda dados: dados["ordens"][id].update(status=origem))
    status_os.driver.get(status_os.base_url + "/ordens-servico")
    status_os.wait_list()
    status_os.search(id)
    antes = lab.state()["ordens"][id]
    escolher_status(status_os, id, destino)
    status_os.confirm(error=True)
    erro = status_os.text("#confirmation .inline-error")
    assert "Transição de status não permitida" in erro
    assert_no_internal_error(erro)
    assert lab.state()["ordens"][id] == antes
    assert seletor(status_os, id).get_attribute("value") == origem
    status_os.click('[data-action="cancel-confirm"]')
    status_os.gone("#confirmation[open]")

# 
# # [RN1] - CONFIRMAÇÃO DA ALTERAÇÃO
# # ---------------------------------------------------------------
# 
# # Selecionar um status de destino não deve gravar a alteração.
# 
# # A gravação exige confirmação do usuário e validação da transição.
# 
# # Cancelar ou fechar o modal antes da confirmação deve preservar o status anteriormente gravado.
# 
# 
# # [RN2] - TRANSIÇÕES DOCUMENTADAS
# # ---------------------------------------------------------------
# 
# # A matriz utilizada especifica:
# # - Aberta para Em andamento;
# # - Em andamento para Concluída;
# # - Em andamento para Atrasada;
# # - Aberta para Cancelada.
# 
# # A matriz impede a saída dos estados Concluída e Cancelada.
# 
# # Não devem ser acrescentadas transições por suposição.
# 
# 
# # [RN3] - FILTRO E ALTERAÇÃO DE STATUS
# # ---------------------------------------------------------------
# 
# # Filtrar a listagem por status apenas modifica a consulta.
# 
# # Essa ação não altera o status de nenhuma Ordem de Serviço.
#
@pytest.mark.cenario("UC005", "RN3")
@pytest.mark.parametrize("status", ["Aberta", "Em andamento", "Concluída", "Atrasada"])
def test_filtro_de_status_nao_altera_ordens(status_os, lab, status):
    antes = lab.state()["ordens"]
    status_os.filters(status=status)
    assert lab.state()["ordens"] == antes
    assert all(antes[id]["status"] == status for id in status_os.ids())
