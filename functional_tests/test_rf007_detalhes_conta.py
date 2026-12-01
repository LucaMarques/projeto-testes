# '''
# UC003 - Visualizar detalhes da OS e consultar a conta associada
# 
# Objetivo: Permitir que o usuário consulte os detalhes de uma Ordem de Serviço, a conta associada e seus pagamentos.
# 
# Requisitos relacionados:
# - Detalhes da OS: 23509, 23510, 23511, 23512 e 23513.
# - Formatação e informações opcionais: 34143, 34144 e 34145.
# - Conta e pagamentos: 34151, 34152, 34153, 34154, 34155 e 34156.
# - Carregamento e retorno à listagem: 34157 e 34158.
# 
# Ator:
# - Técnico
# 
# Autoria:
# - Mariana Farias de Brito.
# 
# Pré-condições:
# - Existem serviço S01 e prestador P01 cadastrados e não removidos.
# - O serviço S01 possui periodicidade igual a zero.
# - O usuário solicitante e o prestador possuem dados conhecidos para permitir a conferência das informações exibidas.
# - Existe uma OS não removida, identificada como OS_REFERENCIA, com identificador conhecido, status "Aberta" e os dados planejados. Essa OS não possui conta vinculada.
# - Para as alternativas financeiras, existe uma OS de preparação com uma única conta cuja elegibilidade foi confirmada.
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


@pytest.mark.cenario("UC003", "FP")
def test_detalhes_os_e_conta_ausente(ordem_servico):
    ui = ordem_servico
    ui.search("OS_REFERENCIA")
    ui.detail("OS_REFERENCIA")
    detalhes = ui.details()
    assert detalhes["Identificador"] == "OS_REFERENCIA"
    assert detalhes["Serviço"] == "Limpeza de painéis"
    assert detalhes["Status"] == "Aberta"
    assert detalhes["Conclusão"] == "Não informada"
    ui.detail_tab("account")
    assert "Nenhuma conta associada." in ui.text("#detail-body")
# 
# # [FP] - FLUXO PRINCIPAL
# # ---------------------------------------------------------------
# 
# # 1. O ator acessa a listagem e localiza OS_REFERENCIA pelo identificador conhecido.
# 
# # 2. O ator seleciona a ação de visualização de OS_REFERENCIA.
# 
# # 3. O sistema abre o painel lateral inicialmente na aba "Detalhes".
# 
# # 4. O ator verifica que as informações correspondem à OS selecionada:
# # - Identificador;
# # - Status "Aberta";
# # - Nome do serviço S01;
# # - Descrição cadastrada;
# # - Custo R$ 150,00;
# # - Periodicidade "Pontual";
# # - Nome e CPF ou CNPJ do prestador P01;
# # - Telefone do prestador, quando informado;
# # - Nome e e-mail do usuário solicitante;
# # - Data de abertura 02/11/2026;
# # - Data prevista de conclusão 05/11/2026;
# # - Data de conclusão apresentada como "Não informada" ou "-". [RN1]
# 
# # 5. O ator acessa a aba "Conta associada".
# 
# # 6. O sistema informa "Nenhuma conta associada.", pois OS_REFERENCIA não possui conta vinculada. [A1][A2][A3][A4]
# 
# # 7. O ator seleciona "Voltar" ou fecha o painel.
# 
# # 8. O sistema encerra a visualização e preserva a página, a busca, os filtros e a ordenação da listagem.
# 
@pytest.mark.cenario("UC003", "FP")
def test_visualizar_detalhes_os(ordem_servico, lab):
    ui = ordem_servico
    os_id = "OS_REFERENCIA"

    antes = lab.state()

    ui.search(os_id)

    ids_antes = ui.ids()
    url_antes = ui.driver.current_url

    ui.detail(os_id)

    aba = ui.driver.find_element(By.CSS_SELECTOR,'#details [data-tab="details"]')

    assert "active" in aba.get_attribute("class")

    detalhes = ui.details()

    assert detalhes["Identificador"] == os_id
    assert detalhes["Status"] == "Aberta"
    assert detalhes["Serviço"] == "Limpeza de painéis"
    assert detalhes["Descrição"] == ("Limpeza programada dos painéis do bloco A")
    assert detalhes["Custo"] == "R$ 150,00"
    assert detalhes["Periodicidade"] == "Pontual"
    assert detalhes["Prestador"] == "Solar Manutenção"
    assert detalhes["CPF/CNPJ"] == "00.000.000/0001-00"
    assert detalhes["Telefone"] == "(83) 0000-0000"
    assert detalhes["Solicitante"] == "Gestora Ana"
    assert detalhes["E-mail"] == "g01@exemplo.test"
    assert detalhes["Abertura"] == "02/11/2026"
    assert detalhes["Prevista"] == "05/11/2026"
    assert detalhes["Conclusão"] == "Não informada"

    ui.detail_tab("account")

    assert ui.text("#detail-body .empty") == ("Nenhuma conta associada.")

    ui.click('[data-action="close-detail"]')
    ui.gone("#details[open]")

    assert ui.ids() == ids_antes
    assert ui.driver.current_url == url_antes

    depois = lab.state()

    for tabela in ["ordens", "contas", "pagamentos"]:
        assert depois[tabela] == antes[tabela]

