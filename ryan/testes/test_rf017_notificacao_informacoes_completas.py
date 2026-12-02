# # UC006 — Apresentar notificação com informações completas
# 
# ## Objetivo
# 
# Apresentar notificação com informações completas e conferir o resultado previsto nos critérios relacionados.
# 
# ## Requisitos relacionados
# 
# RF03012 — Envio de alertas de manutenção preventiva.
# 
# Critérios do OpenProject — #25230, #25233
# 
# ## Ator
# 
# Gestor técnico.
# 
# ## Preparação e dados
# 
# A01 de S01 = Revisão da bomba; ativo AT01 = Bomba do bloco A; previsão 23/11/2026; periodicidade 30 dias. A02 de S02 = Revisão do gerador; ativo AT02; previsão 24/11; periodicidade 15 dias. G01 é destinatário.
# 
# Cada alternativa restaura sua própria massa. Os identificadores são fictícios. Esta especificação não relata execução de testes.
# 
# ## [FP] — Fluxo principal
# 
# 1. O sistema monta A01 usando os dados associados a S01.
# 
# 2. O sistema inclui o nome Revisão da bomba no conteúdo disponível ao destinatário.
# 
# 3. O sistema inclui o ativo Bomba do bloco A, a previsão 23/11/2026 e a periodicidade 30 dias.
# 
# 4. O gestor G01 acessa o sino de notificações existente na interface.
# 
# 5. O sistema apresenta a notificação de A01; o gestor identifica o serviço correspondente.
# 
# 6. O gestor consulta o conteúdo disponível e compara os quatro dados obrigatórios com a massa.
# 
# 7. O gestor acessa o feed de alertas pelo acesso disponível no sino e localiza A01.
# 
# 8. O responsável confere a correspondência entre o alerta exibido no sino e o do feed; texto resumido não substitui a disponibilidade dos dados exigidos.
# 
# 9. O gestor consulta A02 e verifica que o nome, ativo, data e periodicidade pertencem a S02, sem reaproveitar os valores de A01.
# 
# ## [A1] — Texto resumido na notificação
# 
# Ponto de origem: FP.6.
# 
# 1. Preparar nome de serviço suficientemente longo para que a interface o resuma.
# 
# 2. Consultar os meios disponibilizados pela interface para obter o conteúdo completo.
# 
# 3. Conferir que é possível identificar corretamente serviço, ativo, previsão e periodicidade; se algum dado obrigatório não estiver disponível, registrar divergência do CA25230.
# 
# 4. Retomar FP.7, sem exigir um botão ou modal inexistente.
# 
# ## [A2] — Nenhum ou vários ativos — pendência
# 
# Ponto de origem: FP.3.
# 
# 1. Preparar separadamente um serviço sem ativo e outro com dois ativos.
# 
# 2. Registrar os vínculos efetivamente existentes.
# 
# 3. Esclarecer em D07 quais informações devem ser apresentadas em cada situação.
# 
# 4. Não selecionar arbitrariamente um ativo nem preencher dado fictício; encerrar a alternativa.
# 
# ## [RN1] — Regras de negócio
# 
# Os quatro conteúdos são exigidos pelo #25230. O formato de notificação dentro do sistema é exigido pelo #25233.
# 
# 
# ## Resultados e critérios de verificação
# 
# - Conferir os valores, identidades e estados especificados em cada passo do fluxo; a mera ausência de erro não comprova o resultado.
# - Registrar a referência completa do passo, por exemplo UC006/FP.3, para qualquer divergência.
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


@pytest.mark.cenario("UC006", "A1")
def test_notificacao_com_nome_longo(ui, lab):
    preparar(lab, "ryan_calculo")
    nome = "Revisão preventiva da bomba de circulação do sistema de refrigeração do bloco A"
    lab.prepare(lambda dados: dados["servicos"]["S01"].update(nome=nome))
    executar(lab)
    abrir_feed(ui)
    ui.click("#bell")
    cartao = ui.text("#notifications article:has(a[href*='detalhe=S01'])")
    for valor in (nome, "Bomba do bloco A", "23/11/2026", "30 dias"):
        assert valor in cartao


@pytest.mark.cenario("UC006", "FP")
def test_conteudo_da_notificacao(ui, lab):
    preparar(lab, "ryan_calculo")
    executar(lab)
    abrir_feed(ui)
    cartao = ui.text("#feed article:has(a[href*='detalhe=S01'])")
    for valor in ("Revisão da bomba", "Bomba do bloco A", "23/11/2026", "30 dias"):
        assert valor in cartao
