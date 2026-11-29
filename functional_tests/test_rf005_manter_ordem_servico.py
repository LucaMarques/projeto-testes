# UC001 - Manter Ordem de Serviço
# 
# Objetivo:
# Permitir que o usuário cadastre, consulte, altere e remova uma Ordem de Serviço.
# 
# Requisitos relacionados:
# - Cadastro: CAs 23478, 23479, 23482, 23483, 23484, 23486, 23487, 23490, 25415 e 34175.
# - Consulta: CAs 23674, 23675 e 23676.
# - Edição: CAs 23741, 23742, 23743, 23744, 23745 e 23746.
# - Remoção: CAs 23466, 23467, 23468, 23469, 23470, 23471 e 23473.
# 
# Ator:
# - Técnico
#
# Autoria:
# - Mariana Farias de Brito.
# 
# Pré-condições:
# - Existe um serviço cadastrado e não removido.
# - Existe um prestador cadastrado e não removido.
# - Para o fluxo completo de remoção, a OS não possui conta vinculada que impeça a operação.
# 
# Dados planejados:
# - Descrição: Limpeza programada dos painéis do bloco A.
# - Serviço: serviço previamente cadastrado.
# - Prestador: prestador previamente cadastrado.
# - Custo: R$ 150,00.
# - Data de abertura: dia seguinte à data de referência do cenário.
# - Data prevista: quatro dias após a data de referência.
# - Data de conclusão: não informada.
# 
# A data de referência deve permanecer a mesma durante o cenário.
# O status inicial considera essa data em UTC, conforme CA04 revisado.
#
# Infraestrutura e preparação compartilhadas pelos fluxos abaixo.
import pytest
from selenium.webdriver.common.by import By
from functional_tests.support import assert_no_internal_error

pytestmark = pytest.mark.mariana

@pytest.fixture
def ordem_servico(ui, lab):
    lab.reset("mariana_detalhes")
    ui.driver.get(ui.base_url + "/ordens-servico")
    ui.wait_list()
    return ui


def preencher_os(ui, **alteracoes):
    dados = dict(
        descricao="Limpeza programada dos painéis do bloco A.",
        servico_id="S01",
        prestador_id="P01",
        custo="150.00",
        data_abertura="2026-11-02",
        data_prevista="2026-11-05",
        data_conclusao="",
    )
    dados |= alteracoes
    ui.form(**dados)
    return dados


def nova_ordem(lab, antes):
    depois = lab.state()
    novos_ids = set(depois["ordens"]) - set(antes["ordens"])
    assert len(novos_ids) == 1
    return depois["ordens"][novos_ids.pop()]


# 
# # [FP] - FLUXO PRINCIPAL
# # ---------------------------------------------------------------
# 
# # 1. O ator acessa a listagem de Ordens de Serviço.
# 
# # 2. O sistema apresenta a listagem e disponibiliza a ação "Adicionar", conforme a permissão do ator.
# 
# # 3. O ator seleciona "Adicionar".
# 
# # 4. O sistema abre o formulário de cadastro de Ordem de Serviço.
# 
# # 5. O ator verifica os campos:
# # - Descrição da Ordem de Serviço;
# # - Serviço;
# # - Prestador responsável;
# # - Custo;
# # - Data de abertura;
# # - Data prevista de conclusão;
# # - Data de conclusão.
# #
# # 6. O ator verifica as opções "Salvar" e "Cancelar". [A4]
# 
# # 7. O ator seleciona o serviço e o prestador previamente cadastrados.
# 
# # 8. O sistema apresenta os nomes selecionados nos respectivos campos.
# 
# # 9. O ator preenche a descrição, o custo e as datas com os dados planejados, mantendo a conclusão sem preenchimento.
# 
# # 10. O ator seleciona "Salvar".
# 
# # 11. O sistema valida os campos conforme [RN1] e [RN2]. [A5]
# 
# # 12. O sistema gera o identificador da OS.
# # Como a abertura é futura e não há conclusão, o status inicial é "Aberta", conforme [RN3].
# 
# # 13. Após confirmar a gravação, o sistema apresenta: "Ordem de Serviço cadastrada com sucesso!"
# 
# # 14. O ator consulta a listagem e localiza a OS cadastrada. [A1]
# 
# # 15. O ator verifica que o identificador, o serviço, o prestador, o custo e os demais dados correspondem ao cadastro realizado.
# 
# # 16. Em cenário independente, o ator realiza a edição descrita em [A2].
#
# # 17. Em outro cenário independente, o ator realiza a remoção descrita em [A3].