# 
# # [A1] - CONSULTAR CONTA ASSOCIADA E PAGAMENTOS
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza a OS de preparação que possui uma única conta associada com elegibilidade confirmada. [P1]
# 
# # 2. O ator abre a visualização e acessa "Conta associada".
# 
# # 3. O sistema apresenta:
# # - Nome da conta;
# # - Descrição, quando informada;
# # - Valor total;
# # - Status;
# # - Tipo da conta;
# # - Data de lançamento;
# # - Quantidade de parcelas pagas e quantidade total de parcelas;
# # - Informação de recorrência e intervalo, quando aplicável.
# 
# # 4. O ator compara os valores exibidos com os dados conhecidos da conta vinculada à OS.
# 
# # 5. O sistema apresenta os pagamentos não removidos, informando:
# # - Número da parcela;
# # - Valor da parcela;
# # - Data de vencimento;
# # - Situação do pagamento;
# # - Data do pagamento, quando registrada;
# # - Indicação de comprovante aprovado associado, quando existente.
# 
# # 6. O ator verifica que os pagamentos estão ordenados por vencimento crescente e, em caso de empate, pelo número da parcela.
# 
# # 7. Para conferir o desempate, a preparação contém as parcelas 1 e 2 com vencimento em 05/11/2026 e a parcela 3 com vencimento em 10/11/2026.
# 
# # 8. O resultado esperado é a apresentação das parcelas na ordem 1, 2 e 3, independentemente da ordem de preparação dos registros.
# 
# # 9. A consulta da indicação de comprovante não pressupõe uma ação de anexar ou abrir o arquivo dentro da OS. [RN2]
# 
@pytest.mark.cenario("UC003", "A1")
def test_consultar_conta_pagamentos(ordem_servico, lab):
    ui = ordem_servico

    antes = lab.state()

    ui.search("OS_CONTA")
    ui.detail("OS_CONTA")
    ui.detail_tab("account")

    conta = ui.details()

    assert conta["Nome"] == "Manutenção solar"
    assert conta["Descrição"] == "Serviço contratado"
    assert conta["Valor total"] == "R$ 150,00"
    assert conta["Status"] == "Pendente"
    assert conta["Tipo"] == "Despesa"
    assert conta["Lançamento"] == "01/11/2026"
    assert conta["Parcelas pagas"] == "1 / 3"
    assert conta["Recorrência"] == "Não recorrente"

    linhas = ui.driver.find_elements(By.CSS_SELECTOR,"#detail-body table tbody tr")

    assert len(linhas) == 3

    pagamentos = [
        [
            coluna.text
            for coluna in linha.find_elements(By.TAG_NAME, "td")
        ]
        for linha in linhas
    ]

    assert [p[0] for p in pagamentos] == ["1", "2", "3"]

    assert pagamentos[0] == [
        "1",
        "R$ 50,00",
        "05/11/2026",
        "Pago",
        "04/11/2026",
        "Aprovado"
    ]

    assert pagamentos[1] == [
        "2",
        "R$ 50,00",
        "05/11/2026",
        "Pendente",
        "Não informado",
        "Não disponível"
    ]

    assert pagamentos[2] == [
        "3",
        "R$ 50,00",
        "10/11/2026",
        "Pendente",
        "Não informado",
        "Não disponível"
    ]

    depois = lab.state()

    for tabela in ["ordens", "contas", "pagamentos"]:
        assert depois[tabela] == antes[tabela]

@pytest.mark.cenario("UC003", "A1")
def test_conta_recorrente(ordem_servico, lab):
    ui = ordem_servico

    def preparar(dados):
        dados["contas"]["C01"]["recorrente"] = True
        dados["contas"]["C01"]["intervalo"] = 30

    lab.prepare(preparar)

    ui.search("OS_CONTA")
    ui.detail("OS_CONTA")
    ui.detail_tab("account")

    conta = ui.details()

    assert conta["Recorrência"] == "30 dias"

# 
# # [A2] - CONTA SEM PAGAMENTOS
# # ---------------------------------------------------------------
# 
# # 1. O ator abre uma OS de preparação com conta elegível associada, mas sem pagamentos cadastrados.
# 
# # 2. O ator acessa "Conta associada".
# 
# # 3. O sistema apresenta os dados da conta e informa: "Nenhum pagamento encontrado."
# 
@pytest.mark.cenario("UC003", "A2")
def test_conta_sem_pagamentos(ordem_servico):
    ui = ordem_servico

    ui.search("OS_SEM_PAGAMENTOS")
    ui.detail("OS_SEM_PAGAMENTOS")
    ui.detail_tab("account")

    conta = ui.details()

    assert conta["Nome"] == "Manutenção solar"
    assert conta["Valor total"] == "R$ 150,00"
    assert conta["Parcelas pagas"] == "0 / 0"

    assert ui.text("#detail-body .empty") == ("Nenhum pagamento encontrado.")

    assert not ui.driver.find_elements(By.CSS_SELECTOR,"#detail-body table")

