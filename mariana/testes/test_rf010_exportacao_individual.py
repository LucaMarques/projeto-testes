# UC006 - Exportar o PDF individual de uma Ordem de Serviço
# 
# Objetivo: Permitir que o usuário exporte a OS selecionada, respeitando as permissões para os dados de ativos e da conta.
# 
# Requisitos relacionados:
# - Disponibilização e autorização: 34164 e 34165.
# - Conteúdo do PDF: 34166.
# - Download e nome do arquivo: 34167 e 34168.
# - Carregamento, sucesso e falha: 34169, 34170 e 34171.
# - Autorização e conteúdo financeiro: 34172.
# - Autorização dos dados de ativos: 34173.
# - Ação no painel de detalhes: 34159.
# 
# Ator:
# - Técnico
# 
# Autoria:
# - Mariana Farias de Brito.
# 
# Pré-condições:
# - Existem serviço S01 e prestador P01 válidos.
# - O serviço S01 possui ativos atuais, não removidos, cujos dados são conhecidos.
# - Existe outra OS com descrição e identificador diferentes, para conferir que o arquivo corresponde à seleção correta.
# - Existe uma OS não removida, identificada como OS_REFERENCIA, com identificador conhecido e os dados planejados. Essa OS não possui conta vinculada.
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
# - Ativos do serviço: A01 e A02, tipo Painel, com números de série e status conhecidos.
#
# Infraestrutura e preparação compartilhadas pelos fluxos abaixo.
import pytest
from functional_tests.support import assert_no_internal_error, business_state, pdf_text

pytestmark = pytest.mark.mariana
API = "/api/v1/ordens_servico/"


@pytest.fixture
def exportacao(ui, lab):
    lab.reset("mariana_detalhes")
    ui.driver.get(ui.base_url + "/ordens-servico")
    ui.wait_list()
    return ui


def texto_pdf(ui, id):
    ui.search(id)
    ui.detail(id)
    arquivo = ui.download(individual=True)
    assert arquivo.name == f"ordem_servico_{id}_20261101_120000.pdf"
    assert ui.text('#notice[data-error="false"]') == "Arquivo gerado com sucesso!"
    return " ".join(pdf_text(arquivo).split())
# 
# 
# # [FP] - FLUXO PRINCIPAL
# # ---------------------------------------------------------------
# 
# # 1. O ator localiza OS_REFERENCIA na listagem e abre sua visualização.
# 
# # 2. O ator confere o identificador para assegurar que selecionou a OS correta.
# 
# # 3. O ator aciona a exportação individual em PDF.
# 
# # 4. O sistema abre um modal de carregamento e mantém essa indicação durante a geração.
# 
# # 5. Ao concluir, o sistema encerra o carregamento, disponibiliza o PDF para download e apresenta: "Arquivo gerado com sucesso!"
# 
# # 6. O ator confere que o PDF contém os dados de OS_REFERENCIA:
# # - Identificador;
# # - Status;
# # - Nome do serviço;
# # - Descrição da OS;
# # - Nome do prestador;
# # - Nome do solicitante;
# # - Custo;
# # - Data de abertura;
# # - Data prevista de conclusão;
# # - Data de conclusão, quando informada.
# 
# # 7. O ator verifica que os dados da outra OS de preparação não foram utilizados no lugar dos dados de OS_REFERENCIA.
# 
# # 8. Com acesso aos dados dos ativos, o ator confere os ativos não removidos atualmente vinculados ao serviço S01:
# # - Tipo;
# # - Número de série;
# # - Status;
# # - Data de entrada em operação, quando informada. [A2]
# 
# # 9. Com acesso aos dados da conta, o ator verifica a indicação para OS_REFERENCIA, que não possui conta vinculada:
# # "Nenhuma conta associada". [A3][A4]
# 
# # 10. O ator confere que o nome do arquivo identifica a OS e contém a data e a hora da geração. [P1]
# 
@pytest.mark.cenario("UC006", "FP")
def test_pdf_da_os_selecionada_com_dados_e_ativos(exportacao, lab):
    lab.prepare(lambda dados: dados["ativos"]["A03"].update(deletado=True))
    antes = business_state(lab.state())
    texto = texto_pdf(exportacao, "OS_REFERENCIA")
    for trecho in (
        "Ordem de Serviço OS_REFERENCIA", "ID: OS_REFERENCIA", "Serviço: Limpeza de painéis",
        "Prestador: Solar Manutenção", "Descrição: Limpeza programada dos painéis do bloco A",
        "Solicitante: Gestora Ana", "Custo: R$ 150,00", "Status: Aberta",
        "Abertura: 02/11/2026", "Prevista: 05/11/2026", "Conclusão: Não informado",
        "Ativo A01", "Número de série: PAINEL-001", "Ativo A02",
        "Número de série: PAINEL-002", "Nenhuma conta associada",
    ):
        assert trecho in texto
    assert "Ativo A03" not in texto
    assert "OS_CONTA" not in texto
    assert business_state(lab.state()) == antes

# 
# # [A1] - USUÁRIO SEM AUTORIZAÇÃO PARA EXPORTAR
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza uma sessão sem autorização para visualizar a OS e solicita o PDF individual.
# 
# # 2. O sistema bloqueia a exportação.
# 
# # 3. O mesmo bloqueio deve ocorrer quando não houver autenticação.
# 
@pytest.mark.cenario("UC006", "A1")
def test_pdf_exige_permissao_e_sessao(exportacao, lab):
    lab.prepare(lambda dados: dados["users"]["G01"]["permissoes"].remove("OS_VISUALIZAR"))
    resposta = exportacao.request(API + "OS_REFERENCIA/export")
    assert resposta["status"] == 403
    assert "application/pdf" not in resposta["type"]
    assert exportacao.request("/api/session", "DELETE", {})["status"] == 200
    resposta = exportacao.request(API + "OS_REFERENCIA/export")
    assert resposta["status"] == 401
    assert not list(exportacao.downloads.iterdir())

