# # UC001 — Executar a verificação automática
# 
# ## Objetivo
# 
# Executar a verificação automática e conferir o resultado previsto nos critérios relacionados.
# 
# ## Requisitos relacionados
# 
# RF03011 — Monitoramento automático de manutenções preventivas.
# 
# Critérios do OpenProject — #25081, #25085
# 
# ## Ator
# 
# Sistema, por meio do agendador.
# 
# ## Preparação e dados
# 
# S01 = Revisão da bomba, ativo AT01; próxima manutenção 23/11/2026. T1 e T2 são dois disparos sucessivos da configuração aprovada; registrar seus valores antes de futura execução. Não atribuir frequência arbitrária.
# 
# Cada alternativa restaura sua própria massa. Os identificadores são fictícios. Esta especificação não relata execução de testes.
# 
# ## [FP] — Fluxo principal
# 
# 1. O responsável pela preparação identifica S01 no conjunto de serviços cadastrados e registra T1 e T2. A ausência dessa configuração impede esta preparação; consultar D01.
# 
# 2. O responsável mantém o ambiente disponível e não solicita uma verificação manual.
# 
# 3. O agendador alcança T1 e inicia a rotina automaticamente, sem interação do gestor.
# 
# 4. O sistema consulta os serviços cadastrados e obtém os dados de S01 necessários ao cálculo da manutenção.
# 
# 5. O sistema encaminha os dados de S01 à avaliação da próxima data e da janela de alerta, detalhadas em UC002 e UC003.
# 
# 6. O responsável registra a evidência de início e término da verificação de T1, quando disponível, sem confundir execução da rotina com envio de notificação.
# 
# 7. O agendador alcança T2 e inicia nova verificação automaticamente.
# 
# 8. O responsável compara os instantes observados com T1 e T2 e verifica que ambas as execuções dispensaram ação do gestor.
# 
# ## [A1] — Base sem serviços
# 
# Ponto de origem: FP.4.
# 
# 1. Preparar uma base sem serviços, preservando a configuração de execução.
# 
# 2. Aguardar T1 e identificar o início da verificação.
# 
# 3. Conferir que nenhum alerta associado a um serviço inexistente foi produzido.
# 
# 4. Encerrar esta alternativa; não executar o restante do fluxo com S01.
# 
# ## [A2] — Execução interrompida — pendência
# 
# Ponto de origem: FP.6.
# 
# 1. Identificar em que momento a execução foi interrompida.
# 
# 2. Registrar a ocorrência para definição de recuperação, repetição e tratamento parcial em D01.
# 
# 3. Não presumir reexecução automática nem marcar esta variação como aprovada; encerrar a análise.
# 
# ## [RN1] — Regras de negócio
# 
# A execução deve ser automática e periódica, conforme #25081 e #25085.
# 
# 
# ## Resultados e critérios de verificação
# 
# - Conferir os valores, identidades e estados especificados em cada passo do fluxo; a mera ausência de erro não comprova o resultado.
# - Registrar a referência completa do passo, por exemplo UC001/FP.3, para qualquer divergência.
# - Alternativas com lacuna normativa permanecem pendentes de esclarecimento; não equivalem a testes aprovados.
# 
# ## Referências e autoria
# 
# Requisitos: [RF03011–RF03013](../requisitos/requisitos-funcionais.md). Dúvidas: [pendências](../docs/pendencias.md). Implementação consultada: [evidências](../docs/evidencias-bvapp.md).
# 
# Responsável: Ryan Monteiro Gomes.
# 

import pytest
from selenium.webdriver.support.ui import WebDriverWait


pytestmark = pytest.mark.ryan


@pytest.mark.cenario("UC001", "A1")
def test_rotina_automatica_sem_servicos(lab):
    lab.reset("vazio")
    lab.call("/config", "POST", {"scheduler_enabled": True, "interval_seconds": 1})
    registros = WebDriverWait(lab, 8).until(lambda _: lab.state()["execucoes"])
    assert registros[0]["origem"] == "automática"
    assert registros[0]["status"] == "concluída"
    assert registros[0]["criados"] == 0
    assert lab.state()["alertas"] == {}


@pytest.mark.cenario("UC001", "FP")
def test_dois_disparos_automaticos(lab):
    lab.reset("ryan_rotina")
    lab.call("/config", "POST", {"interval_seconds": 1})
    def dois_disparos(_):
        registros = lab.state()["execucoes"]
        return registros if len(registros) >= 2 else False

    registros = WebDriverWait(lab, 8).until(dois_disparos)
    assert all(e["origem"] == "automática" and e["status"] == "concluída" for e in registros)
    assert registros[0]["criados"] > 0
    assert registros[1]["criados"] == 0
