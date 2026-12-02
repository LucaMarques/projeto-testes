# # UC004 — Evitar alertas duplicados
# 
# ## Objetivo
# 
# Evitar alertas duplicados e conferir o resultado previsto nos critérios relacionados.
# 
# ## Requisitos relacionados
# 
# RF03011 — Monitoramento automático de manutenções preventivas.
# 
# Critérios do OpenProject — #25086
# 
# ## Ator
# 
# Sistema.
# 
# ## Preparação e dados
# 
# S01 e S02 são serviços distintos, ambos previstos para 23/11. P representa o mesmo período de verificação validado. O intervalo de P deve ser registrado; D05 impede atribuir duração arbitrária.
# 
# Cada alternativa restaura sua própria massa. Os identificadores são fictícios. Esta especificação não relata execução de testes.
# 
# ## [FP] — Fluxo principal
# 
# 1. O responsável registra que não há alerta de S01 em P antes da primeira verificação.
# 
# 2. O sistema identifica S01 como elegível pela proximidade da manutenção.
# 
# 3. O sistema gera A01 associado a S01 e registra sua identidade para comparação.
# 
# 4. O responsável prepara uma segunda verificação de S01 ainda dentro de P, sem alterar a manutenção prevista.
# 
# 5. O sistema identifica a existência de A01 para o mesmo serviço no mesmo período.
# 
# 6. O sistema evita criar um segundo alerta equivalente de S01.
# 
# 7. O responsável consulta novamente os alertas e confirma a permanência de um único alerta de S01 em P.
# 
# 8. O sistema avalia S02, que não possui alerta nesse período, e gera A02.
# 
# 9. O responsável confere que a prevenção de duplicidade de S01 não suprimiu o alerta de S02.
# 
# ## [A1] — Alerta já existente na preparação
# 
# Ponto de origem: FP.1.
# 
# 1. Preparar A01 antes do início da verificação de S01 em P.
# 
# 2. Executar a verificação com S01 ainda elegível.
# 
# 3. Conferir que a quantidade de alertas equivalentes permanece um.
# 
# 4. Encerrar sem realizar a primeira criação de FP.3.
# 
# ## [A2] — Novo período ou mudança de previsão — pendência
# 
# Ponto de origem: FP.4.
# 
# 1. Preparar uma verificação fora de P ou alterar a previsão do serviço.
# 
# 2. Registrar serviço, alerta anterior, nova previsão e períodos envolvidos.
# 
# 3. Consultar D05 para definir se deve existir novo alerta ou atualização do anterior.
# 
# 4. Não exigir exclusão ou atualização automática sem regra; encerrar esta alternativa.
# 
# ## [RN1] — Regras de negócio
# 
# O critério #25086 impede duplicação para o mesmo serviço dentro do mesmo período de verificação.
# 
# 
# ## Resultados e critérios de verificação
# 
# - Conferir os valores, identidades e estados especificados em cada passo do fluxo; a mera ausência de erro não comprova o resultado.
# - Registrar a referência completa do passo, por exemplo UC004/FP.3, para qualquer divergência.
# - Alternativas com lacuna normativa permanecem pendentes de esclarecimento; não equivalem a testes aprovados.
# 
# ## Referências e autoria
# 
# Requisitos: [RF03011–RF03013](../requisitos/requisitos-funcionais.md). Dúvidas: [pendências](../docs/pendencias.md). Implementação consultada: [evidências](../docs/evidencias-bvapp.md).
# 
# Responsável: Ryan Monteiro Gomes.
# 

import pytest
from ryan.testes.ryan_support import executar, preparar


pytestmark = pytest.mark.ryan


@pytest.mark.cenario("UC004", "A1")
def test_preserva_alerta_preexistente(lab):
    preparar(lab, "ryan_feed")
    executar(lab)
    ids = [a["id"] for a in lab.state()["alertas"].values() if a["servico_id"] == "S01"]
    assert ids == ["A01"]


@pytest.mark.cenario("UC004", "FP")
def test_segunda_verificacao_preserva_alertas_e_historico(lab):
    preparar(lab, "ryan_duplicidade")
    assert executar(lab)["criados"] == 2
    antes = lab.state()
    assert executar(lab)["criados"] == 0
    depois = lab.state()
    assert depois["alertas"] == antes["alertas"]
    assert depois["historico"] == antes["historico"]