@pytest.mark.cenario("UC001", "FP")
def test_cadastrar_ordem_servico(ordem_servico, lab):
    ui = ordem_servico
    lab.clock("2026-11-01T12:00:00+00:00")
    antes = lab.state()
    ui.edit()
    assert ui.driver.find_element(By.CSS_SELECTOR, "#record-form").get_attribute("data-module") == "ordens"
    assert not ui.driver.find_elements(By.CSS_SELECTOR, '#record-form [name="id"], #record-form [name="status"]')
    for campo in ("descricao", "servico_id", "prestador_id", "custo", "data_abertura", "data_prevista", "data_conclusao"):
        assert ui.driver.find_elements(By.CSS_SELECTOR, f'#record-form [name="{campo}"]')
    assert ui.driver.find_elements(By.CSS_SELECTOR, '#record-form button[type="submit"]')
    assert ui.driver.find_elements(By.CSS_SELECTOR, '#record-form [data-action="close-editor"]')

    preencher_os(ui)
    assert ui.driver.find_element(By.CSS_SELECTOR, '#record-form [name="servico_id"]').get_attribute("value") == "S01"
    assert ui.driver.find_element(By.CSS_SELECTOR, '#record-form [name="prestador_id"]').get_attribute("value") == "P01"
    ui.save()
    ordem = nova_ordem(lab, antes)
    depois = lab.state()
    os_id = ordem["id"]
    assert os_id == ordem["id"]
    assert {campo: ordem[campo] for campo in (
        "descricao", "servico_id", "prestador_id", "custo", "data_abertura",
        "data_prevista", "data_conclusao", "status", "usuario_solicitante_id",
        "created_at", "deletado",
    )} == {
        "descricao": "Limpeza programada dos painéis do bloco A.",
        "servico_id": "S01",
        "prestador_id": "P01",
        "custo": "150.00",
        "data_abertura": "2026-11-02",
        "data_prevista": "2026-11-05",
        "data_conclusao": None,
        "status": "Aberta",
        "usuario_solicitante_id": "G01",
        "created_at": "2026-11-01T12:00:00+00:00",
        "deletado": False,
    }
    assert {id: ordem for id, ordem in depois["ordens"].items() if id != os_id} == antes["ordens"]
    assert depois["servicos"] == antes["servicos"]
    assert ui.wait_visible('#notice[data-error="false"]').text == "Ordem de Serviço cadastrada com sucesso!"
    ui.search(os_id)
    linha = ui.row(os_id).text
    assert "Limpeza de painéis" in linha
    assert "Solar Manutenção" in linha
    assert "150,00" in linha
    assert "Aberta" in linha

# 
# 
# # [A1] - LOCALIZAR A ORDEM DE SERVIÇO
# # ---------------------------------------------------------------
# 
# # 1. O ator acessa a listagem de Ordens de Serviço.
# 
# # 2. O sistema apresenta os registros disponíveis.
# 
# # 3. O ator localiza a OS pelo identificador gerado no cadastro, navegando entre as páginas, se necessário.
# 
# # 4. O ator verifica que o registro corresponde à OS cadastrada.
# 

@pytest.mark.cenario("UC001", "A1")
def test_consultar_ordem_servico(ordem_servico, lab):
    ui = ordem_servico
    lab.clock("2026-11-01T12:00:00+00:00")
    antes = lab.state()
    ui.edit()
    preencher_os(ui)
    ui.save()
    os_id = nova_ordem(lab, antes)["id"]
    ui.driver.get(ui.base_url + "/ordens-servico")
    ui.wait_list()
    ui.search(os_id)
    linha = ui.row(os_id)
    assert linha.is_displayed()
    colunas = linha.find_elements(By.TAG_NAME, "td")
    assert colunas[0].text == os_id
    assert colunas[1].text == "Limpeza de painéis"
    assert colunas[2].text == "Solar Manutenção"
    assert colunas[3].text.endswith("150,00")
    assert colunas[4].text == "05/11/2026"
    status = linha.find_element(By.CSS_SELECTOR, ".status-control")
    assert status.get_attribute("value") == "Aberta"

