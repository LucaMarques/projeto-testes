# # UC006 - Exportar serviço individual em PDF
# 
# Objetivo: Permitir baixar um PDF referente exclusivamente ao serviço selecionado e às suas relações não excluídas.
# 
# Requisitos:
# 
# - RF009 - Exportar serviço individual
# 
# Ator:
# 
# - Usuário autenticado com SERVICO_VISUALIZAR.
# 
# Preparação: 901 = Revisão motor, descrição Conferir proteção, tipo Preventiva, 7 dias, Ativo, início 01/11/2026 e última realização 05/11/2026. 902 é outro serviço com dados diferentes. 903 está excluído e 999 não existe. A01 não excluído e A03 excluído pertencem a 901; A02 pertence somente a 902. O91 = Aberta, abertura 03/11/2026, e O92 = Cancelada, abertura 04/11/2026, pertencem a 901 e não estão excluídas. O93 de 901 está excluída; O94 pertence somente a 902.
#

# Infraestrutura e preparação compartilhadas pelos fluxos abaixo.
import re
import pytest
from functional_tests.support import business_state, assert_no_internal_error, pdf_text

pytestmark = pytest.mark.luca


@pytest.fixture
def consulta(ui, lab):
    lab.reset("luca_individual")
    lab.prepare(lambda d:d["servicos"]["902"].update(ativos=["A02"]))
    ui.open()
    return ui


# ## 🟢 [FP] - FLUXO PRINCIPAL
# 
# 1. Com 901 selecionado, o ator solicita a exportação individual.
# 
# 2. O sistema usa o ID 901, gera o PDF e disponibiliza o arquivo completo `servico_901.pdf` somente após sucesso da geração.
# 
# 3. O ator abre o PDF e verifica nome, descrição, tipo, periodicidade de 7 dias, status Ativo, início 01/11/2026, última realização 05/11/2026 e próxima execução 12/11/2026. O documento inclui A01 e as OS O91/O92, cada uma com identificador, status e data de abertura preparados.
# 
# 4. O ator verifica que A03 e O93 excluídos não entram, assim como nenhum dado exclusivo de 902, A02 ou O94. A OS Cancelada O92 continua presente por não estar excluída. Não se exige a ordem das OS no PDF individual, pois a revisão só define a ordenação da consulta em tela. [A1] [A2] [A3]
#

@pytest.mark.cenario("UC006", "FP")
def test_pdf_do_servico_escolhido_campos_e_relacoes_elegiveis(consulta, lab):
    before = business_state(lab.state())
    consulta.detail("901")
    path = consulta.download(individual=True)
    assert path.name == "servico_901.pdf"
    text = " ".join(pdf_text(path).split())
    for item in ["Serviço 901","Nome: Revisão motor","Descrição: Conferir proteção","Tipo: Preventiva","Periodicidade: 7 dias","Status: Ativo","Data de início: 01/11/2026","Última realização: 05/11/2026","Próxima execução: 12/11/2026","Ativos: A01 — Motor"]:
        assert item in text
    blocks = re.split(r"Ordem de Serviço ",text)[1:]
    assert len(blocks) == 2
    for id,status,date in [("O91","Aberta","03/11/2026"),("O92","Cancelada","04/11/2026")]:
        block = next(b for b in blocks if b.startswith(id+" "))
        assert f"ID: {id}" in block and f"Status: {status}" in block and f"Abertura: {date}" in block
    for excluded in ["902","A02","A03","O93","O94","Serviço pontual"]:
        assert excluded not in text
    assert business_state(lab.state()) == before


# ## 🟠 [A1] - EXPORTAR SERVIÇO PONTUAL OU SEM RELAÇÕES
# 
# 1. Em uma massa independente, 902 é pontual, tem periodicidade zero, última realização nula e nenhuma relação de ativos ou OS. Ao exportá-lo, o ator recebe somente `servico_902.pdf`, com periodicidade apresentada como Não recorrente, próxima execução Não se aplica e última realização Não informado. Não são inventadas relações ou datas. Os campos válidos de 902 são mantidos.
#