# 
# # [A2] - PERMISSÃO E AUSÊNCIA DE ATIVOS
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza uma sessão autorizada a exportar a OS, mas sem acesso aos dados dos ativos.
# 
# # 2. O ator solicita o PDF individual.
# 
# # 3. O sistema não inclui informações dos ativos no arquivo.
# 
# # 4. Em outra variação, o ator tem acesso aos dados dos ativos, mas o serviço da OS não possui ativos associados.
# 
# # 5. O PDF apresenta: "Nenhum ativo associado"
# 
@pytest.mark.cenario("UC006", "A2")
def test_pdf_sem_permissao_de_ativos_omite_secao(exportacao, lab):
    lab.prepare(lambda dados: dados["users"]["G01"]["permissoes"].remove("ATIVO_VISUALIZAR"))
    texto = texto_pdf(exportacao, "OS_REFERENCIA")
    assert "Ordem de Serviço OS_REFERENCIA" in texto
    assert "Ativo A01" not in texto
    assert "Número de série" not in texto
    assert "Nenhum ativo associado" not in texto


@pytest.mark.cenario("UC006", "A2")
def test_pdf_sem_ativos_informa_ausencia(exportacao, lab):
    lab.prepare(lambda dados: dados["servicos"]["S01"].update(ativos=[]))
    texto = texto_pdf(exportacao, "OS_REFERENCIA")
    assert "Nenhum ativo associado" in texto
    assert "Ativo A01" not in texto

# 
# # [A3] - USUÁRIO SEM PERMISSÃO FINANCEIRA
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza uma sessão autorizada a exportar a OS, mas sem acesso aos dados da conta.
# 
# # 2. O ator solicita o PDF individual de uma OS com conta vinculada.
# 
# # 3. O sistema não inclui informações financeiras da conta.
# 
# # 4. A permissão de exportar a OS não concede automaticamente acesso aos dados financeiros.
# 
@pytest.mark.cenario("UC006", "A3")
def test_pdf_sem_permissao_financeira_omite_conta(exportacao, lab):
    lab.prepare(lambda dados: dados["users"]["G01"]["permissoes"].remove("CONTA_VISUALIZAR"))
    texto = texto_pdf(exportacao, "OS_CONTA")
    assert "Ordem de Serviço OS_CONTA" in texto
    assert "Conta associada" not in texto
    assert "Manutenção solar" not in texto

# 
# # [A4] - OS COM CONTA ASSOCIADA
# # ---------------------------------------------------------------
# 
# # 1. O ator utiliza uma OS de preparação com uma única conta cuja elegibilidade foi confirmada. [P2]
# 
# # 2. O ator possui autorização para visualizar a OS e os dados da conta e solicita o PDF individual.
# 
# # 3. O sistema inclui os dados da mesma conta apresentada na visualização detalhada:
# # - Nome;
# # - Descrição, quando informada;
# # - Valor total;
# # - Status;
# # - Tipo;
# # - Data de lançamento.
# 
# # 4. O ator compara os dados do PDF com os dados conhecidos da conta e com a visualização detalhada.
# 
@pytest.mark.cenario("UC006", "A4")
def test_pdf_inclui_conta_elegivel_da_os(exportacao, lab):
    antes = business_state(lab.state())
    texto = texto_pdf(exportacao, "OS_CONTA")
    for trecho in (
        "Conta associada", "Nome: Manutenção solar", "Descrição: Serviço contratado",
        "Valor total: R$ 150,00", "Status: Pendente", "Tipo: Despesa",
        "Lançamento: 01/11/2026",
    ):
        assert trecho in texto
    assert business_state(lab.state()) == antes

# 
# # [A5] - FALHA NA GERAÇÃO DO PDF
# # ---------------------------------------------------------------
# 
# # 1. O ator solicita a exportação individual.
# 
# # 2. Durante a geração, ocorre uma falha.
# 
# # 3. O sistema encerra o carregamento e informa que não foi possível gerar o PDF.
# 
# # 4. O sistema não disponibiliza arquivo inválido nem apresenta a mensagem de sucesso.
# 
@pytest.mark.cenario("UC006", "A5")
def test_falha_pdf_nao_gera_arquivo(exportacao, lab):
    antes = business_state(lab.state())
    exportacao.search("OS_REFERENCIA")
    exportacao.detail("OS_REFERENCIA")
    lab.fault("ordens.exportar_individual")
    exportacao.download(individual=True, error=True)
    erro = exportacao.text('#notice[data-error="true"]')
    assert_no_internal_error(erro)
    assert "Arquivo gerado com sucesso" not in erro
    assert not list(exportacao.downloads.iterdir())
    assert business_state(lab.state()) == antes

# 
# # [RN1] - CORRESPONDÊNCIA DO ARQUIVO
# # ---------------------------------------------------------------
# 
# # O PDF deve corresponder à OS selecionada.
# 
# # A exportação não deve alterar os dados nem gerar um novo identificador para a OS.
# 
# # Datas opcionais ausentes não devem receber valores inventados.
# 
# 
# # [RN2] - AUTORIZAÇÃO POR SEÇÃO
# # ---------------------------------------------------------------
# 
# # A exportação individual exige autorização para visualizar a OS.
# 
# # A inclusão dos dados de ativos exige também autorização para consultá-los.
# 
# # A inclusão dos dados financeiros exige também autorização para consultar a conta.
# 
# # A ausência de uma permissão adicional não autoriza a exposição dos dados da seção correspondente.