# 
# # [A2] - EDITAR A ORDEM DE SERVIÇO
# # ---------------------------------------------------------------
# 
# # 1. O ator executa [A1] e seleciona a ação de edição da OS.
# 
# # 2. O sistema abre o formulário com os dados atuais preenchidos.
# 
# # 3. O ator altera a descrição para:
# # "Limpeza programada dos painéis do bloco B".
# 
# # 4. O ator altera o custo para R$ 180,00 e mantém
# # o serviço, o prestador e as datas anteriores.
# 
# # 5. O ator seleciona "Salvar". [A4]
# 
# # 6. O sistema valida os dados conforme [RN1] e [RN2]. [A5]
# 
# # 7. Após confirmar a gravação, o sistema apresenta: "Ordem de Serviço atualizada com sucesso!"
# 
# # 8. O ator consulta novamente a OS.
# 
# # 9. O sistema apresenta a nova descrição e o custo de R$ 180,00.
# 
# # 10. O ator verifica que os campos não alterados foram preservados e que o identificador da OS permanece o mesmo.
# 
@pytest.mark.cenario("UC001", "A2")
def test_editar_ordem_servico(ordem_servico, lab):
    ui = ordem_servico
    lab.clock("2026-11-01T12:00:00+00:00")
    antes = lab.state()
    ui.edit()
    preencher_os(ui)
    ui.save()
    original = nova_ordem(lab, antes)
    os_id = original["id"]
    ui.search(os_id)
    ui.edit(os_id)
    for campo in ("descricao", "servico_id", "prestador_id", "data_abertura", "data_prevista"):
        elemento = ui.driver.find_element(By.CSS_SELECTOR, f'#record-form [name="{campo}"]')
        assert elemento.get_attribute("value") == original[campo]
    ui.form(descricao="Limpeza programada dos painéis do bloco B", custo="180.00")
    ui.save()
    assert ui.wait_visible('#notice[data-error="false"]').text == "Ordem de Serviço atualizada com sucesso!"
    atualizado = lab.state()["ordens"][os_id]
    assert atualizado == original | {
        "descricao": "Limpeza programada dos painéis do bloco B",
        "custo": "180.00",
    }
    ui.search(os_id)
    assert "180,00" in ui.row(os_id).text
# 
# # [A3] - REMOVER A ORDEM DE SERVIÇO
# # ---------------------------------------------------------------
# 
# # 1. O ator executa [A1] e seleciona a ação de remoção.
# 
# # 2. O sistema apresenta um modal de confirmação, identificando a OS e oferecendo "Confirmar" e "Cancelar". [A4]
# 
# # 3. O ator seleciona "Confirmar".
# 
# # 4. O sistema verifica os impedimentos da operação. [A6]
# 
# # 5. Na ausência de impedimentos, o sistema marca a OS como removida, preservando seu registro no banco de dados.
# 
# # 6. Após confirmar a gravação, o sistema apresenta: "Ordem de Serviço removida com sucesso!"
# 
# # 7. O sistema atualiza a listagem.
# 
# # 8. O ator verifica que a OS removida não aparece na consulta de registros disponíveis.
# 
@pytest.mark.cenario("UC001", "A3")
def test_remover_ordem_servico(ordem_servico, lab):
    ui = ordem_servico
    os_id = "OS_REFERENCIA"

    ui.search(os_id)

    assert os_id in ui.ids()

    ui.row_action(os_id, "delete")

    assert os_id in ui.text("#confirm-text")

    ui.confirm()

    assert ui.text('#notice[data-error="false"]') == (
        "Ordem de Serviço removida com sucesso!"
    )

    depois = lab.state()

    assert os_id in depois["ordens"]
    assert depois["ordens"][os_id]["deletado"] is True

    assert os_id not in ui.ids()
