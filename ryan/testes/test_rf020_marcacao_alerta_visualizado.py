# # UC009 — Marcar alerta como visualizado
# 
# ## Objetivo
# 
# Marcar alerta como visualizado e conferir o resultado previsto nos critérios relacionados.
# 
# ## Requisitos relacionados
# 
# RF03012 — Envio de alertas de manutenção preventiva.
# 
# RF03013 — Consulta e acompanhamento de alertas.
# 
# Critérios do OpenProject — #25234, #25251
# 
# ## Ator
# 
# Gestor técnico.
# 
# ## Preparação e dados
# 
# G01 e G02 recebem A01 ainda não visualizado nem tratado. A02 também pertence a G01 e permanece não lido. No código, lido é separado do status geral ativo/inativo.
# 
# Cada alternativa restaura sua própria massa. Os identificadores são fictícios. Esta especificação não relata execução de testes.
# 
# ## [FP] — Fluxo principal
# 
# 1. O gestor G01 acessa o feed e identifica A01 como ainda não lido.
# 
# 2. O gestor confirma que A02 também está não lido para servir como controle.
# 
# 3. O sistema disponibiliza em A01 a ação Marcar lido, existente no frontend.
# 
# 4. O gestor aciona Marcar lido em A01 uma única vez.
# 
# 5. O sistema registra a visualização de A01 para a sessão e atualiza a apresentação após sucesso.
# 
# 6. O gestor observa a indicação de leitura e consulta novamente a lista para conferir a persistência de A01 como visualizado.
# 
# 7. O gestor verifica que A02 continua não lido, pois a ação foi aplicada a A01.
# 
# 8. O gestor abre o sino e verifica a representação de leitura correspondente a A01.
# 
# 9. O responsável registra separadamente o estado de leitura e o status geral do alerta; leitura não demonstra conclusão da OS ou execução da manutenção.
# 
# ## [A1] — Não visualizar nem tratar
# 
# Ponto de origem: FP.4.
# 
# 1. Restaurar A01 como pendente e não executar a ação de leitura ou tratamento.
# 
# 2. Consultar a condição do alerta sem presumir que abrir a lista marque todos os itens.
# 
# 3. Conferir que a pendência permanece até uma das condições previstas no CA25234.
# 
# 4. Encerrar a alternativa.
# 
# ## [A2] — Falha ao marcar leitura
# 
# Ponto de origem: FP.5.
# 
# 1. Provocar uma falha controlada na requisição de leitura.
# 
# 2. Conferir o aviso de erro específico da marcação de leitura.
# 
# 3. Conferir que o alerta continua não lido na tela e no estado do servidor.
# 
# 4. Repetir a ação e verificar a leitura na tela e no servidor.
#
# A política normativa de falhas permanece em D10.
# 
# ## [A3] — Outro destinatário ou manutenção tratada — pendência
# 
# Ponto de origem: FP.9.
# 
# 1. Consultar A01 como G02 após a leitura de G01 e registrar o estado observado.
# 
# 2. O código mantém leitura por usuário; validar esse alcance em D10.
# 
# 3. Esclarecer também qual ação caracteriza tratar a manutenção e qual estado resulta dela.
# 
# 4. Não acrescentar botão Concluir nem concluir uma OS por efeito da leitura; encerrar.
# 
# ## [RN1] — Regras de negócio
# 
# A condição pendente se mantém até visualização ou tratamento, conforme #25234. A marcação como visualizado é prevista em #25251.
# 
# 
# ## Resultados e critérios de verificação
# 
# - Conferir os valores, identidades e estados especificados em cada passo do fluxo; a mera ausência de erro não comprova o resultado.
# - Registrar a referência completa do passo, por exemplo UC009/FP.3, para qualquer divergência.
# - Alternativas com lacuna normativa permanecem pendentes de esclarecimento; não equivalem a testes aprovados.
# 
# ## Referências e autoria
# 
# Requisitos: [RF03011–RF03013](../requisitos/requisitos-funcionais.md). Dúvidas: [pendências](../docs/pendencias.md). Implementação consultada: [evidências](../docs/evidencias-bvapp.md).
# 
# Responsável: Ryan Monteiro Gomes.
# 

import pytest
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.support.ui import WebDriverWait
from ryan.testes.ryan_support import abrir_feed, preparar


pytestmark = pytest.mark.ryan


def esperar_texto(ui, seletor, esperado):
    espera = WebDriverWait(ui.driver, 12, ignored_exceptions=(StaleElementReferenceException,))

    def texto_visivel(driver):
        elemento = driver.find_element("css selector", seletor)
        return elemento.is_displayed() and esperado in elemento.text

    espera.until(texto_visivel)


def marcar_lido(ui, seletor):
    def clicar(driver):
        botao = driver.find_element("css selector", seletor + " button")
        if botao.is_displayed() and botao.is_enabled():
            botao.click()
            return True
        return False

    WebDriverWait(ui.driver, 12, ignored_exceptions=(StaleElementReferenceException,)).until(clicar)


@pytest.mark.cenario("UC009", "FP")
def test_marcar_lido_preserva_segundo_alerta(ui, lab):
    preparar(lab, "ryan_feed")
    lab.prepare(lambda dados: dados["alertas"]["A02"]["leituras"].clear())
    abrir_feed(ui)
    primeiro = "#feed [data-alert-id='A01']"
    segundo = "#feed [data-alert-id='A02']"
    esperar_texto(ui, segundo, "Não lido")
    marcar_lido(ui, primeiro)
    esperar_texto(ui, primeiro, "Visualizado")
    ui.driver.refresh()
    esperar_texto(ui, primeiro, "Visualizado")
    esperar_texto(ui, segundo, "Não lido")
    ui.click("#bell")
    esperar_texto(ui, "#notifications [data-alert-id='A01']", "Visualizado")


@pytest.mark.cenario("UC009", "A1")
def test_consultar_feed_preserva_alerta_pendente(ui, lab):
    preparar(lab, "ryan_feed")
    abrir_feed(ui)
    esperar_texto(ui, "#feed [data-alert-id='A01']", "Não lido")
    ui.driver.refresh()
    esperar_texto(ui, "#feed [data-alert-id='A01']", "Não lido")
    assert "G01" not in lab.state()["alertas"]["A01"]["leituras"]


@pytest.mark.cenario("UC009", "A2")
def test_falha_na_leitura_explica_erro_e_permite_tentar_novamente(ui, lab):
    preparar(lab, "ryan_feed")
    abrir_feed(ui)
    alerta = "#feed [data-alert-id='A01']"
    esperar_texto(ui, alerta, "Não lido")

    lab.fault("alertas.leitura")
    marcar_lido(ui, alerta)

    aviso = ui.text("#notice[data-error='true']")
    assert "Não foi possível marcar o alerta como visualizado" in aviso
    esperar_texto(ui, alerta, "Não lido")
    assert "G01" not in lab.state()["alertas"]["A01"]["leituras"]

    marcar_lido(ui, alerta)
    esperar_texto(ui, alerta, "Visualizado")
    assert "G01" in lab.state()["alertas"]["A01"]["leituras"]
