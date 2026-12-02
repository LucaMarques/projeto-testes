# # UC008 — Consultar e atualizar automaticamente a lista
# 
# ## Objetivo
# 
# Consultar e atualizar automaticamente a lista e conferir o resultado previsto nos critérios relacionados.
# 
# ## Requisitos relacionados
# 
# RF03013 — Consulta e acompanhamento de alertas.
# 
# Critérios do OpenProject — #25249, #25250, #25254
# 
# ## Ator
# 
# Gestor técnico.
# 
# ## Preparação e dados
# 
# G01 recebe A01 de S01, AT01, previsão 23/11, não visualizado; A02 de S02, AT02, previsão 24/11, visualizado. A03 de S03 será gerado após abrir a lista. Não aplicar filtros durante o fluxo principal.
# 
# Cada alternativa restaura sua própria massa. Os identificadores são fictícios. Esta especificação não relata execução de testes.
# 
# ## [FP] — Fluxo principal
# 
# 1. O gestor G01 autentica-se e acessa /area-cooperado/feed-alertas, caminho identificado no frontend.
# 
# 2. O sistema consulta os alertas disponíveis para o gestor e apresenta A01 e A02.
# 
# 3. O gestor identifica A01 pelo serviço S01 e verifica ativo AT01, previsão 23/11 e status do alerta.
# 
# 4. O gestor repete a conferência para A02, confrontando os valores com S02 e AT02.
# 
# 5. O gestor distingue a data prevista da manutenção da data de início da notificação; uma não comprova a outra.
# 
# 6. O responsável mantém a lista aberta e prepara a geração de A03 para G01, sem ação de recarregar a página.
# 
# 7. O sistema atualiza automaticamente a lista para incluir A03, conforme CA25254; prazo de aceitação depende de D09.
# 
# 8. O gestor verifica que A03 contém os dados do novo serviço e que A01 e A02 continuam representados no conjunto aplicável.
# 
# 9. O responsável registra o instante da geração e da atualização para futura comparação com o prazo aprovado; recarregamento manual não comprova atualização automática.
# 
# ## [A1] — Nenhum alerta disponível
# 
# Ponto de origem: FP.2.
# 
# 1. Preparar uma sessão sem alertas destinados ao gestor.
# 
# 2. Acessar a lista sem filtros.
# 
# 3. Conferir que não há registros fictícios nem alertas apresentados como pertencentes ao usuário; a mensagem exata não é requisito.
# 
# 4. Encerrar a consulta vazia.
# 
# ## [A2] — Prazo automático não definido — pendência
# 
# Ponto de origem: FP.7.
# 
# 1. Registrar a ausência de prazo de atualização aprovado.
# 
# 2. Anotar o mecanismo observado, sem considerar a atualização após marcação de leitura como prova de chegada automática de novos alertas.
# 
# 3. Esclarecer D09 antes de avaliar atraso ou ausência de atualização.
# 
# 4. Encerrar esta alternativa como pendente.
# 
# ## [RN1] — Regras de negócio
# 
# A consulta atende #25249, os campos mínimos atendem #25250 e a atualização automática atende #25254.
# 
# 
# ## Resultados e critérios de verificação
# 
# - Conferir os valores, identidades e estados especificados em cada passo do fluxo; a mera ausência de erro não comprova o resultado.
# - Registrar a referência completa do passo, por exemplo UC008/FP.3, para qualquer divergência.
# - Alternativas com lacuna normativa permanecem pendentes de esclarecimento; não equivalem a testes aprovados.
# 
# ## Referências e autoria
# 
# Requisitos: [RF03011–RF03013](../requisitos/requisitos-funcionais.md). Dúvidas: [pendências](../docs/pendencias.md). Implementação consultada: [evidências](../docs/evidencias-bvapp.md).
# 
# Responsável: Ryan Monteiro Gomes.
# 

import pytest
from ryan.testes.ryan_support import abrir_feed, executar, preparar


pytestmark = pytest.mark.ryan


@pytest.mark.cenario("UC008", "A1")
def test_lista_sem_alertas_para_o_gestor(ui, lab):
    preparar(lab, "ryan_feed")
    def deixar_apenas_outro_destinatario(dados):
        for alerta in dados["alertas"].values():
            alerta["destinatarios"] = ["G02"]
    lab.prepare(deixar_apenas_outro_destinatario)
    abrir_feed(ui)
    ui.wait_visible("#feed .empty")
    assert not ui.driver.find_elements("css selector", "#feed [data-alert-id]")


@pytest.mark.cenario("UC008", "FP")
def test_feed_recebe_novo_alerta_sem_recarregar(ui, lab):
    preparar(lab, "ryan_feed")
    abrir_feed(ui)
    cartao = ui.text("#feed [data-alert-id='A01']")
    for valor in ("Revisão da bomba", "Bomba do bloco A", "23/11/2026", "ativo"):
        assert valor in cartao
    assert "detalhe=S03" not in ui.driver.find_element("id", "feed").get_attribute("innerHTML")
    executar(lab)
    ui.wait_visible("#feed a[href*='detalhe=S03']")