# 
# # [A4] - CANCELAR UMA OPERAÇÃO
# # ---------------------------------------------------------------
# 
# # 1. No cadastro, o ator seleciona "Cancelar" ou fecha
# # o formulário antes do envio.
# 
# # 2. O sistema encerra o formulário sem cadastrar a OS.
# 
# # 3. Na edição, o ator seleciona "Cancelar" ou fecha
# # o formulário antes do envio.
# 
# # 4. O sistema mantém os dados anteriormente gravados.
# 
# # 5. Na remoção, o ator seleciona "Cancelar" ou fecha
# # o modal antes da confirmação.
# 
# # 6. O sistema mantém a OS disponível e sem remoção.
# 
@pytest.mark.cenario("UC001", "A4")
@pytest.mark.parametrize("operacao", ["cadastro", "edicao", "remocao"])
def test_cancelar_operacao_preserva_ordens(ordem_servico, lab, operacao):
    ui = ordem_servico
    antes = lab.state()["ordens"]
    os_id = "OS_REFERENCIA"
    if operacao == "cadastro":
        ui.edit()
        preencher_os(ui)
        ui.click('[data-action="close-editor"]')
        ui.gone("#editor[open]")
    else:
        ui.search(os_id)
        if operacao == "edicao":
            ui.edit(os_id)
            ui.form(descricao="Descrição alterada para teste.", custo="300.00")
            ui.click('[data-action="close-editor"]')
            ui.gone("#editor[open]")
        else:
            ui.row_action(os_id, "delete")
            assert os_id in ui.text("#confirm-text")
            ui.click('[data-action="cancel-confirm"]')
            ui.gone("#confirmation[open]")
        assert os_id in ui.ids()
    assert lab.state()["ordens"] == antes

# 
# # [A5] - INFORMAR DADOS INVÁLIDOS
# # ---------------------------------------------------------------
# 
# # 1. O ator tenta salvar o cadastro ou a edição com um campo obrigatório ausente, descrição insuficiente, custo inválido
# # ou datas inconsistentes.
# 
# # 2. O sistema rejeita a operação e informa o campo ou a regra que impediu a gravação.
# 
# # 3. O sistema não apresenta mensagem de sucesso.
# 
# # 4. O ator corrige os dados e solicita a gravação novamente.
# 
@pytest.mark.cenario("UC001", "A5")
@pytest.mark.parametrize("campo, valor, mensagem", [
    ("descricao", "", "Descrição deve conter pelo menos 10 caracteres."),
    ("descricao", "Teste", "Descrição deve conter pelo menos 10 caracteres."),
    ("servico_id", "", "Serviço deve existir e não estar removido."),
    ("prestador_id", "", "Prestador deve existir e não estar removido."),
    ("custo", "", "Custo deve ser numérico e maior que zero."),
    ("custo", "0", "Custo deve ser numérico e maior que zero."),
    ("custo", "-150", "Custo deve ser numérico e maior que zero."),
    ("data_abertura", "", "Abertura: informe uma data válida."),
    ("data_prevista", "", "Previsão: informe uma data válida."),
    ("data_prevista", "2026-11-01",
     "Previsão e conclusão não podem ser anteriores à abertura."),
    ("data_conclusao", "2026-11-01",
     "Previsão e conclusão não podem ser anteriores à abertura.")
])
def test_cadastrar_os_dados_invalidos(
    ordem_servico, lab, campo, valor, mensagem
):
    ui = ordem_servico

    lab.clock("2026-11-01T12:00:00+00:00")

    antes = lab.state()["ordens"]

    ui.edit()
    dados = preencher_os(ui)

    # Preencher o campo com o valor inválido
    ui.form(**{campo: valor})

    ui.save(error=True)

    erro = ui.text("#record-form .inline-error")
    assert mensagem in erro
    assert_no_internal_error(erro)
    assert not ui.driver.find_elements(By.CSS_SELECTOR, '#notice[data-error="false"]:not([hidden])')

    # Verificar se nenhum registro foi cadastrado
    assert lab.state()["ordens"] == antes

    # Corrigir o campo inválido
    ui.form(**{campo: dados[campo]})

    ui.save()

    assert ui.text('#notice[data-error="false"]') == (
        "Ordem de Serviço cadastrada com sucesso!"
    )

    depois = lab.state()["ordens"]

    assert len(depois) == len(antes) + 1

@pytest.mark.cenario("UC001", "A5")
@pytest.mark.parametrize("campo, valor, mensagem", [
    ("descricao", "Teste", "Descrição deve conter pelo menos 10 caracteres."),
    ("custo", "-180", "Custo deve ser numérico e maior que zero."),
    ("data_prevista", "2026-11-01",
     "Previsão e conclusão não podem ser anteriores à abertura."),
    ("data_conclusao", "2026-11-01",
     "Previsão e conclusão não podem ser anteriores à abertura.")
])
def test_editar_os_dados_invalidos(
    ordem_servico, lab, campo, valor, mensagem
):
    ui = ordem_servico
    os_id = "OS_REFERENCIA"

    antes = lab.state()["ordens"][os_id]

    ui.search(os_id)
    ui.edit(os_id)

    ui.form(**{campo: valor})

    ui.save(error=True)

    erro = ui.text("#record-form .inline-error")
    assert mensagem in erro
    assert_no_internal_error(erro)
    assert not ui.driver.find_elements(By.CSS_SELECTOR, '#notice[data-error="false"]:not([hidden])')

    # Verificar se os dados originais foram preservados
    assert lab.state()["ordens"][os_id] == antes

    # Corrigir o campo
    ui.form(**{campo: antes[campo] or ""})

    ui.save()

    assert ui.text('#notice[data-error="false"]') == (
        "Ordem de Serviço atualizada com sucesso!"
    )

    assert lab.state()["ordens"][os_id] == antes
