# # UC003 — Identificar manutenção próxima e gerar alerta
# 
# ## Objetivo
# 
# Identificar manutenção próxima e gerar alerta e conferir o resultado previsto nos critérios relacionados.
# 
# ## Requisitos relacionados
# 
# RF03011 — Monitoramento automático de manutenções preventivas.
# 
# RF03012 — Envio de alertas de manutenção preventiva.
# 
# Critérios do OpenProject — #25083, #25084, #25228
# 
# ## Ator
# 
# Sistema.
# 
# ## Preparação e dados
# 
# Data de referência 18/11/2026. S01 previsto para 23/11 (+5 dias), S02 para 26/11 (+8), S03 para 25/11 (+7), S04 para 18/11, S05 para 17/11. Não existem alertas prévios desses serviços no período.
# 
# Cada alternativa restaura sua própria massa. Os identificadores são fictícios. Esta especificação não relata execução de testes.
# 
# ## [FP] — Fluxo principal
# 
# 1. O sistema inicia a verificação na data de referência preparada.
# 
# 2. O sistema obtém 23/11 como próxima manutenção de S01 pelo cálculo do UC002.
# 
# 3. O sistema compara a previsão com 18/11 e identifica antecedência de cinco dias.
# 
# 4. O sistema verifica a ausência de alerta equivalente no período, conforme UC004.
# 
# 5. O sistema gera um alerta de manutenção preventiva associado a S01.
# 
# 6. O responsável verifica a associação com S01 e a data prevista de 23/11, sem confundir a data do alerta com a da manutenção.
# 
# 7. O sistema avalia S02 e identifica antecedência de oito dias.
# 
# 8. O sistema não gera alerta de S02 por esta condição de proximidade.
# 
# 9. O responsável compara os registros anteriores e posteriores: S01 teve um alerta gerado; S02 não teve novo alerta por esta regra.
# 
# 10. O alerta de S01 segue para definição de destinatários e conteúdo nos UC005 e UC006.
# 
# ## [A1] — Nova referência temporal
# 
# Ponto de origem: FP.1.
# 
# 1. Restaurar a base sem alertas e avançar a referência para 20/11.
# 
# 2. Reavaliar S02 previsto para 26/11, agora a seis dias.
# 
# 3. Conferir a geração do alerta de S02 e sua previsão de 26/11.
# 
# 4. Prosseguir para FP.10 com o novo alerta.
# 
# ## [A2] — Limites e vencimentos — pendência
# 
# Ponto de origem: FP.3.
# 
# 1. Avaliar separadamente S03, S04 e S05 na referência de 18/11.
# 
# 2. Registrar os casos exatamente sete dias, hoje e vencido.
# 
# 3. Conferir a inclusão do sétimo dia. Para hoje e vencidos, registrar a configuração do laboratório e consultar D03.
# 
# 4. Encerrar esta alternativa com resultado pendente, sem converter o comportamento do código em regra.
# 
# ## [RN1] — Regras de negócio
# 
# A geração é condicionada à proximidade de sete dias nos critérios #25083 e #25084. A divergência com a rotina de início de OS está em D04.
# 
# 
# ## Resultados e critérios de verificação
# 
# - Conferir os valores, identidades e estados especificados em cada passo do fluxo; a mera ausência de erro não comprova o resultado.
# - Registrar a referência completa do passo, por exemplo UC003/FP.3, para qualquer divergência.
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


pytestmark = [pytest.mark.ryan, pytest.mark.cenario("UC003", "FP")]


def test_janela_inclui_setimo_dia_e_exclui_oitavo(lab):
    preparar(lab, "ryan_rotina")
    executar(lab)
    servicos = {a["servico_id"] for a in lab.state()["alertas"].values()}
    assert {"S01", "S03"} <= servicos
    assert "S02" not in servicos
    lab.clock("2026-11-20T12:00:00+00:00")
    executar(lab)
    assert any(a["servico_id"] == "S02" and a["previsao"] == "2026-11-26"
               for a in lab.state()["alertas"].values())