# 
# # [A3] - USUÁRIO SEM PERMISSÃO PARA CONSULTAR A CONTA
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza uma sessão autorizada a visualizar a OS, mas sem acesso aos dados da conta.
# 
# # 2. O ator abre os detalhes da OS e tenta consultar a conta associada.
# 
# # 3. O sistema permite consultar os detalhes autorizados da OS, mas bloqueia o acesso aos dados da conta e de seus pagamentos.
# 
# # 4. A permissão de visualizar a OS não substitui a permissão necessária para consultar a conta.
# 
@pytest.mark.cenario("UC003", "A3")
def test_conta_sem_permissao(ordem_servico, lab):
    ui = ordem_servico

    def preparar(dados):
        dados["users"]["G01"]["permissoes"].remove("CONTA_VISUALIZAR")

    lab.prepare(preparar)

    ui.search("OS_CONTA")
    ui.detail("OS_CONTA")

    detalhes = ui.details()

    assert detalhes["Identificador"] == "OS_CONTA"

    ui.detail_tab("account")

    assert ui.text("#detail-body .error") == ("Sem permissão para esta operação.")
    assert not ui.driver.find_elements(By.CSS_SELECTOR,"#detail-body dl")
    assert not ui.driver.find_elements(By.CSS_SELECTOR,"#detail-body table")

# 
# # [A4] - CARREGAMENTO E FALHA NA CONSULTA
# # ---------------------------------------------------------------
# 
# # 1. O ator acessa uma aba do painel lateral.
# 
# # 2. Enquanto a consulta estiver em andamento, o sistema apresenta uma indicação de carregamento.
# 
# # 3. Caso a consulta falhe, o sistema informa que não foi possível carregar os dados.
#
# # 4. O sistema não apresenta a falha como se não existissem registros.
# 
@pytest.mark.cenario("UC003", "A4")
@pytest.mark.parametrize("operacao", ["ordens.detalhe","ordens.conta"])
def test_falha_consulta_detalhes_conta(ordem_servico, lab, operacao):
    ui = ordem_servico
    ui.search("OS_CONTA")
    def preparar(dados):
        dados["config"]["delay_ms"] = 2000

    lab.prepare(preparar)

    antes = lab.state()

    if operacao == "ordens.detalhe":
        lab.fault(operacao)
        ui.row_action("OS_CONTA", "detail")

    else:
        ui.detail("OS_CONTA")
        lab.fault(operacao)
        ui.click('#details [data-tab="account"]')

    assert ui.text("#detail-body .loading") == ("Carregando dados…")

    ui.wait_detail()

    assert "Não foi possível concluir a operação" in (
        ui.text("#detail-body .error")
    )
    assert not ui.driver.find_elements(By.CSS_SELECTOR,"#detail-body .empty")
    assert not ui.driver.find_elements(By.CSS_SELECTOR, "#detail-body dl")
    assert not ui.driver.find_elements(By.CSS_SELECTOR, "#detail-body table")

    depois = lab.state()

    for tabela in ["ordens", "contas", "pagamentos"]:
        assert depois[tabela] == antes[tabela]

# 
# # [A5] - SERVIÇO COM PERIODICIDADE POSITIVA
# # ---------------------------------------------------------------
# 
# # 1. O ator consulta uma OS de preparação cujo serviço possui periodicidade de 30 dias.
# 
# # 2. O sistema apresenta a recorrência em dias, correspondente ao valor 30, em vez de apresentar "Pontual".
# 
@pytest.mark.cenario("UC003", "A5")
def test_os_servico_recorrente(ordem_servico):
    ui = ordem_servico

    ui.search("OS_RECORRENTE")
    ui.detail("OS_RECORRENTE")

    detalhes = ui.details()

    assert detalhes["Identificador"] == "OS_RECORRENTE"
    assert detalhes["Serviço"] == "Inspeção recorrente"
    assert detalhes["Periodicidade"] == "30 dias"
    assert detalhes["Periodicidade"] != "Pontual"
    
# 
# # [RN1] - FORMATAÇÃO E DADOS OPCIONAIS
# # ---------------------------------------------------------------
# 
# # As datas devem ser apresentadas no formato DD/MM/AAAA.
# 
# # Os valores monetários devem ser apresentados em reais, com duas casas decimais.
# 
# # A ausência da data de conclusão não deve provocar o preenchimento automático de uma data.
# 
# # Informações opcionais devem corresponder aos registros vinculados, sem apresentar valores inventados.
# 
# 
# # [RN2] - CONSULTA FINANCEIRA
# # ---------------------------------------------------------------
# 
# # Os dados financeiros exibidos devem pertencer à conta associada à OS selecionada.
# 
# # Somente pagamentos não removidos devem ser apresentados.
# 
# # A indicação de comprovante deve corresponder à existência de comprovante aprovado associado ao pagamento.
# 
# # Este cenário consulta os detalhes da OS, a conta e seus pagamentos, utilizando registros previamente preparados.
# 
# 
# # [RN3] - PRESERVAÇÃO DOS DADOS
# # ---------------------------------------------------------------
# 
# # A consulta dos detalhes não deve alterar a OS nem a conta.
#