@pytest.mark.cenario("UC006", "A1")
def test_pdf_pontual_sem_ativos_ordens_ou_ultima_realizacao(consulta, lab):
    def prepare(d):
        d["servicos"]["902"]["ativos"] = []
        del d["ordens"]["O94"]
    lab.prepare(prepare)
    before = business_state(lab.state())
    consulta.detail("902")
    path = consulta.download(individual=True)
    assert path.name == "servico_902.pdf"
    text = " ".join(pdf_text(path).split())
    for item in ["Serviço 902","Nome: Serviço pontual","Descrição: Conferir proteção","Tipo: Preventiva","Status: Ativo","Data de início: 01/11/2026","Periodicidade: Não recorrente","Última realização: Não informado","Próxima execução: Não se aplica","Nenhum ativo associado"]:
        assert item in text
    assert "Ordem de Serviço" not in text and "A01" not in text and "901" not in text
    assert business_state(lab.state()) == before


# ## 🟠 [A2] - SERVIÇO NÃO ENCONTRADO
# 
# 1. O ator solicita o PDF para 999 inexistente e, em outra tentativa, para 903 excluído.
# 
# 2. O sistema informa não encontrado e não gera PDF para nenhum dos dois. Não substitui o ID por 901 ou 902 e não oferece o arquivo de uma solicitação anterior como resultado.
#

@pytest.mark.cenario("UC006", "A2")
@pytest.mark.parametrize("id", ["999","903"])
def test_pdf_indisponivel_nao_reutiliza_download_anterior(consulta, lab, id):
    consulta.detail("901")
    previous = consulta.download(individual=True)
    content = previous.read_bytes()
    before = business_state(lab.state())
    consulta.driver.get(consulta.base_url+"/servicos?detalhe="+id)
    assert "não encontrado" in consulta.text("#detail-body .error").lower()
    consulta.download(individual=True,error=True)
    assert "não encontrado" in consulta.text('#notice[data-error="true"]').lower()
    assert list(consulta.downloads.iterdir()) == [previous]
    assert previous.read_bytes() == content
    response = consulta.request("/api/v1/servicos/"+id+"/export")
    assert response["status"] == 404 and "application/pdf" not in response["type"]
    assert business_state(lab.state()) == before


# ## 🟠 [A3] - FALHA NA GERAÇÃO DO PDF
# 
# 1. Ao exportar 901, o ambiente provoca uma falha de geração.
# 
# 2. O sistema informa a falha sem expor detalhes internos e impede download de arquivo incompleto. Essa resposta é diferenciada de serviço não encontrado e de geração confirmada.
#

@pytest.mark.cenario("UC006", "A3")
def test_falha_pdf_sem_arquivo_incompleto(consulta, lab):
    before = business_state(lab.state())
    consulta.detail("901")
    lab.fault("servicos.exportar_individual")
    consulta.download(individual=True,error=True)
    error = consulta.text('#notice[data-error="true"]')
    assert_no_internal_error(error)
    assert "não encontrado" not in error.lower()
    assert business_state(lab.state()) == before


# ## 🟣 [RN1] - CONTRATO DO PDF INDIVIDUAL
# 
# Exportar somente o serviço solicitado, omitindo relações excluídas e preservando dados válidos. O arquivo usa servico_ID.pdf. Datas presentes seguem DD/MM/AAAA; ausências seguem Não informado e a regra específica de próxima execução do UC004. Periodicidade zero é identificada como Não recorrente. A autorização é verificada no UC007; ela não depende de SERVICO_LISTAR.
#

@pytest.mark.cenario("UC006", "RN1")
def test_pdf_individual_independe_da_permissao_de_listar(consulta, lab):
    lab.prepare(lambda d:d["users"]["G01"]["permissoes"].remove("SERVICO_LISTAR"))
    consulta.driver.get(consulta.base_url+"/servicos?detalhe=901")
    consulta.wait_detail()
    assert consulta.details()["Identificador"] == "901"
    path = consulta.download(individual=True)
    assert path.name == "servico_901.pdf"
    assert "Revisão motor" in pdf_text(path)
