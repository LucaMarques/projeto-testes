# # UC007 — Registrar o envio no histórico
# 
# ## Objetivo
# 
# Registrar o envio no histórico e conferir o resultado previsto nos critérios relacionados.
# 
# ## Requisitos relacionados
# 
# RF03012 — Envio de alertas de manutenção preventiva.
# 
# Critérios do OpenProject — #25232
# 
# ## Ator
# 
# Sistema, com conferência por responsável autorizado.
# 
# ## Preparação e dados
# 
# A01 de S01 e A02 de S02 são alertas distintos, enviados em momentos identificáveis E1 e E2. G01 é destinatário. A forma de acesso e os campos obrigatórios do histórico dependem de D08.
# 
# Cada alternativa restaura sua própria massa. Os identificadores são fictícios. Esta especificação não relata execução de testes.
# 
# ## [FP] — Fluxo principal
# 
# 1. O responsável identifica o histórico disponível para consulta e registra a quantidade inicial de eventos pertinentes.
# 
# 2. O sistema gera A01 para S01 e disponibiliza o alerta ao destinatário previsto.
# 
# 3. O sistema registra o envio de A01 no histórico, conforme CA25232.
# 
# 4. O responsável consulta o histórico após o envio.
# 
# 5. O responsável localiza a evidência correspondente ao envio de A01, distinguindo-a de uma simples consulta do alerta.
# 
# 6. O sistema envia A02 para S02 em outro momento identificado.
# 
# 7. O responsável consulta novamente o histórico e identifica a evidência do envio de A02.
# 
# 8. O responsável verifica que o registro de A01 continua disponível e que A02 não substituiu o evento anterior.
# 
# 9. O responsável compara os envios planejados com as evidências encontradas; falta de acesso ao histórico bloqueia a verificação, não comprova ausência de registro.
# 
# ## [A1] — Vários destinatários — pendência de granularidade
# 
# Ponto de origem: FP.3.
# 
# 1. Enviar um alerta a G01 e G02 na preparação independente.
# 
# 2. Consultar o histórico disponível.
# 
# 3. Esclarecer em D08 se o registro é por alerta ou por destinatário e quais campos são obrigatórios.
# 
# 4. Não reprovar apenas pela quantidade de linhas sem essa definição; encerrar a alternativa.
# 
# ## [A2] — Falha de envio — pendência
# 
# Ponto de origem: FP.2.
# 
# 1. Preparar uma falha antes da confirmação do envio, em futura execução controlada.
# 
# 2. Registrar se há tentativa, envio ou erro no histórico consultado.
# 
# 3. Definir com os stakeholders as evidências de sucesso e falha e eventual repetição em D08.
# 
# 4. Encerrar sem presumir política de tentativas ou texto de erro.
# 
# ## [RN1] — Regras de negócio
# 
# O envio deve ser registrado no histórico, conforme #25232. Campos obrigatórios e granularidade precisam ser esclarecidos em D08.
# 
# 
# ## Resultados e critérios de verificação
# 
# - Conferir os valores, identidades e estados especificados em cada passo do fluxo; a mera ausência de erro não comprova o resultado.
# - Registrar a referência completa do passo, por exemplo UC007/FP.3, para qualquer divergência.
# - Alternativas com lacuna normativa permanecem pendentes de esclarecimento; não equivalem a testes aprovados.
# 
# ## Referências e autoria
# 
# Requisitos: [RF03011–RF03013](../ryan/requisitos/requisitos-funcionais.md). Dúvidas: [pendências](../ryan/docs/pendencias.md). Implementação consultada: [evidências](../ryan/docs/evidencias-bvapp.md).
# 
# Responsável: Ryan Monteiro Gomes.
# 

import pytest
from functional_tests.ryan_support import executar, preparar


pytestmark = [pytest.mark.ryan, pytest.mark.cenario("UC007", "FP")]


def test_historico_registra_cada_envio_confirmado(lab):
    preparar(lab, "ryan_calculo")
    lab.fault("envio")
    assert executar(lab)["status"] == "falha"
    assert lab.state()["historico"] == []
    assert executar(lab)["criados"] == 2
    estado = lab.state()
    assert sorted(e["alerta_id"] for e in estado["historico"]) == sorted(estado["alertas"])
    for evento in estado["historico"]:
        alerta = estado["alertas"][evento["alerta_id"]]
        assert evento["servico_id"] == alerta["servico_id"]
        assert evento["destinatarios"] == alerta["destinatarios"]
        assert evento["instante"] == alerta["created_at"]