# 
# # [A6] - REMOÇÃO IMPEDIDA POR CONTA VINCULADA
# # ---------------------------------------------------------------
# 
# # 1. Nesta variação, a OS possui uma conta vinculada que não está removida nem cancelada.
# 
# # 2. O ator solicita e confirma a remoção da OS.
# 
# # 3. O sistema bloqueia a remoção e informa o impedimento financeiro.
# 
# # 4. O ator consulta novamente a OS e verifica que ela permanece disponível e que seus dados foram preservados.
# 
@pytest.mark.cenario("UC001", "A6")
def test_impedir_remocao_os_conta_vinculada(ordem_servico, lab):
    ui = ordem_servico
    os_id = "OS_CONTA"

    antes = lab.state()

    ui.search(os_id)

    assert os_id in ui.ids()

    ui.row_action(os_id, "delete")

    assert os_id in ui.text("#confirm-text")

    ui.confirm(error=True)

    assert ui.text("#confirmation .inline-error") == (
        "Conta vinculada impede a remoção da Ordem de Serviço."
    )

    depois = lab.state()

    assert depois["ordens"][os_id] == antes["ordens"][os_id]

    assert depois["ordens"][os_id]["deletado"] is False

    assert depois["contas"] == antes["contas"]

    ui.click('[data-action="cancel-confirm"]')

    ui.gone("#confirmation[open]")

    ui.search(os_id)

    assert os_id in ui.ids()
# 
# # [RN1] - PREENCHIMENTO E VALIDAÇÃO DOS CAMPOS
# # ---------------------------------------------------------------
# 
# # Descrição, serviço, prestador, custo, data de abertura e data prevista são obrigatórios.
# 
# # A data de conclusão é opcional.
# 
# # A descrição deve conter pelo menos 10 caracteres após desconsiderar espaços nas extremidades.
# 
# # O custo deve ser numérico e maior que zero.
# 
# # O serviço e o prestador devem existir e não estar removidos.
# 
# 
# # [RN2] - CONSISTÊNCIA DAS DATAS
# # ---------------------------------------------------------------
# 
# # A data prevista não pode ser anterior à data de abertura.
# 
# # Quando informada, a data de conclusão não pode ser anterior à data de abertura.
# 
# 
# # [RN3] - STATUS INICIAL
# # ---------------------------------------------------------------
# 
# # Considerando a data atual em UTC, aplicar nesta ordem:
# # - Conclusão válida preenchida: Concluída;
# # - Sem conclusão e previsão vencida: Atrasada;
# # - Sem conclusão, abertura até a data atual e previsão não vencida: Em andamento;
# # - Sem conclusão e abertura futura: Aberta.

@pytest.mark.cenario("UC001", "RN3")
@pytest.mark.parametrize("abertura,previsao,conclusao,status_esperado", [
    ("2026-11-02", "2026-11-05", "", "Aberta"),
    ("2026-10-30", "2026-11-05", "", "Em andamento"),
    ("2026-10-25", "2026-10-30", "", "Atrasada"),
    ("2026-10-25", "2026-11-05", "2026-10-31", "Concluída"),
])
def test_status_inicial_ordem_servico(ordem_servico, lab, abertura, previsao, conclusao, status_esperado):
    ui = ordem_servico
    lab.clock("2026-11-01T12:00:00+00:00")
    antes = lab.state()
    ui.edit()
    preencher_os(ui, data_abertura=abertura, data_prevista=previsao, data_conclusao=conclusao)
    ui.save()
    ordem = nova_ordem(lab, antes)
    assert ordem["status"] == status_esperado
    ui.search(ordem["id"])
    status = ui.row(ordem["id"]).find_element(By.CSS_SELECTOR, ".status-control")
    assert status.get_attribute("value") == status_esperado
