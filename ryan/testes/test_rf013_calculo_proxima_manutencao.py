# # UC002 — Calcular a próxima manutenção
# 
# ## Objetivo
# 
# Calcular a próxima manutenção e conferir o resultado previsto nos critérios relacionados.
# 
# ## Requisitos relacionados
# 
# RF03011 — Monitoramento automático de manutenções preventivas.
# 
# Critérios do OpenProject — #25082
# 
# ## Ator
# 
# Sistema.
# 
# ## Preparação e dados
# 
# Referência 18/11/2026. S01: última OS executada em 24/10/2026, periodicidade de 30 dias. S02: última OS executada em 10/11/2026, periodicidade de 15 dias. Unidade em dias é a massa escolhida, compatível com o código; validar D02.
# 
# Cada alternativa restaura sua própria massa. Os identificadores são fictícios. Esta especificação não relata execução de testes.
# 
# ## [FP] — Fluxo principal
# 
# 1. O responsável prepara o histórico de S01 com a OS executada em 24/10 e uma OS anterior em 01/10.
# 
# 2. O sistema inicia a avaliação de S01 durante a rotina automática.
# 
# 3. O sistema identifica a última OS executada como referência; uma OS apenas aberta não substitui a execução anterior.
# 
# 4. O sistema obtém a periodicidade de 30 dias de S01.
# 
# 5. O sistema soma 30 dias a 24/10/2026 e obtém 23/11/2026.
# 
# 6. O responsável compara a data calculada com 23/11, verificando que não foi usada a data da OS mais antiga.
# 
# 7. O sistema avalia S02 com sua própria data e periodicidade e obtém 25/11/2026.
# 
# 8. O responsável verifica que S01 e S02 mantêm resultados distintos e que nenhum cálculo sobrescreve o outro.
# 
# 9. O sistema utiliza a data calculada na avaliação da janela do UC003; calcular a data não significa, isoladamente, enviar o alerta.
# 
# ## [A1] — Alteração da periodicidade entre verificações
# 
# Ponto de origem: FP.4.
# 
# 1. Preparar independentemente S01 com periodicidade de 20 dias e a mesma última execução.
# 
# 2. Solicitar uma nova avaliação pela rotina preparada.
# 
# 3. Conferir o cálculo 24/10 + 20 dias = 13/11/2026.
# 
# 4. Encerrar o cálculo; o comportamento de manutenção vencida depende de D03.
# 
# ## [A2] — Sem OS executada — pendência
# 
# Ponto de origem: FP.3.
# 
# 1. Preparar um serviço sem OS executada e com data de início conhecida.
# 
# 2. Registrar que o requisito não define a referência alternativa.
# 
# 3. O código usa a data de início, mas essa regra precisa de validação em D02.
# 
# 4. Encerrar esta alternativa sem assumir a data de início como regra aprovada.
# 
# ## [RN1] — Regras de negócio
# 
# A base do cálculo é a última OS executada somada à periodicidade do serviço, conforme #25082.
# 
# 
# ## Resultados e critérios de verificação
# 
# - Conferir os valores, identidades e estados especificados em cada passo do fluxo; a mera ausência de erro não comprova o resultado.
# - Registrar a referência completa do passo, por exemplo UC002/FP.3, para qualquer divergência.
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


@pytest.mark.cenario("UC002", "A1")
def test_recalcula_quando_periodicidade_muda(lab):
    preparar(lab, "ryan_calculo")
    executar(lab)
    lab.prepare(lambda dados: dados["servicos"]["S01"].update(periodicidade=20))
    calculos = executar(lab)["calculos"]
    assert next(c["previsao"] for c in calculos if c["servico_id"] == "S01") == "2026-11-13"


@pytest.mark.cenario("UC002", "FP")
def test_previsoes_pela_ultima_os(lab):
    preparar(lab, "ryan_calculo")
    calculos = executar(lab)["calculos"]
    assert {c["servico_id"]: c["previsao"] for c in calculos} == {
        "S01": "2026-11-23", "S02": "2026-11-25"
    }
